# V15.6 - GITHUB ACTIONS - Phone off aana kooda odum
import os
import requests

BOT_TOKEN = os.getenv("9224001003:AAHCepQmRNc7dJYRHFnJ0IjB6ban_TqxN9k")
CHAT_ID = os.getenv("7549406203")
CAPITAL = 50000
RISK_PCT = 1.0
MAX_SL_PCT = 0.30

SYMBOLS = ["INFY.NS", "SBIN.NS", "ICICIBANK.NS",
"RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"]

def send_tg(msg):
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    try:
        requests.post(url, data=data, timeout=10)
    except Exception as e:
        print(e)

def get_live(sym):
    url1 = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=5d&interval=1d"
    url2 = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym + "?range=1d&interval=1m"
    try:
        h = {"User-Agent": "Mozilla/5.0"}
        j1 = requests.get(url1, headers=h, timeout=10).json()
        r1 = j1["chart"]["result"][0]["indicators"]["quote"][0]
        pdh = r1["high"][-2]
        pdl = r1["low"][-2]
        j2 = requests.get(url2, headers=h, timeout=10).json()
        closes = j2["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        entry = None
        for c in reversed(closes):
            if c is not None:
                entry = c
                break
        if entry is None or pdh is None or pdl is None:
            return None
        return pdh, pdl, entry
    except Exception as e:
        print(sym, e)
        return None

def calc_levels(entry, dr, pdl, pdh):
    if dr == "LONG":
        sl = pdl - 0.05
        risk = entry - sl
        t1 = entry + risk * 1.5
        t2 = entry + risk * 2.5
        if t2 > pdh:
            t2 = pdh
    else:
        sl = pdh + 0.05
        risk = sl - entry
        t1 = entry - risk * 1.5
        t2 = entry - risk * 2.5
        if t2 < pdl:
            t2 = pdl
    if risk <= 0:
        return None
    sl_pct = risk / entry * 100
    return round(sl, 2), round(t1, 2), round(t2, 2), round(sl_pct, 2), round(risk, 2)

def scan(sym):
    d = get_live(sym)
    if not d:
        return None
    pdh, pdl, entry = d
    name = sym.replace(".NS", "")
    print(name, "Price:", round(entry, 2), "PDL:", round(pdl, 2), "PDH:", round(pdh, 2))
    if entry > pdl and entry <= pdl * 1.005:
        lv = calc_levels(entry, "LONG", pdl, pdh)
        if not lv:
            return None
        sl, t1, t2, sl_pct, risk = lv
        if sl_pct > MAX_SL_PCT or sl >= entry:
            return None
        return [name, "LONG", round(entry, 2), sl, t1, t2, sl_pct, risk, round(pdh, 2), round(pdl, 2)]
    if entry < pdh and entry >= pdh * 0.995:
        lv = calc_levels(entry, "SHORT", pdl, pdh)
        if not lv:
            return None
        sl, t1, t2, sl_pct, risk = lv
        if sl_pct > MAX_SL_PCT or sl <= entry:
            return None
        return [name, "SHORT", round(entry, 2), sl, t1, t2, sl_pct, risk, round(pdh, 2), round(pdl, 2)]
    return None

def fmt(s):
    name, dr, entry, sl, t1, t2, sl_pct, risk, pdh, pdl = s
    risk_amt = CAPITAL * RISK_PCT / 100
    qty = int(risk_amt / risk)
    msg = "V15.6 GITHUB | " + dr + "\n\n"
    msg += name + " " + dr + "\n"
    msg += "Entry: " + str(entry) + "\n"
    msg += "SL: " + str(sl) + " (" + str(sl_pct) + "%)\n"
    msg += "T1: " + str(t1) + " (1:1.5)\n"
    msg += "T2: " + str(t2) + " (1:2.5)\n\n"
    msg += "PDH: " + str(pdh) + " | PDL: " + str(pdl) + "\n\n"
    msg += "Capital: " + str(CAPITAL) + " | Risk: " + str(risk_amt) + "\n"
    msg += "Qty: " + str(qty) + " shares\n"
    msg += "Loss: -" + str(risk_amt) + " | T1: +" + str(int(risk_amt*1.5)) + " | T2: +" + str(int(risk_amt*2.5)) + "\n\n"
    msg += "Judas Confirm panni entry podu!"
    return msg

print("V15.6 SCAN STARTED")
found = 0
for sym in SYMBOLS:
    s = scan(sym)
    if s:
        send_tg(fmt(s))
        found += 1
        print("Sent:", s[0], s[1])
if found == 0:
    print("No Signal - No Trade = Safe")
