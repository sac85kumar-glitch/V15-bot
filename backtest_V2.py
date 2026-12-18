import yfinance as yf
import pandas as pd

CAPITAL = 60000
RISK = 600
# V3 - Top 5 mattum
STOCKS = ["POWERGRID.NS","MARUTI.NS","KOTAKBANK.NS","ITC.NS","SBIN.NS"]

all_trades = []
traded_days_global = set()  # 1 naal ku total 1 trade mattum

for sym in STOCKS:
    d = yf.download(sym, period="3mo", interval="1d", progress=False, auto_adjust=True)
    if d.empty: continue
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d["EMA50"] = d["Close"].ewm(span=50).mean()
    trend_up = d["Close"].iloc[-1] > d["EMA50"].iloc[-1]
    if not trend_up: continue

    df = yf.download(sym, period="60d", interval="15m", progress=False, auto_adjust=True)
    if df.empty: continue
    if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df["DateOnly"] = pd.to_datetime(df["Datetime"]).dt.date
    df["Time"] = pd.to_datetime(df["Datetime"]).dt.strftime("%H:%M")
    df["VolAvg"] = df["Volume"].rolling(20).mean()

    for i in range(3, len(df)):
        day = df.loc[i, "DateOnly"]
        t = df.loc[i, "Time"]
        if day in traded_days_global: continue  # antha naal already 1 trade aayiduchu
        if not ("09:15" <= t <= "10:30"): continue
        if not trend_up: continue

        prev_low = df.loc[i-1, "Low"]
        curr_low = df.loc[i, "Low"]
        curr_close = df.loc[i, "Close"]
        curr_open = df.loc[i, "Open"]
        # 1. Sweep + Reclaim
        if not (curr_low < prev_low and curr_close > prev_low): continue
        # 2. Strong Reclaim - close > open + close > prev high (FVG approx)
        if not (curr_close > curr_open and curr_close > df.loc[i-1, "High"]): continue
        # 3. Volume confirm - ipo volume avg vida perusa irukanum
        if not (df.loc[i, "Volume"] > df.loc[i, "VolAvg"]): continue
        # 4. FVG - gap: 2 candle munnadi high vida ipo low perusa iruka koodathu / gap irukanum
        if not (df.loc[i-2, "High"] < curr_close): continue

        entry = curr_close
        sl = curr_low
        risk_ps = entry - sl
        if risk_ps <= 0: continue
        qty = int(RISK / risk_ps)
        if qty <= 0: continue
        target = entry + risk_ps * 2

        pnl, res = 0, "CLOSE"
        for j in range(i+1, min(i+9, len(df))):
            if df.loc[j, "DateOnly"] != day: break
            if df.loc[j, "Low"] <= sl:
                pnl, res = -RISK, "SL"; break
            if df.loc[j, "High"] >= target:
                pnl, res = RISK*2, "WIN"; break
            if j == min(i+8, len(df)-1):
                pnl = round((df.loc[j, "Close"] - entry) * qty, 2); res = "CLOSE"
        traded_days_global.add(day)
        all_trades.append({"Stock": sym.replace(".NS",""), "Date": str(day), "Month": str(day)[:7], "Result": res, "PnL": round(pnl,2)})

trades = pd.DataFrame(all_trades)
print("TOTAL TRADES:", len(trades))
print("TOTAL PNL:", round(trades["PnL"].sum(),2) if len(trades) else 0)
print("WIN:", (trades["Result"]=="WIN").sum() if len(trades) else 0, "SL:", (trades["Result"]=="SL").sum() if len(trades) else 0)
print("\n--- STOCK WISE ---")
print(trades.groupby("Stock")["PnL"].sum().sort_values(ascending=False).to_string() if len(trades) else "No trades")
print("\n--- MONTH WISE ---")
print(trades.groupby("Month")["PnL"].sum().to_string() if len(trades) else "No trades")