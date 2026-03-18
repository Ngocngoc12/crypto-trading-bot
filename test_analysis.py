# test_analysis.py
# Test Script for Technical Analyzer with Real Crypto Data

import pandas as pd
import requests
from technical_analysis import TechnicalAnalyzer

def get_available_coins():
    """Get list of available coins from CoinGecko"""
    try:
        url = "https://api.coingecko.com/api/v3/coins/list"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        coins = r.json()
        # Tạo dictionary với nhiều key khác nhau cho mỗi coin để dễ tìm kiếm hơn
        coin_dict = {}
        for coin in coins:
            # Thêm tên đầy đủ
            coin_dict[coin['name'].lower()] = coin['id']
            # Thêm symbol
            coin_dict[coin['symbol'].lower()] = coin['id']
            # Thêm id
            coin_dict[coin['id'].lower()] = coin['id']
        # Thêm một số biến thể phổ biến
        common_variants = {
            'avax': 'avalanche-2',
            'bnb': 'binancecoin',
            'sol': 'solana',
            'ada': 'cardano',
            'xrp': 'ripple'
        }
        coin_dict.update(common_variants)
        return coin_dict
    except Exception as e:
        print(f"⚠️ Failed to fetch coin list: {e}")
        return {
            "bitcoin": "bitcoin",
            "ethereum": "ethereum",
            "avax": "avalanche-2",
            "avalanche": "avalanche-2"
        }

def fetch_crypto_data(coin_id="bitcoin", vs_currency="usd", days=90, interval="daily"):
    """Fetch crypto data including price and volume from CoinGecko

    interval: 'daily' or 'hourly' (CoinGecko supports hourly for shorter day ranges)
    """
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": vs_currency, "days": days, "interval": interval}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    
    # Get prices and volumes
    prices = data.get("prices", [])
    volumes = data.get("total_volumes", [])
    
    # Create main dataframe with prices
    df = pd.DataFrame(prices, columns=["timestamp", "Close"])
    df["Date"] = pd.to_datetime(df["timestamp"], unit="ms")
    
    # Add volume data
    volume_df = pd.DataFrame(volumes, columns=["timestamp", "Volume"])
    df["Volume"] = volume_df["Volume"]
    
    # Generate OHLC data
    df["Open"] = df["Close"].shift(1)
    df["High"] = df["Close"] * 1.02
    df["Low"] = df["Close"] * 0.98
    
    # Clean up and reorder columns
    df = df.dropna().reset_index(drop=True)
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
    return df

if __name__ == "__main__":
    # Get list of available coins
    available_coins = get_available_coins()
    
    # Ask user for coin selection
    print("\n📈 Available coins:")
    print("1. Bitcoin (BTC)")
    print("2. Ethereum (ETH)")
    print("3. Avalanche (AVAX)")
    print("4. Enter custom coin name/symbol")
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == "1":
        coin_id = "bitcoin"
        symbol = "BTC/USDT"
    elif choice == "2":
        coin_id = "ethereum"
        symbol = "ETH/USDT"
    elif choice == "3":
        coin_id = "avalanche-2"
        symbol = "AVAX/USDT"
    else:
        coin_name = input("Enter coin name or symbol (e.g., 'avax', 'sol', 'ada'): ").lower()
        coin_id = available_coins.get(coin_name)
        if not coin_id:
            print(f"⚠️ Coin '{coin_name}' not found. Using Bitcoin as default.")
            coin_id = "bitcoin"
            symbol = "BTC/USDT"
        else:
            # Lấy symbol dựa trên tên coin đã nhập
            if coin_name in ['avax', 'avalanche', 'avalanche-2']:
                symbol = "AVAX/USDT"
            elif coin_name in ['sol', 'solana']:
                symbol = "SOL/USDT"
            elif coin_name in ['ada', 'cardano']:
                symbol = "ADA/USDT"
            else:
                symbol = f"{coin_name.upper()}/USDT"

    # Fetch data
    print(f"\n🔄 Fetching {symbol} data (CoinGecko)...")
    try:
        df = fetch_crypto_data(coin_id, "usd", 90)
        print(f"✅ Got {len(df)} rows of price and volume data")
    except Exception as e:
        print("⚠️ Failed to fetch real data, generating demo data:", e)
        import numpy as np
        dates = pd.date_range(end=pd.Timestamp.today(), periods=90)
        prices = np.linspace(100, 150, 90) + np.random.normal(0, 2, 90)
        volumes = np.random.uniform(1000000, 5000000, 90)
        df = pd.DataFrame({
            "Date": dates,
            "Open": prices,
            "High": prices*1.01,
            "Low": prices*0.99,
            "Close": prices,
            "Volume": volumes
        })

    # If AVAX, fetch most recent 7 days and merge into the main dataframe BEFORE analysis
    recent_df = None
    if coin_id == "avalanche-2":
        try:
            # Fetch recent 7 days at hourly resolution to capture intraday lows
            recent_df = fetch_crypto_data(coin_id, "usd", 7, interval="hourly")
            # Merge: prefer recent_df values for overlapping dates (keep last)
            combined = pd.concat([df, recent_df], ignore_index=True)
            combined = combined.drop_duplicates(subset=["Date"], keep="last")
            combined = combined.sort_values("Date").reset_index(drop=True)
            df = combined
            print(f"🔁 Merged recent AVAX data — dataset now has {len(df)} rows (includes last 7 days)")
        except Exception as e:
            print("⚠️ Failed to fetch/merge recent AVAX data (continuing with main dataset):", e)

    # Initialize analyzer with the (possibly) updated dataframe
    ta = TechnicalAnalyzer(df)
    
    # Compute all indicators
    summary = ta.analyze_all()
    
    # Display summary
    print("\n📊 Technical Analysis Summary:")
    print("-" * 40)
    for k, v in summary.items():
        if isinstance(v, float):
            print(f"  {k.upper():15s}: {v:,.2f}")
        else:
            print(f"  {k.upper():15s}: {v}")
            
    # Display Fibonacci levels
    print("\n🎯 Fibonacci Retracement Levels:")
    print("-" * 40)
    fib_levels = ta.compute_fibonacci_levels()
    for level, price in fib_levels.items():
        print(f"  {level:8s}: {price:,.2f}")
        
    # If the selected coin is AVAX, also fetch the most recent 7 days and show specific recent stats
    if coin_id == "avalanche-2":
        try:
            recent_df = fetch_crypto_data(coin_id, "usd", 7)
            # Use Close values for quick recent stats (CoinGecko prices are per-timestamp)
            latest_row = recent_df.iloc[-1]
            latest_close = latest_row["Close"]
            latest_date = latest_row["Date"]
            min_idx = recent_df["Close"].idxmin()
            min_close = recent_df.loc[min_idx, "Close"]
            min_date = recent_df.loc[min_idx, "Date"]
            prev_close = recent_df.iloc[-2]["Close"] if len(recent_df) >= 2 else None

            print("\n🔎 AVAX recent stats (last 7 days):")
            print("-" * 40)
            print(f"  Latest close        : {latest_close:,.4f} USD on {latest_date}")
            if prev_close is not None:
                print(f"  Previous close      : {prev_close:,.4f} USD")
            print(f"  Min close (7 days) : {min_close:,.4f} USD on {min_date}")

            # Quick check against user-reported low (14.98)
            try:
                reported_low = 14.98
                if abs(min_close - reported_low) < 0.01:
                    print("  ✅ The reported low of 14.98 matches the recent min close.")
                else:
                    print(f"  Note: reported low 14.98 vs min_close {min_close:,.2f}")
            except Exception:
                pass
        except Exception as e:
            print("⚠️ Failed to fetch recent AVAX data:", e)

    # Plot complete analysis
    ta.plot_chart(symbol)
