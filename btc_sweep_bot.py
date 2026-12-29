import json, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

url = "https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=15"
data = json.load(urllib.request.urlopen(url))
rows = list(data["result"].values())[0]
c = [[float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in rows[:-1]]
o, h, l, close = c[-1]

now = datetime.now(ZoneInfo("Asia/Kolkata"))
m = now.hour * 60 + now.minute
kill = (390 <= m <= 630) or (750 <= m <= 930) or (1050 <= m <= 1230)

liq = min(x[2] for x in c[-21:-1])
swing = max(x[1] for x in c[-6:-1])
sweep = any(x[2] < liq and x[3] > liq for x in c[-8:])
avg = sum(abs(x[3] - x[0]) for x in c[-15:]) / 15
disp = close > swing and close > o and abs(close - o) > avg * 1.2

print("Time:", now)
print("BTC:", close)
print("KillZone:", kill, "Sweep:", sweep, "Displacement:", disp)

if kill and sweep and disp:
    print(f"BUY Entry {close:.0f} SL {close*0.9965:.0f} Target {close*1.007:.0f}")
else:
    print("NO TRADE")