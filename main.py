#!/usr/bin/env python3
"""
Crypto Trading System - Multi-Coin Analyzer + Visualization (Stable Full Version)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from colorama import Fore, Style, init
init(autoreset=True)
import math
import requests

# ======================================================
# ===============  DATA FETCHING  ======================
# ======================================================
def get_crypto_data(coin="bitcoin", days=30):
    import yfinance as yf
    mapping = {
        'bitcoin': 'BTC-USD', 'btc': 'BTC-USD',
        'ethereum': 'ETH-USD', 'eth': 'ETH-USD',
        'avalanche-2': 'AVAX-USD', 'avalanche': 'AVAX-USD', 'avax': 'AVAX-USD',
        'binancecoin': 'BNB-USD', 'bnb': 'BNB-USD',
        'solana': 'SOL-USD', 'sol': 'SOL-USD',
        'cardano': 'ADA-USD', 'ada': 'ADA-USD',
        'ripple': 'XRP-USD', 'xrp': 'XRP-USD'
    }
    symbol = mapping.get(coin.lower(), f"{coin.upper()}-USD")
    try:
        df = yf.download(symbol, period=f"{days}d", interval="1h", progress=False)
        df.reset_index(inplace=True)
        if df.empty:
            raise ValueError("Empty DataFrame from yfinance.")
        first_col = df.columns[0]
        df.rename(columns={first_col: "datetime"}, inplace=True)
    except Exception as e:
        print(f"{Fore.RED}⚠️ Lỗi khi tải dữ liệu từ API ({e}), dùng dữ liệu mẫu thay thế.")
        # generate demo data
        dates = pd.date_range(end=pd.Timestamp.today(), periods=240, freq="H")
        prices = np.linspace(100, 150, len(dates)) + np.random.normal(0, 2, len(dates))
        volumes = np.random.uniform(100000, 500000, len(dates))
        df = pd.DataFrame({
            "datetime": dates,
            "Open": prices,
            "High": prices * 1.01,
            "Low": prices * 0.99,
            "Close": prices,
            "Volume": volumes
        })
    return df


# ------------------------- Helper: ATR & trade suggestion -----------------
def compute_atr(df, period=14):
    """Compute Average True Range (ATR) over given period."""
    high = df["High"]
    low = df["Low"]
    close = df["Close"]
    tr1 = high - low
    tr2 = (high - close.shift()).abs()
    tr3 = (low - close.shift()).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    return atr.bfill()


def suggest_trade(df, coin, risk_percent=1.0):
    """Return a dict with suggested entry(s), stop loss, take profit, leverage suggestion and allocation percent.

    risk_percent: percent of capital the trader is willing to risk (e.g., 1.0 = 1%)
    """
    out = {}
    if df is None or df.empty:
        out["error"] = "No data"
        return out

    # Work on recent window
    recent = df.tail(14).reset_index(drop=True)
    last = recent.iloc[-1]
    close = last["Close"]

    # Support & resistance (simple recent low/high)
    support = recent["Low"].min()
    resistance = recent["High"].max()

    # ATR-based volatility
    atr_series = compute_atr(df)
    atr = float(atr_series.iloc[-1])
    atr_pct = (atr / close) * 100 if close > 0 else 0.0

    # Entry suggestions
    entry_on_pullback = support
    entry_on_breakout = resistance * 1.002  # small breakout buffer

    # Stop loss: below support by ATR multiplier
    sl_pullback = max(support - atr * 1.5, support * 0.98)
    sl_breakout = max(resistance - atr * 1.0, resistance * 0.995)

    # Take profit: use 2:1 and 3:1 RR from stop distance
    stop_dist_pull = abs(entry_on_pullback - sl_pullback)
    tp_pull_2x = entry_on_pullback + stop_dist_pull * 2
    tp_pull_3x = entry_on_pullback + stop_dist_pull * 3

    stop_dist_break = abs(entry_on_breakout - sl_breakout)
    tp_break_2x = entry_on_breakout + stop_dist_break * 2

    # Allocation percent of capital given risk_percent and stop distance
    def allocation_pct(entry, sl):
        if entry <= 0:
            return 0.0
        risk_dist_pct = abs(entry - sl) / entry * 100.0
        if risk_dist_pct <= 0:
            return 0.0
        alloc = (risk_percent / risk_dist_pct) * 100.0
        return min(max(alloc, 0.0), 100.0)

    alloc_pull = allocation_pct(entry_on_pullback, sl_pullback)
    alloc_break = allocation_pct(entry_on_breakout, sl_breakout)

    # Leverage suggestion based on ATR percent (conservative mapping)
    if atr_pct > 8:
        leverage_suggest = 1
    elif atr_pct > 4:
        leverage_suggest = 2
    elif atr_pct > 2:
        leverage_suggest = 3
    elif atr_pct > 1:
        leverage_suggest = 5
    else:
        leverage_suggest = 10

    out.update({
        "coin": coin,
        "last_close": close,
        "support": support,
        "resistance": resistance,
        "atr": atr,
        "atr_pct": atr_pct,
        "entry_on_pullback": entry_on_pullback,
        "sl_pullback": sl_pullback,
        "tp_pull_2x": tp_pull_2x,
        "tp_pull_3x": tp_pull_3x,
        "alloc_pull_pct": round(alloc_pull, 2),
        "entry_on_breakout": entry_on_breakout,
        "sl_breakout": sl_breakout,
        "tp_break_2x": tp_break_2x,
        "alloc_break_pct": round(alloc_break, 2),
        "leverage_suggest": leverage_suggest
    })

    return out


# ------------------------- Fear & Greed and Macro Events -----------------
def fetch_fear_and_greed():
    """Fetch crypto Fear & Greed index from alternative.me (public API)."""
    url = "https://api.alternative.me/fng/"
    try:
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        j = r.json()
        data = j.get("data", [])
        if data:
            latest = data[0]
            value = latest.get("value")
            value_classification = latest.get("value_classification")
            timestamp = latest.get("timestamp")
            return {"value": int(value), "classification": value_classification, "timestamp": timestamp}
    except Exception:
        return None


def fetch_macro_events(keywords=None):
    """Fetch recent global events from CoinGecko and filter by keywords (e.g., Fed, China, Trump).

    This is a lightweight macro-events source; if internet calls fail, returns empty list.
    """
    if keywords is None:
        keywords = ["fed", "trump", "china", "interest rate", "regulation"]
    try:
        url = "https://api.coingecko.com/api/v3/events"
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        j = r.json()
        events = j.get("data", [])
        matches = []
        for ev in events:
            title = (ev.get("title") or "").lower()
            description = (ev.get("description") or "").lower()
            for kw in keywords:
                if kw.lower() in title or kw.lower() in description:
                    matches.append({"title": ev.get("title"), "description": ev.get("description"), "date": ev.get("start_date")})
                    break
        return matches
    except Exception:
        return []
# ======================================================
# ===============  TECHNICAL ANALYSIS  =================
# ======================================================
class TechnicalAnalyzer:
    def __init__(self, df):
        self.df = df

    def RSI(self, period=14):
        delta = self.df["Close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        RS = gain / loss
        rsi = 100 - (100 / (1 + RS))
        return rsi.fillna(50)

    def MACD(self):
        shortEMA = self.df["Close"].ewm(span=12, adjust=False).mean()
        longEMA = self.df["Close"].ewm(span=26, adjust=False).mean()
        macd = shortEMA - longEMA
        signal = macd.ewm(span=9, adjust=False).mean()
        return macd.fillna(0), signal.fillna(0)

    def Bollinger_Bands(self):
        sma = self.df["Close"].rolling(window=20).mean()
        std = self.df["Close"].rolling(window=20).std()
        upper = sma + (std * 2)
        lower = sma - (std * 2)
        return upper.bfill(), lower.bfill()

    def ADX(self, period=14):
        df = self.df.copy()
        df['TR'] = np.maximum(df['High'] - df['Low'], np.maximum(abs(df['High'] - df['Close'].shift()), abs(df['Low'] - df['Close'].shift())))
        df['+DM'] = np.where((df['High'] - df['High'].shift()) > (df['Low'].shift() - df['Low']), df['High'] - df['High'].shift(), 0)
        df['-DM'] = np.where((df['Low'].shift() - df['Low']) > (df['High'] - df['High'].shift()), df['Low'].shift() - df['Low'], 0)
        TRn = df['TR'].rolling(window=period).mean()
        plusDI = 100 * (df['+DM'].rolling(window=period).mean() / TRn)
        minusDI = 100 * (df['-DM'].rolling(window=period).mean() / TRn)
        DX = (abs(plusDI - minusDI) / abs(plusDI + minusDI)) * 100
        ADX = DX.rolling(window=period).mean()
        return ADX.fillna(0)

    def analyze_all(self):
        if self.df is None or self.df.empty:
            return {"rsi": 50, "macd": 0, "adx": 0, "bb_upper": 0, "bb_lower": 0, "overall_signal": "NO_DATA"}
        try:
            rsi_series = self.RSI()
            macd, signal = self.MACD()
            upper, lower = self.Bollinger_Bands()
            adx = self.ADX()
            latest = self.df.iloc[-1]
            # Convert Series to scalar values for comparison
            latest_rsi = rsi_series.iloc[-1].item()
            latest_macd = macd.iloc[-1].item()
            latest_adx = adx.iloc[-1].item()
            latest_bb_upper = upper.iloc[-1].item()
            latest_bb_lower = lower.iloc[-1].item()

            results = {
                "rsi_series": rsi_series,
                "macd_series": macd,
                "signal_series": signal,
                "bb_upper_series": upper,
                "bb_lower_series": lower,
                "adx_series": adx,
                "rsi": latest_rsi,
                "macd": latest_macd,
                "adx": latest_adx,
                "bb_upper": latest_bb_upper,
                "bb_lower": latest_bb_lower
            }
        except Exception:
            return {"rsi": 50, "macd": 0, "adx": 0, "bb_upper": 0, "bb_lower": 0, "overall_signal": "NO_DATA"}

        if latest_rsi < 30:
            results["overall_signal"] = "BUY"
        elif latest_rsi > 70:
            results["overall_signal"] = "SELL"
        else:
            results["overall_signal"] = "HOLD"
        return results


# ======================================================
# ===============  VISUALIZATION  ======================
# ======================================================
def plot_chart(df, coin_name="bitcoin"):
    plt.figure(figsize=(12,6))
    if "datetime" in df.columns:
        x = df["datetime"]
    else:
        x = df.index
    plt.plot(x, df["Close"], label="Price", linewidth=1.5)
    if "Bollinger_Upper" in df.columns:
        plt.plot(x, df["Bollinger_Upper"], "--", alpha=0.6, label="Bollinger Upper")
        plt.plot(x, df["Bollinger_Lower"], "--", alpha=0.6, label="Bollinger Lower")
    plt.title(f"{coin_name.upper()} - Price Chart with Bollinger Bands")
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


# ======================================================
# ===============  MAIN SYSTEM  ========================
# ======================================================
class CryptoTradingSystem:
    def __init__(self):
        self.last_df = None
        self.last_coin = None

    def safe_assign(self, series, df_len, default_val=0):
        if isinstance(series, (list, pd.Series)) and len(series) == df_len:
            return series
        return [default_val] * df_len

    def run_full_analysis(self):
        coin = input("Nhập tên coin (vd: bitcoin, ethereum): ").strip().lower()
        df = get_crypto_data(coin)
        if df.empty:
            print(f"{Fore.RED}⚠️ Không có dữ liệu hợp lệ cho {coin}")
            return
        ta = TechnicalAnalyzer(df)
        results = ta.analyze_all()
        df["RSI"] = self.safe_assign(results.get("rsi_series"), len(df), results.get("rsi", 50))
        df["MACD"] = self.safe_assign(results.get("macd_series"), len(df), results.get("macd", 0))
        df["Bollinger_Upper"] = self.safe_assign(results.get("bb_upper_series"), len(df), results.get("bb_upper", 0))
        df["Bollinger_Lower"] = self.safe_assign(results.get("bb_lower_series"), len(df), results.get("bb_lower", 0))

        print(f"\n{Fore.CYAN}📈 Kết quả phân tích cho {coin.upper()}:")
        print(f"{Fore.YELLOW}RSI: {results['rsi']:.2f} | MACD: {results['macd']:.4f} | ADX: {results['adx']:.2f}")
        print(f"{Fore.GREEN}Tín hiệu tổng hợp: {results['overall_signal']}")

        # Detailed trade suggestions (entry, SL, TP, leverage, allocation)
        try:
            detail = suggest_trade(df, coin, risk_percent=1.0)
            if 'error' not in detail:
                last_close = detail['last_close']
                def pct_change(new_price):
                    return ((new_price / last_close) - 1) * 100

                print(f"\n{Fore.MAGENTA}🔍 Đề xuất giao dịch chi tiết:")
                print(f"  - Giá hiện tại      : {last_close:.4f} USD")
                print(f"  - Hỗ trợ (pullback) : {detail['support']:.4f} USD ({pct_change(detail['support']):.2f}%)")
                print(f"  - Kháng cự (break)  : {detail['resistance']:.4f} USD ({pct_change(detail['resistance']):.2f}%)")
                print(f"  - ATR               : {detail['atr']:.4f} ({detail['atr_pct']:.2f}%)")
                
                print(f"\n  Option A - Mua pullback:")
                print(f"    Entry: {detail['entry_on_pullback']:.4f} USD ({pct_change(detail['entry_on_pullback']):.2f}%)")
                print(f"    SL   : {detail['sl_pullback']:.4f} USD ({pct_change(detail['sl_pullback']):.2f}%)")
                print(f"    TP1  : {detail['tp_pull_2x']:.4f} USD ({pct_change(detail['tp_pull_2x']):.2f}%) [2:1]")
                print(f"    TP2  : {detail['tp_pull_3x']:.4f} USD ({pct_change(detail['tp_pull_3x']):.2f}%) [3:1]")
                print(f"    Allocation: {detail['alloc_pull_pct']:.2f}% of capital")
                
                print(f"\n  Option B - Mua breakout:")
                print(f"    Entry: {detail['entry_on_breakout']:.4f} USD ({pct_change(detail['entry_on_breakout']):.2f}%)")
                print(f"    SL   : {detail['sl_breakout']:.4f} USD ({pct_change(detail['sl_breakout']):.2f}%)")
                print(f"    TP   : {detail['tp_break_2x']:.4f} USD ({pct_change(detail['tp_break_2x']):.2f}%) [2:1]")
                print(f"    Allocation: {detail['alloc_break_pct']:.2f}% of capital")
                print(f"\n  Suggested leverage (conservative): {detail['leverage_suggest']}x")
            else:
                print(f"{Fore.YELLOW}⚠️ Không thể tạo đề xuất giao dịch: {detail.get('error')}")
        except Exception as e:
            print(f"{Fore.RED}⚠️ Lỗi khi tính đề xuất giao dịch: {e}")

        # Fetch Fear & Greed index
        try:
            fng = fetch_fear_and_greed()
            if fng:
                print(f"\n{Fore.CYAN}📎 Fear & Greed Index: {fng['value']} ({fng['classification']})")
        except Exception:
            pass

        # Fetch macro events related to Fed/Trump/China
        try:
            events = fetch_macro_events()
            if events:
                print(f"\n{Fore.CYAN}🌐 Macro events that may affect markets:")
                for ev in events[:5]:
                    title = ev.get('title') or ''
                    date = ev.get('date') or ''
                    print(f"  - {date}: {title}")
        except Exception:
            pass

        self.last_df = df
        self.last_coin = coin
        plot_chart(df, coin)

    def run_multi_coin_analysis(self):
        coins = ["bitcoin", "ethereum", "binancecoin", "solana", "avalanche-2"]
        print(f"\n{Fore.CYAN}🔎 MULTI-COIN TECHNICAL ANALYSIS")
        summary_table = {}
        for c in coins:
            df = get_crypto_data(c)
            ta = TechnicalAnalyzer(df)
            res = ta.analyze_all()
            summary_table[c] = {
                "RSI": round(res.get("rsi", 0), 2),
                "MACD": round(res.get("macd", 0), 4),
                "ADX": round(res.get("adx", 0), 2),
                "Signal": res.get("overall_signal", "NEUTRAL")
            }
        print(f"\n{Fore.GREEN}📊 BẢNG TỔNG HỢP:\n")
        print(pd.DataFrame(summary_table).T)

    def run_chatbot(self):
        print(f"\n{Fore.MAGENTA}🤖 Chào mừng đến với Crypto Trading System")
        while True:
            print(f"\n{Fore.CYAN}Chọn chế độ:")
            print("1️⃣  Phân tích 1 đồng coin")
            print("2️⃣  Phân tích nhiều coin cùng lúc")
            print("3️⃣  Xem lại biểu đồ gần nhất")
            print("0️⃣  Thoát")
            choice = input("👉 Nhập lựa chọn: ").strip()
            if choice == "1":
                self.run_full_analysis()
            elif choice == "2":
                self.run_multi_coin_analysis()
            elif choice == "3":
                if self.last_df is not None:
                    plot_chart(self.last_df, self.last_coin)
                else:
                    print(f"{Fore.RED}❌ Chưa có biểu đồ nào trước đó.")
            elif choice == "0":
                print("Tạm biệt 👋")
                break
            else:
                print("Lựa chọn không hợp lệ.")


# ======================================================
# ===============  MAIN ENTRY  =========================
# ======================================================
if __name__ == "__main__":
    system = CryptoTradingSystem()
    system.run_chatbot()
