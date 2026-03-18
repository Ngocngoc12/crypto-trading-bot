# technical_analysis.py
# Module: Technical Analysis for Crypto Bot (complete)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

class TechnicalAnalyzer:
    """Compute and visualize popular technical indicators for crypto trading."""

    def __init__(self, data: pd.DataFrame):
        """
        Initialize analyzer with price data.
        Accepts DataFrame with columns ['Date','Open','High','Low','Close'] or at least 'Close'.
        """
        df = data.copy()
        # normalize column names
        if 'close' in df.columns and 'Close' not in df.columns:
            df = df.rename(columns={'close': 'Close'})
        if 'timestamp' in df.columns and 'Date' not in df.columns:
            try:
                df['Date'] = pd.to_datetime(df['timestamp'], unit='ms')
            except:
                df['Date'] = df['timestamp']
        # if only Close provided, fabricate Open/High/Low for processing (small random spread)
        if 'Close' in df.columns and not {'Open', 'High', 'Low'}.issubset(df.columns):
            df['Open'] = df['Close'].shift(1).fillna(df['Close'])
            rng = np.random.default_rng(42)
            df['High'] = df['Close'] * (1 + rng.uniform(0.001, 0.01, size=len(df)))
            df['Low']  = df['Close'] * (1 - rng.uniform(0.001, 0.01, size=len(df)))
        # ensure index is Date when available
        if 'Date' in df.columns:
            df = df.set_index('Date')
        self.data = df

    # ===== RSI =====
    def compute_rsi(self, column='Close', window=14):
        delta = self.data[column].diff()
        gain = delta.clip(lower=0).rolling(window=window, min_periods=1).mean()
        loss = -delta.clip(upper=0).rolling(window=window, min_periods=1).mean()
        rs = gain / loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        self.data['RSI'] = rsi.ffill().fillna(50)
        return self.data['RSI']

    # ===== MACD =====
    def compute_macd(self, column='Close', short=12, long=26, signal=9):
        short_ema = self.data[column].ewm(span=short, adjust=False).mean()
        long_ema = self.data[column].ewm(span=long, adjust=False).mean()
        macd = short_ema - long_ema
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        self.data['MACD'] = macd
        self.data['Signal'] = signal_line
        self.data['MACD_HIST'] = self.data['MACD'] - self.data['Signal']
        return self.data[['MACD', 'Signal', 'MACD_HIST']]

    # ===== ADX =====
    def compute_adx(self, window=14):
        df = self.data
        high = df['High']
        low = df['Low']
        close = df['Close']
        prev_close = close.shift(1)
        tr = pd.concat([
            (high - low).abs(),
            (high - prev_close).abs(),
            (low - prev_close).abs()
        ], axis=1).max(axis=1)
        df['TR'] = tr
        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0.0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0.0)
        # smooth
        atr = df['TR'].rolling(window=window, min_periods=1).mean()
        plus_di = 100 * (plus_dm.rolling(window=window, min_periods=1).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=window, min_periods=1).mean() / atr)
        dx = (abs(plus_di - minus_di) / (plus_di + minus_di)).replace([np.inf, -np.inf], 0) * 100
        adx = dx.rolling(window=window, min_periods=1).mean()
        df['ADX'] = adx.fillna(0)
        return df['ADX']

    # ===== Bollinger Bands =====
    def compute_bollinger_bands(self, column='Close', window=20, num_std=2):
        ma = self.data[column].rolling(window=window, min_periods=1).mean()
        std = self.data[column].rolling(window=window, min_periods=1).std().fillna(0)
        self.data['BB_MA'] = ma
        self.data['BB_Upper'] = ma + num_std * std
        self.data['BB_Lower'] = ma - num_std * std
        return self.data[['BB_MA', 'BB_Upper', 'BB_Lower']]

    # ===== Fibonacci Retracement =====
    def compute_fibonacci_levels(self):
        high = self.data['High'].max()
        low = self.data['Low'].min()
        diff = high - low
        return {
            '0.0%': high,
            '23.6%': high - 0.236 * diff,
            '38.2%': high - 0.382 * diff,
            '50.0%': high - 0.5 * diff,
            '61.8%': high - 0.618 * diff,
            '100.0%': low
        }

    # ===== Run all indicators and return summary =====
    def analyze_all(self, df=None):
        """Compute indicators (if df provided, replace) and return summary dict."""
        if df is not None:
            self.__init__(df)  # reinitialize to normalize
        # compute
        self.compute_rsi()
        self.compute_macd()
        self.compute_adx()
        self.compute_bollinger_bands()
        # prepare summary
        summary = self.get_summary()
        # add bollinger and macd hist latest
        summary['bb_upper'] = float(self.data['BB_Upper'].iloc[-1])
        summary['bb_lower'] = float(self.data['BB_Lower'].iloc[-1])
        summary['macd_hist'] = float(self.data['MACD_HIST'].iloc[-1])
        # simple overall signal logic: RSI + MACD_hist + price vs BB
        close = float(self.data['Close'].iloc[-1])
        rsi = summary.get('rsi', 50)
        macd_hist = summary.get('macd_hist', 0)
        signal = 'NEUTRAL'
        if (rsi < 30 and macd_hist > 0) or (close < summary['bb_lower'] and macd_hist > 0):
            signal = 'BUY'
        elif (rsi > 70 and macd_hist < 0) or (close > summary['bb_upper'] and macd_hist < 0):
            signal = 'SELL'
        summary['overall_signal'] = signal
        return summary

    # ===== Summary =====
    def get_summary(self):
        summary = {}
        if 'RSI' in self.data.columns:
            summary['rsi'] = float(self.data['RSI'].iloc[-1])
        if 'MACD' in self.data.columns and 'Signal' in self.data.columns:
            summary['macd'] = float(self.data['MACD'].iloc[-1])
            summary['signal_line'] = float(self.data['Signal'].iloc[-1])
            summary['macd_hist'] = float(self.data['MACD_HIST'].iloc[-1])
        if 'ADX' in self.data.columns:
            summary['adx'] = float(self.data['ADX'].iloc[-1])
        return summary

    # ===== Plot chart =====
    def plot_chart(self, symbol="CRYPTO"):
        df = self.data.dropna()
        
        # Create figure with subplots: Price+BB, Volume, MACD, RSI
        fig, axes = plt.subplots(4, 1, figsize=(12, 12), 
                                gridspec_kw={'height_ratios': [3, 1, 1, 1]})
        fig.suptitle(f"{symbol} Technical Analysis", fontsize=14)

        # Price plot with Bollinger Bands
        axes[0].plot(df.index, df['Close'], label='Close', color='blue', linewidth=1)
        if 'BB_MA' in df.columns:
            axes[0].plot(df.index, df['BB_MA'], label='MA(20)', color='orange', linewidth=0.8)
            axes[0].fill_between(df.index, df['BB_Lower'], df['BB_Upper'], 
                               alpha=0.2, color='gray', label='BBands')
        
        # Add Fibonacci levels if available
        fib_levels = self.compute_fibonacci_levels()
        colors = ['red', 'orange', 'yellow', 'green', 'blue', 'purple']
        for (level, price), color in zip(fib_levels.items(), colors):
            axes[0].axhline(y=price, color=color, linestyle='--', alpha=0.3,
                          label=f'Fib {level}')
        
        axes[0].grid(True, alpha=0.3)
        axes[0].legend(loc='upper left')
        axes[0].set_ylabel('Price')

        # Volume plot
        if 'Volume' in df.columns:
            volume_colors = np.where(df['Close'] >= df['Open'], 'green', 'red')
            axes[1].bar(df.index, df['Volume'], color=volume_colors, alpha=0.5)
            axes[1].set_ylabel('Volume')
            # Add 20-day average volume
            vol_ma = df['Volume'].rolling(window=20).mean()
            axes[1].plot(df.index, vol_ma, color='blue', linewidth=1, label='Vol MA(20)')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)

        # MACD plot
        axes[2].plot(df.index, df['MACD'], label='MACD', color='blue', linewidth=1)
        axes[2].plot(df.index, df['Signal'], label='Signal', color='orange', linewidth=1)
        axes[2].bar(df.index, df['MACD_HIST'], color=np.where(df['MACD_HIST'] >= 0, 'green', 'red'),
                   alpha=0.5, label='Histogram')
        axes[2].axhline(0, color='black', linestyle='--', linewidth=0.6)
        axes[2].grid(True, alpha=0.3)
        axes[2].legend()
        axes[2].set_ylabel('MACD')

        # RSI plot
        axes[3].plot(df.index, df['RSI'], label='RSI', color='purple', linewidth=1)
        axes[3].axhline(70, color='red', linestyle='--', alpha=0.5)
        axes[3].axhline(30, color='green', linestyle='--', alpha=0.5)
        axes[3].fill_between(df.index, 70, 30, color='gray', alpha=0.1)
        axes[3].grid(True, alpha=0.3)
        axes[3].legend()
        axes[3].set_ylabel('RSI')
        axes[3].set_ylim(0, 100)

        plt.xlabel('Date')
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.show()
