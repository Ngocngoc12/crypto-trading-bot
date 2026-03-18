"""
Trading Engine Module
Handles market data fetching and trade execution simulation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from typing import Optional

class TradingEngine:
    """Main trading engine for market data and execution"""
    
    def __init__(self):
        self.base_url = "https://api.binance.com/api/v3"
        self.positions = []
        self.balance = 10000  # Starting balance in USDT
        
    def get_market_data(self, symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 500) -> Optional[pd.DataFrame]:
        """
        Fetch market data from Binance
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            interval: Timeframe (1m, 5m, 15m, 1h, 4h, 1d)
            limit: Number of candles to fetch
        """
        try:
            endpoint = f"{self.base_url}/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Create DataFrame
            df = pd.DataFrame(data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                'taker_buy_quote', 'ignore'
            ])
            
            # Convert types
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df['open'] = df['open'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            df['close'] = df['close'].astype(float)
            df['volume'] = df['volume'].astype(float)
            
            df.set_index('timestamp', inplace=True)
            
            return df[['open', 'high', 'low', 'close', 'volume']]
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching market data: {e}")
            # Return simulated data as fallback
            return self._generate_simulated_data(limit)
        except Exception as e:
            print(f"Unexpected error: {e}")
            return self._generate_simulated_data(limit)
    
    def _generate_simulated_data(self, periods: int = 500) -> pd.DataFrame:
        """Generate simulated market data for testing"""
        print("⚠️ Using simulated data (API unavailable)")
        
        dates = pd.date_range(end=datetime.now(), periods=periods, freq='1H')
        
        # Generate realistic price movement
        base_price = 50000
        returns = np.random.normal(0.0001, 0.02, periods)
        prices = base_price * np.exp(np.cumsum(returns))
        
        df = pd.DataFrame({
            'open': prices * (1 + np.random.uniform(-0.01, 0.01, periods)),
            'high': prices * (1 + np.random.uniform(0, 0.02, periods)),
            'low': prices * (1 + np.random.uniform(-0.02, 0, periods)),
            'close': prices,
            'volume': np.random.uniform(100, 10000, periods)
        }, index=dates)
        
        return df
    
    def get_current_price(self, symbol: str = "BTCUSDT") -> float:
        """Get current price for a symbol"""
        try:
            endpoint = f"{self.base_url}/ticker/price"
            params = {'symbol': symbol}
            
            response = requests.get(endpoint, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            return float(data['price'])
            
        except:
            # Fallback to simulated price
            df = self.get_market_data(symbol, limit=1)
            return float(df['close'].iloc[-1]) if df is not None else 50000.0
    
    def execute_trade(self, symbol: str, side: str, quantity: float, price: float) -> dict:
        """
        Simulate trade execution
        
        Args:
            symbol: Trading pair
            side: 'buy' or 'sell'
            quantity: Amount to trade
            price: Entry price
        """
        trade = {
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'timestamp': datetime.now(),
            'status': 'filled'
        }
        
        if side.lower() == 'buy':
            cost = quantity * price
            if cost <= self.balance:
                self.balance -= cost
                self.positions.append(trade)
                print(f"✅ Buy executed: {quantity} {symbol} @ {price}")
            else:
                trade['status'] = 'rejected'
                print(f"❌ Insufficient balance")
        
        elif side.lower() == 'sell':
            # Check if we have position to sell
            for pos in self.positions:
                if pos['symbol'] == symbol and pos['side'] == 'buy':
                    self.balance += quantity * price
                    self.positions.remove(pos)
                    print(f"✅ Sell executed: {quantity} {symbol} @ {price}")
                    break
        
        return trade
    
    def get_portfolio_value(self) -> dict:
        """Calculate current portfolio value"""
        total_value = self.balance
        
        for pos in self.positions:
            current_price = self.get_current_price(pos['symbol'])
            position_value = pos['quantity'] * current_price
            total_value += position_value
        
        return {
            'balance': self.balance,
            'positions_value': total_value - self.balance,
            'total_value': total_value,
            'positions_count': len(self.positions)
        }
    
    def get_order_book(self, symbol: str = "BTCUSDT", limit: int = 20) -> dict:
        """Get current order book"""
        try:
            endpoint = f"{self.base_url}/depth"
            params = {'symbol': symbol, 'limit': limit}
            
            response = requests.get(endpoint, params=params, timeout=5)
            response.raise_for_status()
            
            return response.json()
            
        except:
            return {'bids': [], 'asks': []}
    
    def get_24h_stats(self, symbol: str = "BTCUSDT") -> dict:
        """Get 24 hour statistics"""
        try:
            endpoint = f"{self.base_url}/ticker/24hr"
            params = {'symbol': symbol}
            
            response = requests.get(endpoint, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'price_change': float(data['priceChange']),
                'price_change_percent': float(data['priceChangePercent']),
                'high': float(data['highPrice']),
                'low': float(data['lowPrice']),
                'volume': float(data['volume']),
                'quote_volume': float(data['quoteVolume'])
            }
            
        except:
            return {
                'price_change': 0,
                'price_change_percent': 0,
                'high': 0,
                'low': 0,
                'volume': 0,
                'quote_volume': 0
            }