import yfinance as yf
import pandas as pd

CAPITAL = 60000
RISK = 600
STOCKS = ["RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","INFY.NS","TCS.NS",
"SBIN.NS","TITAN.NS","ITC.NS","LT.NS","AXISBANK.NS",
"KOTAKBANK.NS","BHARTIARTL.NS","HINDUNILVR.NS","ASIANPAINT.NS",
"MARUTI.NS","SUNPHARMA.NS","TATASTEEL.NS","JSWSTEEL.NS","BAJFINANCE.NS",
"ADANIENT.NS","POWERGRID.NS","NTPC.NS","ONGC.NS","COALINDIA.NS","TATAMOTORS.NS"]

all_trades = []

for sym in STOCKS:
    # Daily Trend Filter
    d = yf.download(sym, period="3mo", interval="1d", progress=False, auto_adjust=True)
    if d.empty: continue
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d["EMA50"] = d["Close"].ewm(span=50).mean()
    trend_up = d["Close"].iloc[-1] > d["EMA50"].iloc[-1]

    # 15M - last 60 days only (Yahoo limit)
    df = yf.download(sym, period="60d", interval="15m", progress=False, auto_adjust=True)
    if df.empty: continue
    if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df["DateOnly"] = pd.to_datetime(df["Datetime"]).dt.date
    df["Time"] = pd.to_datetime(df["Datetime"]).dt.strftime("%H:%M")
    traded_days = set()

    for i in range(2, len(df)):
        day = df.loc[i, "DateOnly"]
        t = df.loc[i, "Time"]
        # Killzone 9:15 - 10:30 mattum + 1 trade / day / stock
        if not ("09:15" <= t <= "10:30"): continue
        if day in traded_days: continue
        # Daily Trend: up trend la Long mattum
        if not trend_up: continue

        prev_low = df.loc[i-1, "Low"]
        curr_low = df.loc[i, "Low"]
        curr_close = df.loc[i, "Close"]
        # Sweep + Reclaim
        if not (curr_low < prev_low and curr_close > prev_low): continue
        # FVG / OB confirm: reclaim candle green + close > open
        if not (curr_close > df.loc[i, "Open"]): continue

        entry = curr_close
        sl = curr_low
        risk_ps = entry - sl
        if risk_ps <= 0: continue
        qty = int(RISK / risk_ps)
        if qty <= 0: continue
        target = entry + risk_ps * 2

        # Same day la outcome check - next 15M candles
        pnl, res = 0, "CLOSE"
        for j in range(i+1, min(i+9, len(df))):
            if df.loc[j, "DateOnly"] != day: break
            if df.loc[j, "Low"] <= sl:
                pnl, res = -RISK, "SL"; break
            if df.loc[j, "High"] >= target:
                pnl, res = RISK*2, "WIN"; break
            if j == min(i+8, len(df)-1):
                pnl = round((df.loc[j, "Close"] - entry) * qty, 2); res = "CLOSE"
        traded_days.add(day)
        all_trades.append({"Stock": sym.replace(".NS",""), "Date": str(day), "Month": str(day)[:7], "Result": res, "PnL": round(pnl,2)})

trades = pd.DataFrame(all_trades)
print("TOTAL TRADES:", len(trades))
print("TOTAL PNL:", round(trades["PnL"].sum(),2) if len(trades) else 0)
print("WIN:", (trades["Result"]=="WIN").sum() if len(trades) else 0, "SL:", (trades["Result"]=="SL").sum() if len(trades) else 0)
print("\n--- STOCK WISE ---")
print(trades.groupby("Stock")["PnL"].sum().sort_values(ascending=False).to_string() if len(trades) else "No trades")
print("\n--- MONTH WISE ---")
print(trades.groupby("Month")["PnL"].sum().to_string() if len(trades) else "No trades")
print("\n--- MONTH x STOCK ---")
print(trades.groupby(["Month","Stock"])["PnL"].sum().to_string() if len(trades) else "No trades")