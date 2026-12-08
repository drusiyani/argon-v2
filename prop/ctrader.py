"""Small synchronous client for the cTrader Open API (protobuf over TLS, port 5035), for the prop account bot.

Credentials come only from environment variables (GitHub secrets): CTRADER_CLIENT_ID, CTRADER_CLIENT_SECRET,
CTRADER_ACCESS_TOKEN, CTRADER_REFRESH_TOKEN, and optionally CTRADER_ACCOUNT (the trader login number, to pick one
account when the token sees several). Nothing here prints a secret.
Message classes come from the official `ctrader-open-api` package; framing is 4-byte big-endian length + ProtoMessage."""
import os, ssl, socket, struct, time
from ctrader_open_api.messages import OpenApiMessages_pb2 as M, OpenApiModelMessages_pb2 as MM
from ctrader_open_api.messages import OpenApiCommonMessages_pb2 as CMSG

HOSTS = {True: 'live.ctraderapi.com', False: 'demo.ctraderapi.com'}; PORT = 5035
HEARTBEAT = 51; ERROR_RES = 50; OA_ERROR = 2142; EXEC_EVENT = 2126; ORDER_ERROR_EVENT = 2132; SPOT_EVENT = 2131

class CTraderError(Exception): pass

def _res_type(req):
    """Response payload type for a request class: ProtoOAxxxReq -> ProtoOAxxxRes."""
    name = type(req).__name__[:-3] + 'Res'; return getattr(M, name)().payloadType if hasattr(M, name) else None

class CTrader:
    def __init__(self, live, timeout=20):
        self.host = HOSTS[bool(live)]; self.timeout = timeout; self.sock = None; self.acc = None; self.n = 0; self.events = []

    # ---------------------------------------------------------------- wire
    def open(self):
        raw = socket.create_connection((self.host, PORT), timeout=self.timeout)
        self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=self.host); return self

    def close(self):
        try: self.sock and self.sock.close()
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
        k = struct.unpack('>I', exact(4))[0]; env = CMSG.ProtoMessage(); env.ParseFromString(exact(k)); return env

    def call(self, req, want=None, extra_ok=(), until=None):
        """Send req, return the parsed response. Heartbeats are answered, unrelated events are kept in self.events.
        until: for execution events, keep reading until until(msg) is true (e.g. the order is filled)."""
        mid = self._send(req); want = want or _res_type(req); t0 = time.time()
        while time.time() - t0 < self.timeout:
            env = self._read(); pt = env.payloadType
            if pt == HEARTBEAT: self._send(CMSG.ProtoHeartbeatEvent()); continue
            if pt in (OA_ERROR, ERROR_RES) and (env.clientMsgId in ('', mid)):
                e = M.ProtoOAErrorRes() if pt == OA_ERROR else CMSG.ProtoErrorRes(); e.ParseFromString(env.payload)
                raise CTraderError(f'{type(req).__name__}: {e.errorCode} {getattr(e, "description", "")}')
            if pt == ORDER_ERROR_EVENT and env.clientMsgId == mid:
                e = M.ProtoOAOrderErrorEvent(); e.ParseFromString(env.payload); raise CTraderError(f'order error: {e.errorCode} {e.description}')
            if pt == want or pt in extra_ok:
                cls = _CLASSES.get(pt); out = cls(); out.ParseFromString(env.payload)
                if until is None or until(out): return out
                continue
            self.events.append(env)
        raise CTraderError(f'{type(req).__name__}: no answer in {self.timeout}s')

    # ---------------------------------------------------------------- session
    def auth_app(self, cid, secret): self.call(M.ProtoOAApplicationAuthReq(clientId=cid, clientSecret=secret)); return self

    def refresh(self, refresh_token):
        r = self.call(M.ProtoOARefreshTokenReq(refreshToken=refresh_token)); return r.accessToken, r.refreshToken, r.expiresIn

    def accounts(self, token):
        r = self.call(M.ProtoOAGetAccountListByAccessTokenReq(accessToken=token))
        return [dict(id=a.ctidTraderAccountId, live=a.isLive, login=a.traderLogin) for a in r.ctidTraderAccount]

    def auth_account(self, acc_id, token):
        self.call(M.ProtoOAAccountAuthReq(ctidTraderAccountId=acc_id, accessToken=token)); self.acc = acc_id; return self

    # ---------------------------------------------------------------- reads
    def trader(self):
        t = self.call(M.ProtoOATraderReq(ctidTraderAccountId=self.acc)).trader; d = 10 ** (t.moneyDigits or 2)
        return dict(balance=t.balance / d, login=t.traderLogin, broker=t.brokerName, leverage=t.leverageInCents / 100,
                    deposit_asset=t.depositAssetId, money_digits=t.moneyDigits or 2)

    def symbols(self):
        r = self.call(M.ProtoOASymbolsListReq(ctidTraderAccountId=self.acc))
        return {s.symbolName: s.symbolId for s in r.symbol if s.enabled}

    def symbol_info(self, ids):
        r = self.call(M.ProtoOASymbolByIdReq(ctidTraderAccountId=self.acc, symbolId=list(ids)))
        return {s.symbolId: dict(digits=s.digits, lot=s.lotSize, min_vol=s.minVolume, step=s.stepVolume, max_vol=s.maxVolume,
                                 swap_long=s.swapLong, swap_short=s.swapShort) for s in r.symbol}

    def positions(self):
        r = self.call(M.ProtoOAReconcileReq(ctidTraderAccountId=self.acc))
        return [dict(id=p.positionId, symbol=p.tradeData.symbolId, volume=p.tradeData.volume,
                     side='BUY' if p.tradeData.tradeSide == MM.BUY else 'SELL', label=p.tradeData.label, price=p.price)
                for p in r.position]

    def unrealized(self):
        r = self.call(M.ProtoOAGetPositionUnrealizedPnLReq(ctidTraderAccountId=self.acc)); d = 10 ** (r.moneyDigits or 2)
        return {u.positionId: u.netUnrealizedPnL / d for u in r.positionUnrealizedPnL}

    def equity(self):
        """Balance + open net P/L (what the firm's loss limits are measured on)."""
        return self.trader()['balance'] + sum(self.unrealized().values())

    def quote(self, symbol_id, digits=5):
        """Current bid/ask: subscribe, take the first spot event with both sides, unsubscribe. Prices arrive as integers x 1e5."""
        self.call(M.ProtoOASubscribeSpotsReq(ctidTraderAccountId=self.acc, symbolId=[symbol_id])); bid = ask = None; t0 = time.time()
        try:
            while time.time() - t0 < self.timeout and (bid is None or ask is None):
                env = self._read()
                if env.payloadType == HEARTBEAT: self._send(CMSG.ProtoHeartbeatEvent()); continue
                if env.payloadType != SPOT_EVENT: self.events.append(env); continue
                s = M.ProtoOASpotEvent(); s.ParseFromString(env.payload)
                if s.symbolId != symbol_id: continue
                if s.HasField('bid'): bid = s.bid / 1e5
                if s.HasField('ask'): ask = s.ask / 1e5
        finally:
            try: self.call(M.ProtoOAUnsubscribeSpotsReq(ctidTraderAccountId=self.acc, symbolId=[symbol_id]))
            except CTraderError: pass
        if bid is None or ask is None: raise CTraderError(f'no quote for symbol {symbol_id}')
        return bid, ask

    # ---------------------------------------------------------------- orders
    def market(self, symbol_id, side, volume, label='argon', comment=''):
        """Market order; volume in cTrader units (units x 100). Waits for the execution event of this order."""
        req = M.ProtoOANewOrderReq(ctidTraderAccountId=self.acc, symbolId=symbol_id, orderType=MM.MARKET,
                                   tradeSide=MM.BUY if side == 'BUY' else MM.SELL, volume=int(volume), label=label, comment=comment)
        ev = self.call(req, want=EXEC_EVENT, until=_done); return dict(type=MM.ProtoOAExecutionType.Name(ev.executionType),
                                                          position=ev.position.positionId if ev.HasField('position') else None)

    def close_position(self, pos_id, volume):
        ev = self.call(M.ProtoOAClosePositionReq(ctidTraderAccountId=self.acc, positionId=pos_id, volume=int(volume)), want=EXEC_EVENT, until=_done)
        return MM.ProtoOAExecutionType.Name(ev.executionType)

def _done(ev):
    """An order is finished when it is filled (or partly filled and the rest cancelled), rejected, cancelled or expired."""
    t = MM.ProtoOAExecutionType.Name(ev.executionType)
    if t in ('ORDER_REJECTED', 'ORDER_CANCEL_REJECTED'): raise CTraderError(f'order {t} (error {ev.errorCode})')
    return t in ('ORDER_FILLED', 'ORDER_CANCELLED', 'ORDER_EXPIRED')

_CLASSES = {}
for _n in dir(M):
    _c = getattr(M, _n)
    if isinstance(_c, type) and hasattr(_c, 'DESCRIPTOR') and 'payloadType' in _c.DESCRIPTOR.fields_by_name:
        try: _CLASSES[_c().payloadType] = _c
        except Exception: pass

def connect_from_env(live=None):
    """App auth + account auth from the environment. live=None: use whatever the token's account says."""
    cid, sec = os.environ['CTRADER_CLIENT_ID'], os.environ['CTRADER_CLIENT_SECRET']
    tok = os.environ['CTRADER_ACCESS_TOKEN']; want = os.environ.get('CTRADER_ACCOUNT', '').strip()
    probe = CTrader(live=False).open().auth_app(cid, sec)
    try: accs = probe.accounts(tok)
    finally: probe.close()
    if want: accs = [a for a in accs if str(a['login']) == want]
    if len(accs) != 1: raise CTraderError(f'expected one account for this token, found {len(accs)} (set CTRADER_ACCOUNT to the login number)')
    a = accs[0]; c = CTrader(live=a['live'] if live is None else live).open().auth_app(cid, sec).auth_account(a['id'], tok)
    c.login = a['login']; c.is_live_host = a['live']; return c
