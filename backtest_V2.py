import yfinance as yf
import pandas as pd

CAPITAL = 60000
RISK = 600
# V3 FINAL - 3 stocks mattum
STOCKS = ["POWERGRID.NS","ITC.NS","SBIN.NS"]

all_trades = []
traded_days_global = set() # 1 naal ku 1 trade mattum

for sym in STOCKS:
    d = yf.download(sym, period="3mo", interval="1d", progress=False, auto_adjust=True)
    if d.empty: continue
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d["EMA50"] = d["Close"].ewm(span=50).mean()
    # 1. Daily Trend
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
        if day in traded_days_global: continue
        if not ("09:15" <= t <= "10:30"): continue

        prev_low = df.loc[i-1, "Low"]
        curr_low = df.loc[i, "Low"]
        curr_close = df.loc[i, "Close"]
        curr_open = df.loc[i, "Open"]

        # 2. Sweep + 3. Retest
        if not (curr_low < prev_low and curr_close > prev_low): continue
        # 3. Retest confirm - close > prev high
        if not (curr_close > df.loc[i-1, "High"]): continue
        # 4. FVG - 2 candle munnadi High vida close mela
        if not (df.loc[i-2, "High"] < curr_close): continue
        # 5. Displacement - periya candle + volume
        if not (curr_close > curr_open and df.loc[i, "Volume"] > df.loc[i, "VolAvg"]): continue

        entry = curr_close
        sl = curr_low
        risk_ps = entry - sl
        if risk_ps <= 0: continue
        qty = int(RISK / risk_ps)
        if qty <= 0: continue
        t1 = entry + risk_ps * 1  # 1:1 - 50% book
        t2 = entry + risk_ps * 2  # 1:2 - meethi 50%

        pnl, res = 0, "CLOSE"
        partial_done = False
        cur_sl = sl
        for j in range(i+1, min(i+9, len(df))):
            if df.loc[j, "DateOnly"] != day: break
            # SL hit
            if df.loc[j, "Low"] <= cur_sl:
                if partial_done:
                    pnl, res = RISK * 0.5, "BE" # 1:1 la 50% eduthachu, meethi breakeven
                else:
                    pnl, res = -RISK, "SL"
                break
            # 1:1 hit - 50% book, SL -> Entry
            if not partial_done and df.loc[j, "High"] >= t1:
                partial_done = True
                cur_sl = entry
            # 1:2 hit - full win
            if partial_done and df.loc[j, "High"] >= t2:
                pnl, res = RISK * 1.5, "WIN" # 0.5 + 1.0
                break
            if j == min(i+8, len(df)-1):
                # Day end CLOSE
                close_pnl = (df.loc[j, "Close"] - entry) * qty
                if partial_done:
                    pnl = round(RISK * 0.5 + close_pnl * 0.5, 2)
                else:
                    pnl = round(close_pnl, 2)
                res = "CLOSE"
        traded_days_global.add(day)
        all_trades.append({"Stock": sym.replace(".NS",""), "Date": str(day), "Month": str(day)[:7], "Result": res, "PnL": round(pnl,2)})

trades = pd.DataFrame(all_trades)
print("TOTAL TRADES:", len(trades))
print("TOTAL PNL:", round(trades["PnL"].sum(),2) if len(trades) else 0)
print("WIN:", (trades["Result"]=="WIN").sum() if len(trades) else 0, "SL:", (trades["Result"]=="SL").sum() if len(trades) else 0, "BE:", (trades["Result"]=="BE").sum() if len(trades) else 0, "CLOSE:", (trades["Result"]=="CLOSE").sum() if len(trades) else 0)
print("\n--- STOCK WISE ---")
print(trades.groupby("Stock")["PnL"].sum().sort_values(ascending=False).to_string() if len(trades) else "No trades")
print("\n--- MONTH WISE ---")
print(trades.groupby("Month")["PnL"].sum().to_string() if len(trades) else "No trades")