import yfinance as yf
import pandas as pd

def fetch_massive_market_data():
    print("Fetching massive historical market dataset... this may take a minute.")
    
    # Top 40 Blue-chip stocks + 10 Crypto pairs (Crypto trades 24/7 for maximum rows)
    tickers = [
        "AAPL", "MSFT", "NVDA", "TSLA", "AMZN", "GOOGL", "META", "BRK-B", "UNH", "JNJ",
        "XOM", "JPM", "V", "PG", "MA", "HD", "CVX", "ABBV", "LLY", "MRK",
        "PEP", "KO", "BAC", "AVGO", "TMO", "COST", "CSCO", "MCD", "WMT", "CRM",
        "DIS", "PFE", "DHR", "NKE", "TXN", "TMUS", "ADBE", "WFC", "PM", "NFLX",
        "BTC-USD", "ETH-USD", "BNB-USD", "XRP-USD", "SOL-USD", "ADA-USD", "DOGE-USD", "TRX-USD", "DOT-USD", "MATIC-USD"
    ]
    
    # 1-minute intervals over the last 7 days
    data = yf.download(tickers, period="7d", interval="1m", group_by="ticker")
    
    records = []
    
    for ticker in tickers:
        if ticker in data:
            df = data[ticker].dropna()
            for index, row in df.iterrows():
                # Filter out crypto ticks with 0 volume to keep data clean
                if int(row["Volume"]) > 0:
                    records.append({
                        "tick_time": index,
                        "symbol": ticker,
                        "price": round(row["Close"], 2),
                        "volume": int(row["Volume"])
                    })
            
    final_df = pd.DataFrame(records)
    final_df = final_df.sort_values(by="tick_time")
    
    csv_filename = "massive_market_data.csv"
    final_df.to_csv(csv_filename, index=False, date_format='%Y-%m-%d %H:%M:%S%z')
    
    print(f"Success! Saved {len(final_df)} real market ticks to {csv_filename}")

if __name__ == "__main__":
    fetch_massive_market_data()
