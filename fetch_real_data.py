import yfinance as yf
import pandas as pd

def fetch_market_data():
    print("Fetching real historical market data...")
    
    # Pulling data for top tech stocks
    tickers = ["AAPL", "MSFT", "NVDA", "TSLA"]
    
    # 1-minute intervals over the last 7 days
    data = yf.download(tickers, period="7d", interval="1m", group_by="ticker")
    
    records = []
    
    for ticker in tickers:
        # Drop any missing rows
        df = data[ticker].dropna()
        for index, row in df.iterrows():
            records.append({
                "tick_time": index,
                "symbol": ticker,
                "price": round(row["Close"], 2),
                "volume": int(row["Volume"])
            })
            
    # Convert to a clean DataFrame
    final_df = pd.DataFrame(records)
    
    # Sort chronologically so our C-simulator streams it in real-time order later
    final_df = final_df.sort_values(by="tick_time")
    
    # Save to CSV in a format PostgreSQL expects
    csv_filename = "real_market_data.csv"
    final_df.to_csv(csv_filename, index=False, date_format='%Y-%m-%d %H:%M:%S%z')
    
    print(f"Success! Saved {len(final_df)} real market ticks to {csv_filename}")

if __name__ == "__main__":
    fetch_market_data()
