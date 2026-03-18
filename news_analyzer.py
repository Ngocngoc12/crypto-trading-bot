"""
News and Sentiment Analysis Module
Analyzes market news, FED decisions, US-China relations
"""

from datetime import datetime
from typing import Dict, List
import random

class NewsAnalyzer:
    """Analyze news and market sentiment"""
    
    def __init__(self):
        self.sentiment_keywords = {
            'bullish': ['rally', 'surge', 'bullish', 'breakthrough', 'adoption', 'positive', 'gain', 'up', 'rise'],
            'bearish': ['crash', 'drop', 'bearish', 'regulation', 'ban', 'negative', 'loss', 'down', 'fall'],
            'neutral': ['stable', 'unchanged', 'flat', 'consolidate']
        }
        
        self.economic_calendar = self._create_economic_calendar()
    
    def _create_economic_calendar(self) -> List[Dict]:
        """Create sample economic calendar"""
        return [
            {
                'date': 'Dec 18, 2024',
                'event': 'FED Interest Rate Decision',
                'impact': 'HIGH',
                'expected': '5.25%-5.50%',
                'description': 'Federal Reserve announces interest rate policy'
            },
            {
                'date': 'Dec 13, 2024',
                'event': 'US CPI (Inflation Data)',
                'impact': 'HIGH',
                'expected': '3.1% YoY',
                'description': 'Consumer Price Index - Key inflation indicator'
            },
            {
                'date': 'Dec 8, 2024',
                'event': 'US Non-Farm Payrolls',
                'impact': 'HIGH',
                'expected': '200K',
                'description': 'Employment data from US Labor Department'
            },
            {
                'date': 'Dec 1, 2024',
                'event': 'China PMI Data',
                'impact': 'MEDIUM',
                'expected': '50.0',
                'description': 'Manufacturing activity in China'
            }
        ]
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment from news text"""
        text_lower = text.lower()
        
        bullish_count = sum(1 for word in self.sentiment_keywords['bullish'] if word in text_lower)
        bearish_count = sum(1 for word in self.sentiment_keywords['bearish'] if word in text_lower)
        neutral_count = sum(1 for word in self.sentiment_keywords['neutral'] if word in text_lower)
        
        total = bullish_count + bearish_count + neutral_count
        
        if total == 0:
            return {
                'sentiment': 'NEUTRAL',
                'score': 0,
                'confidence': 0
            }
        
        if bullish_count > bearish_count:
            sentiment = 'BULLISH'
            score = (bullish_count - bearish_count) / total
        elif bearish_count > bullish_count:
            sentiment = 'BEARISH'
            score = -(bearish_count - bullish_count) / total
        else:
            sentiment = 'NEUTRAL'
            score = 0
        
        confidence = total / (len(text_lower.split()) / 10)
        
        return {
            'sentiment': sentiment,
            'score': round(score, 2),
            'confidence': min(round(confidence, 2), 1.0),
            'bullish_keywords': bullish_count,
            'bearish_keywords': bearish_count
        }
    
    def get_fed_impact_analysis(self) -> Dict:
        """Analyze FED policy impact on crypto"""
        return {
            'current_rate': '5.25%-5.50%',
            'rate_trend': 'Stable/Potential Decrease',
            'crypto_impact': {
                'rate_hike': {
                    'impact': 'NEGATIVE',
                    'reason': 'Higher rates make USD more attractive, reducing crypto appeal',
                    'expected_move': 'Price tends to drop 5-15% initially'
                },
                'rate_cut': {
                    'impact': 'POSITIVE',
                    'reason': 'Lower rates make riskier assets like crypto more attractive',
                    'expected_move': 'Price tends to rally 10-25%'
                },
                'no_change': {
                    'impact': 'NEUTRAL',
                    'reason': 'Markets already priced in, minimal immediate impact',
                    'expected_move': 'Volatility usually decreases'
                }
            },
            'current_outlook': 'FED signaling potential rate cuts in 2024 - BULLISH for crypto',
            'key_levels': {
                'inflation_target': '2.0%',
                'current_inflation': '3.1%',
                'unemployment_target': '4.0%'
            }
        }
    
    def get_china_market_analysis(self) -> Dict:
        """Analyze China's impact on crypto market"""
        return {
            'regulation_status': 'Strict ban on crypto trading and mining',
            'economic_health': {
                'gdp_growth': '5.2% (Target)',
                'pmi': 'Contracting (below 50)',
                'property_sector': 'Crisis - Major impact on wealth'
            },
            'crypto_impact': {
                'direct': 'Negative - Mining ban reduced network hashrate',
                'indirect': 'Market uncertainty affects global risk appetite',
                'long_term': 'Potential policy shift if economic pressure increases'
            },
            'us_china_relations': {
                'status': 'Tensions remain high',
                'trade_impact': 'Tariffs and restrictions affect global economy',
                'crypto_effect': 'Uncertainty drives both safe-haven and risk-off moves'
            },
            'key_catalysts': [
                'Potential stimulus measures',
                'Property sector bailout',
                'Tech sector regulations',
                'PBOC monetary policy'
            ]
        }
    
    def get_market_fear_greed_index(self) -> Dict:
        """Simulate Fear & Greed Index"""
        # In real implementation, this would fetch from actual API
        index_value = random.randint(20, 80)
        
        if index_value >= 75:
            status = 'EXTREME GREED'
            action = 'Time to be cautious - market may be overheated'
        elif index_value >= 55:
            status = 'GREED'
            action = 'Market optimistic - watch for reversal signals'
        elif index_value >= 45:
            status = 'NEUTRAL'
            action = 'Balanced market - follow technical signals'
        elif index_value >= 25:
            status = 'FEAR'
            action = 'Market pessimistic - look for buying opportunities'
        else:
            status = 'EXTREME FEAR'
            action = 'Potential buying opportunity - but confirm with technicals'
        
        return {
            'index': index_value,
            'status': status,
            'recommendation': action,
            'components': {
                'volatility': random.randint(0, 100),
                'market_momentum': random.randint(0, 100),
                'social_media': random.randint(0, 100),
                'surveys': random.randint(0, 100),
                'dominance': random.randint(0, 100)
            }
        }
    
    def get_upcoming_events(self) -> List[Dict]:
        """Get upcoming economic events"""
        return self.economic_calendar
    
    def analyze_correlation(self) -> Dict:
        """Analyze crypto correlation with traditional markets"""
        return {
            'btc_sp500_correlation': {
                'value': 0.65,
                'interpretation': 'Moderate positive correlation',
                'meaning': 'BTC tends to follow stock market trends'
            },
            'btc_gold_correlation': {
                'value': 0.25,
                'interpretation': 'Weak positive correlation',
                'meaning': 'Limited gold-like safe haven behavior'
            },
            'btc_dxy_correlation': {
                'value': -0.45,
                'interpretation': 'Moderate negative correlation',
                'meaning': 'Strong USD typically negative for BTC'
            },
            'current_market_regime': 'RISK-ON',
            'crypto_behavior': 'Acting as risk asset, following tech stocks',
            'recommendation': 'Watch stock market indices and DXY for crypto direction'
        }
    
    def get_institutional_sentiment(self) -> Dict:
        """Get institutional/whale sentiment"""
        return {
            'institutional_flow': {
                'status': 'NET INFLOW',
                'weekly_change': '+$125M',
                'interpretation': 'Institutions accumulating'
            },
            'whale_activity': {
                'large_transactions': 'INCREASED',
                'exchange_flows': 'NET OUTFLOW from exchanges',
                'meaning': 'Whales moving to cold storage - bullish'
            },
            'grayscale_btc_trust': {
                'premium_discount': '-2.5%',
                'interpretation': 'Trading at slight discount'
            },
            'etf_flows': {
                'status': 'POSITIVE',
                'trend': 'Increasing institutional adoption'
            },
            'overall_sentiment': 'CAUTIOUSLY BULLISH',
            'confidence': 'MODERATE'
        }
    
    def generate_news_summary(self) -> str:
        """Generate comprehensive news summary"""
        fed = self.get_fed_impact_analysis()
        china = self.get_china_market_analysis()
        fear_greed = self.get_market_fear_greed_index()
        correlation = self.analyze_correlation()
        institutional = self.get_institutional_sentiment()
        
        summary = f"""
╔═══════════════════════════════════════════════════════════════╗
║           📰 CRYPTO MARKET NEWS & SENTIMENT ANALYSIS          ║
╚═══════════════════════════════════════════════════════════════╝

📊 FEAR & GREED INDEX: {fear_greed['index']}/100 - {fear_greed['status']}
   💡 {fear_greed['recommendation']}

🏦 FEDERAL RESERVE (FED) ANALYSIS:
   • Current Rate: {fed['current_rate']}
   • Outlook: {fed['current_outlook']}
   • Inflation: {fed['key_levels']['current_inflation']} (Target: {fed['key_levels']['inflation_target']})
   • Impact: Rate cuts would be BULLISH for crypto

🇨🇳 CHINA MARKET IMPACT:
   • Regulation: {china['regulation_status']}
   • GDP Target: {china['economic_health']['gdp_growth']}
   • US-China Relations: {china['us_china_relations']['status']}
   • Crypto Effect: {china['crypto_impact']['crypto_effect']}

📈 MARKET CORRELATIONS:
   • BTC vs S&P500: {correlation['btc_sp500_correlation']['value']} ({correlation['btc_sp500_correlation']['interpretation']})
   • BTC vs USD (DXY): {correlation['btc_dxy_correlation']['value']} ({correlation['btc_dxy_correlation']['interpretation']})
   • Current Regime: {correlation['current_market_regime']}

🐋 INSTITUTIONAL SENTIMENT:
   • Flow Status: {institutional['institutional_flow']['status']}
   • Whale Activity: {institutional['whale_activity']['large_transactions']}
   • Exchange Flows: {institutional['whale_activity']['exchange_flows']}
   • Overall: {institutional['overall_sentiment']}

⚠️ KEY UPCOMING EVENTS:
"""
        
        for event in self.economic_calendar[:3]:
            summary += f"   • {event['date']}: {event['event']} (Impact: {event['impact']})\n"
        
        summary += """
💡 TRADING IMPLICATIONS:
   1. Watch FED decisions and inflation data closely
   2. Monitor S&P500 for BTC direction (high correlation)
   3. Strong USD typically negative for crypto
   4. Institutional accumulation is bullish signal
   5. China policy changes could be major catalyst

🎯 RECOMMENDATION: Factor in macro news with technical analysis for best results!
"""
        
        return summary