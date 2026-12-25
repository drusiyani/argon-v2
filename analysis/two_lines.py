"""Can two programs use the prop account's connection at the same time? (25 Dec 2026; read-only, no orders.) The currency tickets would run beside the rules loop on a connection of their own.
Opens two, works on both at once for some minutes (balance, positions, minute bars, live quotes of 18 pairs on one and the Nasdaq on the other, heartbeats), closes one and checks that the other lives on. Then the server's clock against public time servers: the tickets are sent to the second.
Prints yes / no and milliseconds only. Runs on the UK server. python analysis/two_lines.py [minutes]"""
import os, sys, time, socket, struct, select, statistics as st, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop')); import ctrader as CT, bot as B
FX = 'EURUSD GBPUSD USDJPY USDCAD EURJPY AUDUSD USDCHF EURGBP NZDUSD EURCHF EURAUD GBPJPY CADJPY CHFJPY GBPAUD GBPCAD EURCAD XAUUSD'.split()
def ntp(host):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(3); m = b'\x1b' + 47 * b'\0'; t0 = time.time(); s.sendto(m, (host, 123)); d, _ = s.recvfrom(48); t3 = time.time(); u = lambda k: struct.unpack('!I', d[k:k + 4])[0] - 2208988800 + struct.unpack('!I', d[k + 4:k + 8])[0] / 2 ** 32; t1, t2 = u(32), u(40); return ((t1 - t0) + (t2 - t3)) / 2, t3 - t0
def clean(e): return f"{type(e).__name__} {''.join(ch for ch in str(e) if not ch.isdigit())[:120]}"
def timed(f, L):
    t = time.time(); r = f(); L.append(1000 * (time.time() - t)); return r
def pump(c, ids, sec):
    n = 0; end = time.time() + sec
    while time.time() < end:
        if c.sock.pending() or select.select([c.sock], [], [], .05)[0]:
            e = c._read(); n += e.payloadType == CT.SPOT_EVENT
            if e.payloadType == CT.HEARTBEAT: c.ping()
    return n
def main(minutes=4):
    for h in ('time.google.com', 'time.cloudflare.com', 'ntp.ubuntu.com'):
        try: o, d = ntp(h); print(f'clock against {h}: {1000 * o:+.1f} ms (round trip {1000 * d:.0f} ms)')
        except Exception as e: print(h, clean(e))
    t = time.time(); a = CT.connect_from_env(); print('first connection', round(time.time() - t, 2), 's'); t = time.time(); b = CT.connect_from_env(); print('second connection beside it', round(time.time() - t, 2), 's'); by = {B.norm(n): i for n, i in a.symbols().items()}; ids = [by[s] for s in FX if s in by]; nq = next((by[n] for n in ('NAS100', 'US100', 'USTEC') if n in by), None); print('pairs found', len(ids), 'of', len(FX), '| Nasdaq', nq is not None)
    L, H = {'a': [], 'b': []}, {'a': [], 'b': []}; err = []; b.call(CT.M.ProtoOASubscribeSpotsReq(ctidTraderAccountId=b.acc, symbolId=ids, subscribeToSpotTimestamp=True)); print('18 pairs subscribed on the second, answers at once', sum(e.payloadType == CT.SPOT_EVENT for e in b.events)); b.events = []; ev = 0
    try: b.call(CT.M.ProtoOASubscribeSpotsReq(ctidTraderAccountId=b.acc, symbolId=ids[:1])); print('subscribing twice: accepted')
    except Exception as e: print('subscribing twice:', clean(e))
    end = time.time() + 60 * minutes; k = 0; now = int(time.time()); last = now - (now % 86400) - 2 * 86400 + 15 * 3600
    while time.time() < end:
        k += 1
        for nm, c in (('a', a), ('b', b)):
            try: timed(lambda: c.trader(), L[nm]); timed(lambda: c.positions(), L[nm]); timed(lambda: c.trendbars(nq if nm == 'a' else ids[k % len(ids)], (last - 3600) * 1000, last * 1000), H[nm])
            except Exception as e: err.append((nm, clean(e)))
        ev += pump(b, ids, .3); a.ping(); b.ping(); time.sleep(1.2)
        if k % 40 == 0: time.sleep(20)                                                 # a quiet stretch, as between two checks
    print('rounds', k, 'errors', len(err), err[:4]); print('quotes on the second connection meanwhile', ev)
    for nm in 'ab': print(nm, 'account answers, ms: middle', round(st.median(L[nm]), 1), 'slowest', round(max(L[nm])), '| minute bars: middle', round(st.median(H[nm]), 1), 'slowest', round(max(H[nm])))
    n = 0; t = time.time()                                                             # the 17 bars before a flow minute, at the pace the program will use
    for i in ids[:17]:
        try: b.trendbars(i, (last - 300) * 1000, (last - 230) * 1000); n += 1
        except Exception as e: print('history at pace', clean(e))
        time.sleep(max(0, .24 - (time.time() - t) % .24))
    print('17 bars at pace:', n, 'answers in', round(time.time() - t, 1), 's'); b.close(); ok = a.trader()['balance'] > 0 and isinstance(a.positions(), list); print('second closed, first still works:', ok); a.close()
if __name__ == '__main__': main(float(sys.argv[1]) if len(sys.argv) > 1 else 4)
