import os, json, urllib.request, urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo

def send(msg):
    t = os.getenv("9111576775:AAFFBzTgXocG3L4pXnt_hHUclR9hnLGhLBE")
    i = os.getenv("7549406203")
    data = urllib.parse.urlencode({"chat_id": i, "text": msg}).encode()
    r = urllib.request.urlopen(f"https://api.telegram.org/bot{t}/sendMessage", data=data, timeout=20)
    print("Telegram:", r.status, r.read().decode())

url = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=15m&limit=50"
d = json.loads(urllib.request.urlopen(url, timeout=20).read())
c = [[float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in d]
o, close = c[-1][0], c[-1][3]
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
    msg = f"BUY Entry {close:.0f} SL {close*0.9965:.0f} Target {close*1.007:.0f}"
    print(msg)
    send(msg)
else:
    print("NO TRADE")
    if os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch":
        send(f"Test OK thala\nBTC: {close:.0f}\nKillZone: {kill} Sweep: {sweep} Displacement: {disp}\nNO TRADE")