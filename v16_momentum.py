# V16.1 - MOMENTUM + DISCOUNT
import requests, datetime, os

TELEGRAM_TOKEN = os.environ.get("9224001003:AAHCepQmRNc7dJYRHFnJ0IjB6ban_TqxN9k")
CHAT_ID = os.environ.get("7549406203")

SYMBOLS = ["COALINDIA.NS","TATAPOWER.NS","TATASTEEL.NS","HDFCBANK.NS","NTPC.NS","POWERGRID.NS","ITC.NS","SBIN.NS","RELIANCE.NS","INFY.NS","TATAMOTORS.NS","HINDUNILVR.NS","IRFC.NS","NHPC.NS","ONGC.NS","TITAN.NS","LT.NS","ICICIBANK.NS"]

def send(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=10)

def check(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=6mo&interval=1d"
    try:
        r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=15).json()
        res = r['chart']['result'][0]
        closes = [x for x in res['indicators']['quote'][0]['close'] if x]
        vols = [x for x in res['indicators']['quote'][0]['volume'] if x]
        if len(closes) < 50: return None
        close = closes[-1]
        low = min(closes); high = max(closes)
        avg20 = sum(closes[-20:])/20
        avg_vol = sum(vols[-20:])/20
        mom1m = ((close - closes[-22])/closes[-22])*100
        mom1w = ((close - closes[-6])/closes[-6])*100
        discount_top = low + (high-low)*0.382
        in_discount = close <= discount_top
        above_avg = close > avg20
        vol_high = vols[-1] > avg_vol*1.2
        score = 0
        if in_discount: score += 30
        if above_avg: score += 25
        if vol_high: score += 20
        if mom1w > 0: score += 15
        if mom1m > -2: score += 10
        return {"sym":sym,"close":close,"mom1w":mom1w,"mom1m":mom1m,"score":score,"in_discount":in_discount,"above_avg":above_avg}
    except: return None

def run():
    now = datetime.datetime.now().strftime("%d %b %I:%M %p")
    msg = f"🔥 V16.1 MOMENTUM SCAN - {now}\n\n"
    found = 0
    for s in SYMBOLS:
        d = check(s)
        if d and d['score'] >= 70:
            found += 1
            tag = "DISCOUNT + MOMENTUM" if d['in_discount'] and d['above_avg'] else "MOMENTUM" if d['above_avg'] else "DISCOUNT WATCH"
            msg += f"✅ {d['sym']} @ {d['close']:.2f} - {tag}\n1W: {d['mom1w']:.1f}% | 1M: {d['mom1m']:.1f}% | Score: {d['score']}/100\n\n"
    if found == 0:
        msg += "Ipo strong momentum illa thala - Wait pannu!\n"
    msg += "\nShortlist mattum. 15M la FVG + MSS confirm pannitu than entry."
    send(msg)
    print(msg)

if __name__ == "__main__":
    run()