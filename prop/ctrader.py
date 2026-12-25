"""Small synchronous client for the cTrader Open API (protobuf over TLS, port 5035), for the prop account bot.

Credentials come only from environment variables (GitHub secrets): CTRADER_CLIENT_ID, CTRADER_CLIENT_SECRET,
CTRADER_ACCESS_TOKEN, and optionally CTRADER_ACCOUNT (the trader login number, to pick one account when the token sees
several). Nothing here prints a secret.
Message classes come from the official `ctrader-open-api` package; framing is 4-byte big-endian length + ProtoMessage.

Units (cTrader conventions): money = integer / 10**moneyDigits; spot prices = integer / 100000; volume = units x 100.
Balance is realised money only; equity = balance + net unrealised P/L (which already includes swaps and commissions)."""
import os, ssl, socket, struct, time
from ctrader_open_api.messages import OpenApiMessages_pb2 as M, OpenApiModelMessages_pb2 as MM
from ctrader_open_api.messages import OpenApiCommonMessages_pb2 as CMSG

HOSTS = {True: 'live.ctraderapi.com', False: 'demo.ctraderapi.com'}; PORT = 5035
HEARTBEAT = 51; ERROR_RES = 50; OA_ERROR = 2142; EXEC_EVENT = 2126; ORDER_ERROR_EVENT = 2132; SPOT_EVENT = 2131
EXPECTED_BROKER = os.environ.get('CTRADER_BROKER', '5ers')      # refuse any account whose broker name lacks this

def fill_price(ev):
    """The execution price of a fill event (deal first, then order); None if the server did not send one. Never raises."""
    try:
        if ev.HasField('deal') and ev.deal.executionPrice: return round(float(ev.deal.executionPrice), 5)
        if ev.HasField('order') and ev.order.executionPrice: return round(float(ev.order.executionPrice), 5)
    except Exception: pass
    return None

class CTraderError(Exception): pass

def _res_type(req):
    """Response payload type for a request class: ProtoOAxxxReq -> ProtoOAxxxRes."""
    name = type(req).__name__[:-3] + 'Res'; return getattr(M, name)().payloadType if hasattr(M, name) else None

def _money(v, digits): return v / 10 ** digits

class CTrader:
    def __init__(self, live, timeout=20):
        self.host = HOSTS[bool(live)]; self.timeout = timeout; self.sock = None; self.acc = None; self.n = 0; self.events = []
        self.digits = 2

    # ---------------------------------------------------------------- wire
    def open(self):
        raw = socket.create_connection((self.host, PORT), timeout=self.timeout)
        self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=self.host); return self

    def ping(self):
        """Client heartbeat, so a long-lived session is not dropped between checks."""
        self._send(CMSG.ProtoHeartbeatEvent())

    def close(self):
        try:
            if self.sock: self.sock.close()
        finally: self.sock = None

    def _send(self, msg):
        self.n += 1
        env = CMSG.ProtoMessage(payloadType=msg.payloadType, payload=msg.SerializeToString(), clientMsgId=str(self.n))
        b = env.SerializeToString(); self.sock.sendall(struct.pack('>I', len(b)) + b); return str(self.n)

    def _read(self):
        def exact(k):
            buf = b''
            while len(buf) < k:
                chunk = self.sock.recv(k - len(buf))
                if not chunk: raise CTraderError('connection closed by server')
                buf += chunk
            return buf
        k = struct.unpack('>I', exact(4))[0]
        if k > 50_000_000: raise CTraderError(f'bad frame length {k}')
        env = CMSG.ProtoMessage(); env.ParseFromString(exact(k)); return env

    def _parse(self, env):
        cls = _CLASSES.get(env.payloadType); out = cls(); out.ParseFromString(env.payload); return out

    def call(self, req, want=None, match=None, until=None):
        """Send req and return its parsed answer.
        want: payload type to wait for (default: the matching ...Res). match(msg): extra test for events that do not
        carry our clientMsgId. until(msg): keep reading until true (orders: until filled). Heartbeats are answered;
        anything else is kept in self.events. Errors for this request raise CTraderError."""
        mid = self._send(req); want = want or _res_type(req); t0 = time.time()
        while time.time() - t0 < self.timeout:
            env = self._read(); pt = env.payloadType; mine = env.clientMsgId == mid
            if pt == HEARTBEAT:                   # (Gemini 12th) heartbeats pile up while we only ping: a backlog read at
                if time.time() - getattr(self, '_hb', 0.0) >= 1.0:   # once gets one reply, not a burst of replies
                    self._send(CMSG.ProtoHeartbeatEvent()); self._hb = time.time()
                continue
            if pt in (OA_ERROR, ERROR_RES) and (mine or not env.clientMsgId):
                e = M.ProtoOAErrorRes() if pt == OA_ERROR else CMSG.ProtoErrorRes(); e.ParseFromString(env.payload)
                raise CTraderError(f'{type(req).__name__}: {e.errorCode} {getattr(e, "description", "")}')
            if pt == ORDER_ERROR_EVENT and (mine or not env.clientMsgId):
                e = M.ProtoOAOrderErrorEvent(); e.ParseFromString(env.payload); raise CTraderError(f'order error: {e.errorCode} {e.description}')
            if pt == want:
                out = self._parse(env)
                if mine or (match is not None and match(out)) or (match is None and pt != EXEC_EVENT):
                    if until is None or until(out): return out
                    continue
            self.events.append(env)
        raise CTraderError(f'{type(req).__name__}: no answer in {self.timeout}s')

    # ---------------------------------------------------------------- session
    def auth_app(self, cid, secret): self.call(M.ProtoOAApplicationAuthReq(clientId=cid, clientSecret=secret)); return self

    def accounts(self, token):
        r = self.call(M.ProtoOAGetAccountListByAccessTokenReq(accessToken=token))
        scope = MM.ProtoOAClientPermissionScope.Name(r.permissionScope) if r.HasField('permissionScope') else None
        return [dict(id=a.ctidTraderAccountId, live=a.isLive, login=a.traderLogin, scope=scope) for a in r.ctidTraderAccount]

    def auth_account(self, acc_id, token):
        self.call(M.ProtoOAAccountAuthReq(ctidTraderAccountId=acc_id, accessToken=token)); self.acc = acc_id; return self

    # ---------------------------------------------------------------- reads
    def trader(self):
        t = self.call(M.ProtoOATraderReq(ctidTraderAccountId=self.acc)).trader
        self.digits = t.moneyDigits if t.HasField('moneyDigits') else 2
        return dict(balance=_money(t.balance, self.digits), login=t.traderLogin, broker=t.brokerName,
                    leverage=t.leverageInCents / 100, deposit_asset=t.depositAssetId, money_digits=self.digits,
                    account_type=MM.ProtoOAAccountType.Name(t.accountType) if t.HasField('accountType') else None,
                    access_rights=MM.ProtoOAAccessRights.Name(t.accessRights) if t.HasField('accessRights') else None)

    def asset_name(self, asset_id):
        r = self.call(M.ProtoOAAssetListReq(ctidTraderAccountId=self.acc))
        return next((a.name for a in r.asset if a.assetId == asset_id), None)

    def symbols(self):
        r = self.call(M.ProtoOASymbolsListReq(ctidTraderAccountId=self.acc))
        return {s.symbolName: s.symbolId for s in r.symbol if s.enabled}

    def symbol_info(self, ids):
        r = self.call(M.ProtoOASymbolByIdReq(ctidTraderAccountId=self.acc, symbolId=list(ids)))
        def opt(s, f, enum=None):
            if not s.HasField(f): return None
            v = getattr(s, f); return enum.Name(v) if enum else v
        return {s.symbolId: dict(digits=s.digits, lot=s.lotSize, min_vol=s.minVolume, step=s.stepVolume, max_vol=s.maxVolume,
                                 swap_long=s.swapLong, swap_short=s.swapShort,
                                 swap_type=opt(s, 'swapCalculationType', MM.ProtoOASwapCalculationType),
                                 swap_3day=opt(s, 'swapRollover3Days', MM.ProtoOADayOfWeek), swap_weekends=opt(s, 'chargeSwapAtWeekends'),
                                 commission=opt(s, 'preciseTradingCommissionRate'), commission_type=opt(s, 'commissionType', MM.ProtoOACommissionType),
                                 pip_position=s.pipPosition if s.HasField('pipPosition') else None) for s in r.symbol}

    def positions(self):
        r = self.call(M.ProtoOAReconcileReq(ctidTraderAccountId=self.acc))
        return [dict(id=p.positionId, symbol=p.tradeData.symbolId, volume=p.tradeData.volume,
                     side='BUY' if p.tradeData.tradeSide == MM.BUY else 'SELL', label=p.tradeData.label, price=p.price,
                     comment=p.tradeData.comment,
                     sl=p.stopLoss if p.HasField('stopLoss') else None)
                for p in r.position]

    def unrealized(self):
        r = self.call(M.ProtoOAGetPositionUnrealizedPnLReq(ctidTraderAccountId=self.acc))
        d = r.moneyDigits if r.HasField('moneyDigits') else self.digits
        return {u.positionId: _money(u.netUnrealizedPnL, d) for u in r.positionUnrealizedPnL}

    def closings(self, from_ms, to_ms):
        """Deals that closed (part of) a position in this window (at most a week per call), oldest first. Read-only."""
        out = []
        r = self.call(M.ProtoOADealListReq(ctidTraderAccountId=self.acc, fromTimestamp=int(from_ms), toTimestamp=int(to_ms), maxRows=1000))
        for d in r.deal:
            if not d.HasField('closePositionDetail'): continue
            x = d.closePositionDetail; k = x.moneyDigits if x.HasField('moneyDigits') else self.digits
            out.append(dict(position=d.positionId, symbol=d.symbolId, at=d.executionTimestamp / 1000, exit=d.executionPrice, entry=x.entryPrice, volume=x.closedVolume or d.filledVolume,
                            gross=_money(x.grossProfit, k), swap=_money(x.swap, k), commission=_money(x.commission, k)))
        return sorted(out, key=lambda q: q['at'])

    def equity(self):
        """Balance + open net P/L (what the firm's loss limits are measured on). Returns (equity, balance)."""
        b = self.trader()['balance']; return b + sum(self.unrealized().values()), b

    def quote(self, symbol_id):
        """Current bid/ask: subscribe, take the first spot event(s) with both sides, unsubscribe."""
        self.call(M.ProtoOASubscribeSpotsReq(ctidTraderAccountId=self.acc, symbolId=[symbol_id])); bid = ask = None; t0 = time.time()
        def take(env):
            nonlocal bid, ask
            s = M.ProtoOASpotEvent(); s.ParseFromString(env.payload)
            if s.symbolId != symbol_id: return
            if s.HasField('bid') and s.bid > 0: bid = s.bid / 1e5
            if s.HasField('ask') and s.ask > 0: ask = s.ask / 1e5
        try:
            for env in [e for e in self.events if e.payloadType == SPOT_EVENT]: take(env)    # events that arrived before the answer
            self.events = [e for e in self.events if e.payloadType != SPOT_EVENT]
            while time.time() - t0 < self.timeout and (bid is None or ask is None):
                env = self._read()
                if env.payloadType == HEARTBEAT: self._send(CMSG.ProtoHeartbeatEvent()); continue
                if env.payloadType == SPOT_EVENT: take(env)
                else: self.events.append(env)
        finally:
            try: self.call(M.ProtoOAUnsubscribeSpotsReq(ctidTraderAccountId=self.acc, symbolId=[symbol_id]))
            except CTraderError: pass
        if bid is None or ask is None: raise CTraderError(f'no quote for symbol {symbol_id} (market closed?)')
        if ask < bid or bid <= 0: raise CTraderError(f'bad quote for symbol {symbol_id}: {bid} / {ask}')
        return bid, ask

    def trendbars(self, symbol_id, from_ms, to_ms, period='M1'):
        """Bid bars (1-minute unless period says otherwise, e.g. 'H1'): [(start_epoch_s, o, h, l, c)], oldest first."""
        r = self.call(M.ProtoOAGetTrendbarsReq(ctidTraderAccountId=self.acc, symbolId=symbol_id, period=getattr(MM, period),
                                               fromTimestamp=int(from_ms), toTimestamp=int(to_ms)))
        return bars_from(r.trendbar)

    # ---------------------------------------------------------------- orders
    last_fill = None                                    # 16 Dec: price of the last fill, for the slippage log (None if not reported)
    def market(self, symbol_id, side, volume, label='argon', comment='', rel_stop=None):
        """Market order; volume in cTrader units (units x 100). rel_stop: stop distance from the fill in 1/100000 of a
        price unit, sent with the order so the stop exists on the server from the first moment. Waits for this order's fill."""
        if int(volume) <= 0: raise CTraderError(f'refusing order volume {volume}')
        tside = MM.BUY if side == 'BUY' else MM.SELL
        req = M.ProtoOANewOrderReq(ctidTraderAccountId=self.acc, symbolId=symbol_id, orderType=MM.MARKET,
                                   tradeSide=tside, volume=int(volume), label=label, comment=comment[:100])
        if rel_stop is not None:
            if int(rel_stop) <= 0: raise CTraderError(f'refusing stop distance {rel_stop}')
            req.relativeStopLoss = int(rel_stop)
        def match(ev): return (ev.HasField('order') and ev.order.tradeData.symbolId == symbol_id and ev.order.tradeData.label == label
                               and not ev.order.closingOrder)
        ev = self.call(req, want=EXEC_EVENT, match=match, until=_done); self.last_fill = fill_price(ev)
        return dict(type=MM.ProtoOAExecutionType.Name(ev.executionType), position=ev.position.positionId if ev.HasField('position') else None,
                    fill=self.last_fill)

    def close_position(self, pos_id, volume):
        if int(volume) <= 0: raise CTraderError(f'refusing close volume {volume}')
        def match(ev): return ev.HasField('position') and ev.position.positionId == pos_id
        ev = self.call(M.ProtoOAClosePositionReq(ctidTraderAccountId=self.acc, positionId=pos_id, volume=int(volume)),
                       want=EXEC_EVENT, match=match, until=_done); self.last_fill = fill_price(ev)
        return MM.ProtoOAExecutionType.Name(ev.executionType)

    def set_stop(self, pos_id, price):
        """Server-side stop loss on a position (a backstop between guard runs)."""
        def match(ev): return ev.HasField('position') and ev.position.positionId == pos_id
        ev = self.call(M.ProtoOAAmendPositionSLTPReq(ctidTraderAccountId=self.acc, positionId=pos_id, stopLoss=float(price)),
                       want=EXEC_EVENT, match=match)
        return MM.ProtoOAExecutionType.Name(ev.executionType)

def bars_from(trendbars):
    """cTrader trendbars (low + deltas, integers x 1e5) -> [(start_epoch_s, o, h, l, c)], oldest first."""
    out = []
    for b in trendbars:
        lo = b.low; out.append((b.utcTimestampInMinutes * 60, (lo + b.deltaOpen) / 1e5, (lo + b.deltaHigh) / 1e5, lo / 1e5, (lo + b.deltaClose) / 1e5))
    return sorted(out)

def _done(ev):
    """An order is finished when it is filled, rejected, cancelled or expired."""
    t = MM.ProtoOAExecutionType.Name(ev.executionType)
    if t in ('ORDER_REJECTED', 'ORDER_CANCEL_REJECTED'): raise CTraderError(f'order {t} (error {ev.errorCode})')
    return t in ('ORDER_FILLED', 'ORDER_CANCELLED', 'ORDER_EXPIRED')

_CLASSES = {}
for _n in dir(M):
    _c = getattr(M, _n)
    if isinstance(_c, type) and hasattr(_c, 'DESCRIPTOR') and 'payloadType' in _c.DESCRIPTOR.fields_by_name:
        try: _CLASSES[_c().payloadType] = _c
        except Exception: pass

def connect_from_env(tries=3):
    """_connect, tried again at once when the line (not the login) fails: one refused connection used to cost a minute, at a job's start the whole job (25 Dec)."""
    for k in range(tries):
        t0 = time.time()
        try: return _connect()
        except (OSError, CTraderError) as e:
            line = isinstance(e, OSError) or any(w in str(e) for w in ('connection closed', 'no answer', 'bad frame'))
            if not line or k == tries - 1 or time.time() - t0 > 8: raise
            time.sleep(1 + 2 * k)
def _connect():
    """App auth + account auth from the environment, with the safety checks: exactly one account, broker name contains
    EXPECTED_BROKER (so a real-money broker account on the same cTrader ID is never touched)."""
    cid, sec = os.environ['CTRADER_CLIENT_ID'], os.environ['CTRADER_CLIENT_SECRET']
    tok = os.environ['CTRADER_ACCESS_TOKEN']; want = os.environ.get('CTRADER_ACCOUNT', '').strip()
    probe = CTrader(live=False).open().auth_app(cid, sec)
    try: accs = probe.accounts(tok)
    finally: probe.close()
    if want: accs = [a for a in accs if str(a['login']) == want]
    if len(accs) != 1: raise CTraderError(f'expected one account for this token, found {len(accs)} (set CTRADER_ACCOUNT to the login number)')
    a = accs[0]; c = CTrader(live=a['live']).open().auth_app(cid, sec).auth_account(a['id'], tok)
    t = c.trader()
    if EXPECTED_BROKER.lower() not in (t['broker'] or '').lower():
        c.close(); raise CTraderError(f'account {a["login"]} is at broker "{t["broker"]}", not {EXPECTED_BROKER}: refusing to touch it')
    c.login = a['login']; c.is_live_host = a['live']; c.broker = t['broker']; c.scope = a.get('scope'); return c
