"""
Risk Management Module
Money management, position sizing, stop loss, take profit
"""

import pandas as pd
import numpy as np
from typing import Dict

class RiskManager:
    """Advanced risk and money management"""
    
    def __init__(self, risk_per_trade: float = 0.02, max_portfolio_risk: float = 0.06):
        """
        Initialize risk manager
        
        Args:
            risk_per_trade: Maximum risk per trade (2% default)
            max_portfolio_risk: Maximum total portfolio risk (6% default)
        """
        self.risk_per_trade = risk_per_trade
        self.max_portfolio_risk = max_portfolio_risk
        self.total_capital = 10000  # Default starting capital
    
    def calculate_position_size(self, entry_price: float, stop_loss: float, 
                                account_balance: float) -> Dict:
        """
        Calculate optimal position size based on risk
        
        Args:
            entry_price: Entry price for the trade
            stop_loss: Stop loss price
            account_balance: Current account balance
        """
        # Calculate risk per share
        risk_per_unit = abs(entry_price - stop_loss)
        
        if risk_per_unit == 0:
            return {
                'position_size': 0,
                'risk_amount': 0,
                'error': 'Invalid stop loss'
            }
        
        # Maximum risk amount
        max_risk_amount = account_balance * self.risk_per_trade
        
        # Calculate position size
        position_size = max_risk_amount / risk_per_unit
        
        # Calculate position value
        position_value = position_size * entry_price
        
        # Limit position to account balance
        if position_value > account_balance:
            position_size = account_balance / entry_price
            actual_risk = (position_size * risk_per_unit) / account_balance
        else:
            actual_risk = self.risk_per_trade
        
        return {
            'position_size': position_size,
            'position_value': position_value,
            'risk_amount': max_risk_amount,
            'risk_percentage': actual_risk * 100,
            'risk_per_unit': risk_per_unit
        }
    
    def calculate_stop_loss(self, entry_price: float, direction: str, 
                           atr: float = None, method: str = 'percentage') -> Dict:
        """
        Calculate stop loss levels
        
        Args:
            entry_price: Entry price
            direction: 'long' or 'short'
            atr: Average True Range (optional)
            method: 'percentage', 'atr', 'support_resistance'
        """
        if method == 'percentage':
            stop_distance = entry_price * 0.02  # 2% stop loss
        elif method == 'atr' and atr:
            stop_distance = atr * 2  # 2x ATR
        else:
            stop_distance = entry_price * 0.03  # 3% default
        
        if direction.lower() == 'long':
            stop_loss = entry_price - stop_distance
        else:
            stop_loss = entry_price + stop_distance
        
        return {
            'stop_loss': stop_loss,
            'stop_distance': stop_distance,
            'stop_percentage': (stop_distance / entry_price) * 100
        }
    
    def calculate_take_profit(self, entry_price: float, stop_loss: float, 
                             direction: str, risk_reward: float = 2.0) -> Dict:
        """
        Calculate take profit levels
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            direction: 'long' or 'short'
            risk_reward: Risk/Reward ratio (default 2:1)
        """
        risk = abs(entry_price - stop_loss)
        reward = risk * risk_reward
        
        if direction.lower() == 'long':
            take_profit = entry_price + reward
        else:
            take_profit = entry_price - reward
        
        profit_percentage = (reward / entry_price) * 100
        
        return {
            'take_profit': take_profit,
            'reward_distance': reward,
            'profit_percentage': profit_percentage,
            'risk_reward_ratio': risk_reward
        }
    
    def assess_trade(self, technical_results: Dict, df: pd.DataFrame) -> Dict:
        """
        Comprehensive trade risk assessment
        
        Args:
            technical_results: Technical analysis results
            df: Market data DataFrame
        """
        current_price = df['close'].iloc[-1]
        atr = self._calculate_atr(df)
        volatility = self._calculate_volatility(df)
        
        # Determine trade direction
        signal = technical_results.get('overall_signal', 'NEUTRAL')
        
        if signal == 'BUY':
            direction = 'long'
        elif signal == 'SELL':
            direction = 'short'
        else:
            direction = 'neutral'
        
        # Calculate stop loss
        sl = self.calculate_stop_loss(current_price, direction, atr)
        
        # Calculate take profit
        tp = self.calculate_take_profit(current_price, sl['stop_loss'], direction)
        
        # Calculate position size
        pos_size = self.calculate_position_size(
            current_price, 
            sl['stop_loss'], 
            self.total_capital
        )
        
        # Risk assessment
        risk_level = self._assess_risk_level(volatility, technical_results)
        
        # Calculate Kelly Criterion
        kelly = self._kelly_criterion(technical_results)
        
        return {
            'risk_level': risk_level,
            'direction': direction,
            'entry_price': current_price,
            'stop_loss': sl['stop_loss'],
            'take_profit': tp['take_profit'],
            'position_size': pos_size['risk_percentage'],
            'risk_reward': tp['risk_reward_ratio'],
            'atr': atr,
            'volatility': volatility,
            'kelly_percentage': kelly,
            'recommended_action': self._recommend_action(signal, risk_level)
        }
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]
        
        return atr
    
    def _calculate_volatility(self, df: pd.DataFrame, period: int = 20) -> float:
        """Calculate price volatility"""
        returns = df['close'].pct_change()
        volatility = returns.rolling(period).std().iloc[-1] * np.sqrt(365)
        
        return volatility * 100  # Convert to percentage
    
    def _assess_risk_level(self, volatility: float, technical_results: Dict) -> str:
        """Assess overall risk level"""
        rsi = technical_results.get('rsi', 50)
        adx = technical_results.get('adx', 25)
        
        risk_score = 0
        
        # Volatility risk
        if volatility > 100:
            risk_score += 3
        elif volatility > 50:
            risk_score += 2
        else:
            risk_score += 1
        
        # RSI extreme levels
        if rsi > 80 or rsi < 20:
            risk_score += 2
        elif rsi > 70 or rsi < 30:
            risk_score += 1
        
        # Trend strength
        if adx < 20:
            risk_score += 2  # Weak trend = higher risk
        
        if risk_score >= 6:
            return "VERY HIGH"
        elif risk_score >= 4:
            return "HIGH"
        elif risk_score >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _kelly_criterion(self, technical_results: Dict) -> float:
        """
        Calculate Kelly Criterion for position sizing
        Simplified version assuming win rate and avg win/loss from signals
        """
        # Estimate win probability based on signal strength
        signal = technical_results.get('overall_signal', 'NEUTRAL')
        
        if signal == 'BUY':
            win_prob = 0.55  # 55% win rate assumption
        elif signal == 'SELL':
            win_prob = 0.55
        else:
            win_prob = 0.50
        
        avg_win = 2.0  # 2:1 reward/risk
        avg_loss = 1.0
        
        # Kelly formula: (Win% * AvgWin - Loss% * AvgLoss) / AvgWin
        kelly = (win_prob * avg_win - (1 - win_prob) * avg_loss) / avg_win
        
        # Use fractional Kelly (more conservative)
        fractional_kelly = kelly * 0.25  # 25% of Kelly
        
        return max(0, min(fractional_kelly * 100, 5))  # Cap at 5%
    
    def _recommend_action(self, signal: str, risk_level: str) -> str:
        """Recommend action based on signal and risk"""
        if risk_level in ["VERY HIGH", "HIGH"]:
            if signal in ["BUY", "SELL"]:
                return f"CAUTION: {signal} signal but HIGH RISK - Reduce position size"
            else:
                return "AVOID: High risk, no clear signal"
        elif signal == "BUY":
            return "LONG: Enter buy position with recommended size"
        elif signal == "SELL":
            return "SHORT: Enter sell position with recommended size"
        else:
            return "WAIT: No clear signal, stay in cash"
    
    def calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe Ratio"""
        excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
        
        if excess_returns.std() == 0:
            return 0
        
        sharpe = (excess_returns.mean() / excess_returns.std()) * np.sqrt(252)
        return sharpe
    
    def calculate_max_drawdown(self, equity_curve: pd.Series) -> Dict:
        """Calculate maximum drawdown"""
        cumulative = (1 + equity_curve).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        
        max_dd = drawdown.min()
        max_dd_duration = (drawdown == max_dd).idxmax()
        
        return {
            'max_drawdown': max_dd * 100,
            'max_drawdown_date': max_dd_duration,
            'current_drawdown': drawdown.iloc[-1] * 100
        }