import yfinance as yf
import pandas as pd

CAPITAL = 60000
RISK = 600  # 1%
STOCKS = ["RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","INFY.NS","TCS.NS",
"SBIN.NS","TATAMOTORS.NS","TITAN.NS","ITC.NS","LT.NS","AXISBANK.NS",
"KOTAKBANK.NS","BHARTIARTL.NS","HINDUNILVR.NS","ASIANPAINT.NS",
"MARUTI.NS","SUNPHARMA.NS","TATASTEEL.NS","JSWSTEEL.NS","BAJFINANCE.NS",
"ADANIENT.NS","POWERGRID.NS","NTPC.NS","ONGC.NS","COALINDIA.NS"]

all_trades = []

for sym in STOCKS:
    df = yf.download(sym, period="1y", interval="1d", progress=False, auto_adjust=True)
    if df.empty or len(df) < 30:
        continue
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    for i in range(2, len(df)):
        # V2 approx on Daily: Sweep + Reclaim
        prev_low = df.loc[i-1, "Low"]
        curr_low = df.loc[i, "Low"]
        curr_close = df.loc[i, "Close"]
        prev_close = df.loc[i-1, "Close"]
        # Long: sweep below prev low, reclaim close above prev low
        if curr_low < prev_low and curr_close > prev_low:
            entry = curr_close
            sl = curr_low
            risk_per_share = entry - sl
            if risk_per_share <= 0:
                continue
            qty = int(RISK / risk_per_share)
            if qty <= 0:
                continue
            target = entry + (risk_per_share * 2)  # RR 1:2
            # Next day outcome
            if i+1 < len(df):
                nxt = df.loc[i+1]
                if nxt["Low"] <= sl:
                    pnl = -RISK
                    res = "SL"
                elif nxt["High"] >= target:
                    pnl = RISK * 2
                    res = "WIN"
                else:
                    pnl = (nxt["Close"] - entry) * qty
                    res = "CLOSE"
                all_trades.append({"Stock": sym.replace(".NS",""), "Date": df.loc[i, "Date"], "Month": pd.to_datetime(df.loc[i, "Date"]).strftime("%Y-%m"), "Result": res, "PnL": round(pnl, 2)})

trades = pd.DataFrame(all_trades)
print("TOTAL TRADES:", len(trades))
print("TOTAL PNL:", round(trades["PnL"].sum(), 2) if len(trades) else 0)
print("\n--- STOCK WISE ---")
print(trades.groupby("Stock")["PnL"].sum().sort_values(ascending=False).to_string() if len(trades) else "No trades")
print("\n--- MONTH WISE ---")
print(trades.groupby("Month")["PnL"].sum().to_string() if len(trades) else "No trades")
print("\n--- MONTH x STOCK ---")
print(trades.groupby(["Month","Stock"])["PnL"].sum().to_string() if len(trades) else "No trades")