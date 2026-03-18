"""
Trading Chatbot Module
AI-powered assistant for trading questions and analysis
"""

import random
from typing import List, Dict
import re

class TradingChatbot:
    """Intelligent trading chatbot assistant"""
    
    def __init__(self):
        self.context = []
        self.knowledge_base = self._build_knowledge_base()
    
    def _build_knowledge_base(self) -> Dict:
        """Build trading knowledge base"""
        return {
            'rsi': {
                'keywords': ['rsi', 'relative strength', 'overbought', 'oversold'],
                'responses': [
                    "RSI (Relative Strength Index) là chỉ báo động lượng dao động từ 0-100. RSI > 70 cho thấy tín hiệu quá mua (overbought), RSI < 30 cho thấy quá bán (oversold). Đây là tín hiệu tốt để tìm điểm vào lệnh.",
                    "RSI được tính dựa trên tốc độ và biến động giá. Khi RSI vượt 70, thị trường có thể sắp điều chỉnh giảm. Khi RSI dưới 30, có thể là cơ hội mua vào.",
                ]
            },
            'macd': {
                'keywords': ['macd', 'moving average', 'histogram'],
                'responses': [
                    "MACD (Moving Average Convergence Divergence) gồm 3 thành phần: đường MACD, đường tín hiệu, và histogram. Khi MACD cắt lên đường signal = tín hiệu mua, cắt xuống = tín hiệu bán.",
                    "MACD histogram cho biết động lượng của xu hướng. Histogram dương và tăng = xu hướng tăng mạnh, histogram âm và giảm = xu hướng giảm mạnh.",
                ]
            },
            'ict': {
                'keywords': ['ict', 'inner circle', 'order block', 'fvg', 'fair value gap', 'liquidity'],
                'responses': [
                    "ICT (Inner Circle Trading) tập trung vào cách Smart Money vận hành: Order Blocks (khối lệnh lớn), Fair Value Gaps (khoảng trống giá), và Liquidity Sweeps (quét thanh khoản). Smart Money thường tạo bẫy để lấy thanh khoản từ retail traders.",
                    "Order Blocks là vùng mà các tổ chức lớn đặt lệnh. Fair Value Gap là khoảng trống giá chưa được fill, thường giá sẽ quay về test lại. Liquidity nằm ở các đỉnh/đáy gần nhất.",
                ]
            },
            'wyckoff': {
                'keywords': ['wyckoff', 'accumulation', 'distribution', 'spring', 'markup', 'markdown'],
                'responses': [
                    "Phương pháp Wyckoff có 4 pha: Accumulation (tích lũy), Markup (tăng giá), Distribution (phân phối), Markdown (giảm giá). Spring là tín hiệu quan trọng trong pha tích lũy - giá đột ngột giảm mạnh rồi phục hồi nhanh.",
                    "Trong pha Accumulation, Smart Money âm thầm mua vào. Volume tăng cao nhưng giá đi ngang. Khi Spring xuất hiện (test support), đó là dấu hiệu sắp Markup.",
                ]
            },
            'fibonacci': {
                'keywords': ['fibonacci', 'fibo', 'retracement', '0.618', '0.382'],
                'responses': [
                    "Fibonacci Retracement dùng để tìm mức hỗ trợ/kháng cự tiềm năng. Các mức quan trọng: 23.6%, 38.2%, 50%, 61.8%, 78.6%. Mức 61.8% (golden ratio) thường là vùng đảo chiều mạnh nhất.",
                    "Cách dùng Fibonacci: Vẽ từ đáy lên đỉnh trong uptrend, từ đỉnh xuống đáy trong downtrend. Giá thường pullback về các mức Fibo trước khi tiếp tục xu hướng.",
                ]
            },
            'elliott_wave': {
                'keywords': ['elliott', 'wave', 'impulse', 'corrective', 'sóng'],
                'responses': [
                    "Elliott Wave Theory: Thị trường di chuyển theo 5 sóng impulsive (1-2-3-4-5) theo xu hướng, và 3 sóng corrective (A-B-C) ngược xu hướng. Sóng 3 thường mạnh nhất và dài nhất.",
                    "Các quy tắc Elliott Wave: Sóng 2 không được phá đáy sóng 1, sóng 3 không phải ngắn nhất, sóng 4 không overlap sóng 1. Hiểu được sóng hiện tại giúp dự đoán chuyển động tiếp theo.",
                ]
            },
            'risk': {
                'keywords': ['risk', 'money management', 'position size', 'stop loss', 'rủi ro', 'quản lý vốn'],
                'responses': [
                    "Quản lý rủi ro là quan trọng nhất trong trading! Quy tắc vàng: Chỉ rủi ro 1-2% vốn mỗi lệnh, đặt stop loss trước khi vào lệnh, tỷ lệ Risk/Reward tối thiểu 1:2 (rủi ro 1 để kiếm 2).",
                    "Position sizing công thức: (Account Size × Risk %) / Stop Loss Distance. Ví dụ: Tài khoản $10,000, rủi ro 2%, SL 5% = ($10,000 × 0.02) / 0.05 = $4,000 position.",
                ]
            },
            'news': {
                'keywords': ['news', 'fed', 'china', 'inflation', 'tin tức', 'lãi suất'],
                'responses': [
                    "Tin tức kinh tế tác động mạnh đến crypto: Quyết định lãi suất của FED, chính sách của Trung Quốc, dữ liệu lạm phát CPI/PPI, tình hình ngân hàng. Khi FED tăng lãi suất, thường crypto giảm giá.",
                    "Các sự kiện quan trọng: FOMC meetings (lãi suất FED), NFP (việc làm Mỹ), CPI (lạm phát), GDP, căng thẳng Mỹ-Trung. Nên kiểm tra economic calendar trước khi trade.",
                ]
            },
            'strategy': {
                'keywords': ['strategy', 'trading plan', 'chiến lược', 'setup', 'entry'],
                'responses': [
                    "Trading strategy tốt cần có: 1) Setup rõ ràng (điều kiện vào lệnh), 2) Risk management (SL/TP), 3) Timeframe phù hợp, 4) Xác nhận từ nhiều chỉ báo. Không FOMO, tuân thủ kế hoạch!",
                    "Các chiến lược phổ biến: Trend Following (theo xu hướng), Mean Reversion (giá về trung bình), Breakout Trading (đột phá), Scalping (lướt sóng ngắn). Chọn chiến lược phù hợp tính cách.",
                ]
            },
            'psychology': {
                'keywords': ['psychology', 'emotion', 'fear', 'greed', 'tâm lý', 'cảm xúc'],
                'responses': [
                    "Tâm lý trading là yếu tố quyết định 70% thành công. Hai kẻ thù lớn nhất: Fear (sợ hãi) và Greed (tham lam). Cần có discipline (kỷ luật), patience (kiên nhẫn), và accept losses (chấp nhận thua lỗ).",
                    "Các lỗi tâm lý thường gặp: Revenge trading (trade trả thù sau khi thua), FOMO (sợ bỏ lỡ cơ hội), Overtrading (trade quá nhiều), không cắt lỗ. Giải pháp: Có trading plan và tuân thủ nghiêm ngặt!",
                ]
            }
        }
    
    def get_response(self, user_input: str) -> str:
        """Generate response based on user input"""
        user_input = user_input.lower().strip()
        
        # Add to context
        self.context.append(user_input)
        if len(self.context) > 5:
            self.context.pop(0)
        
        # Check for greetings
        if any(word in user_input for word in ['hi', 'hello', 'chào', 'xin chào', 'hey']):
            return "Xin chào! 👋 Tôi là AI Trading Assistant. Tôi có thể giúp bạn về: RSI, MACD, ICT, Wyckoff, Fibonacci, Elliott Wave, Risk Management, News Analysis. Bạn muốn hỏi về gì?"
        
        # Check for help
        if any(word in user_input for word in ['help', 'giúp', 'hỗ trợ', 'hướng dẫn']):
            return """📚 TÔI CÓ THỂ GIÚP BẠN:

1. 📊 Chỉ báo kỹ thuật: RSI, MACD, ADX, Bollinger Bands
2. 🎯 ICT Analysis: Order Blocks, FVG, Liquidity
3. 📈 Wyckoff Method: Accumulation, Distribution
4. 🌊 Fibonacci & Elliott Wave
5. 💰 Risk & Money Management
6. 📰 Phân tích tin tức kinh tế (FED, Mỹ-Trung)
7. 🧠 Trading Psychology
8. 📋 Trading Strategies

Hãy hỏi tôi bất cứ điều gì về trading!"""
        
        # Search knowledge base
        for topic, data in self.knowledge_base.items():
            if any(keyword in user_input for keyword in data['keywords']):
                response = random.choice(data['responses'])
                return response + "\n\n💡 Bạn có câu hỏi nào khác không?"
        
        # Questions about current market
        if any(word in user_input for word in ['nên mua', 'should buy', 'mua gì', 'buy what', 'entry']):
            return """🎯 ĐỂ XÁC ĐỊNH ĐIỂM VÀO LỆNH TỐT:

1. ✅ Đợi confluence (nhiều tín hiệu cùng hướng):
   - RSI oversold/overbought
   - MACD crossover
   - Price tại Fibonacci level
   - Order Block or FVG

2. ✅ Xác nhận xu hướng (trend):
   - ADX > 25 = xu hướng rõ ràng
   - Higher highs & higher lows = uptrend
   - Lower highs & lower lows = downtrend

3. ✅ Volume confirmation
4. ✅ Đặt Stop Loss TRƯỚC khi vào lệnh
5. ✅ Risk/Reward tối thiểu 1:2

Không bao giờ FOMO vào lệnh!"""
        
        # Questions about when to sell
        if any(word in user_input for word in ['bán', 'sell', 'exit', 'take profit', 'tp']):
            return """💰 CHIẾN LƯỢC CHỐT LỜI:

1. 🎯 Take Profit theo kế hoạch:
   - Tại Fibonacci extension levels
   - Tại kháng cự quan trọng
   - Risk/Reward đã đạt mục tiêu

2. 📊 Trailing Stop:
   - Di chuyển SL theo giá khi lời
   - Bảo vệ lợi nhuận đã có

3. ⚠️ Tín hiệu đảo chiều:
   - RSI divergence
   - MACD crossover ngược
   - Break of market structure

4. 📈 Chiến lược Scale Out:
   - Bán 1/3 tại TP1
   - Bán 1/3 tại TP2
   - Để 1/3 chạy theo trend

Đừng tham lam quá mức!"""
        
        # Default response with suggestions
        suggestions = [
            "Bạn có thể hỏi tôi về: 'RSI là gì?', 'Cách dùng MACD?', 'ICT là gì?', 'Wyckoff method?', 'Cách quản lý rủi ro?'",
            "Tôi có thể giúp bạn về: Fibonacci, Elliott Wave, Order Blocks, Risk Management, Trading Psychology",
            "Hỏi tôi về: 'Khi nào nên mua?', 'Cách đặt stop loss?', 'Trading strategy nào tốt?', 'Tin tức ảnh hưởng như thế nào?'"
        ]
        
        return f"🤔 Tôi chưa hiểu rõ câu hỏi của bạn. {random.choice(suggestions)}\n\nHoặc gõ 'help' để xem danh sách chủ đề tôi có thể giúp!"
    
    def get_market_summary(self, analysis_results: Dict) -> str:
        """Generate natural language market summary"""
        rsi = analysis_results.get('rsi', 50)
        macd_hist = analysis_results.get('macd_hist', 0)
        adx = analysis_results.get('adx', 25)
        signal = analysis_results.get('overall_signal', 'NEUTRAL')
        
        summary = "📊 PHÂN TÍCH THỊ TRƯỜNG:\n\n"
        
        # RSI analysis
        if rsi > 70:
            summary += f"⚠️ RSI = {rsi:.1f} - Thị trường đang QUÁMUA. Cẩn thận với điều chỉnh giảm.\n"
        elif rsi < 30:
            summary += f"✅ RSI = {rsi:.1f} - Thị trường đang QUÁBÁN. Có thể tìm cơ hội mua.\n"
        else:
            summary += f"📊 RSI = {rsi:.1f} - Ở vùng trung lập.\n"
        
        # MACD analysis
        if macd_hist > 0:
            summary += f"📈 MACD Histogram dương - Động lượng TĂNG.\n"
        else:
            summary += f"📉 MACD Histogram âm - Động lượng GIẢM.\n"
        
        # ADX analysis
        if adx > 25:
            summary += f"💪 ADX = {adx:.1f} - Xu hướng MẠNH.\n"
        else:
            summary += f"😐 ADX = {adx:.1f} - Xu hướng YẾU, thị trường đang sideway.\n"
        
        # Overall signal
        summary += f"\n🎯 TÍN HIỆU TỔNG HỢP: {signal}\n"
        
        if signal == 'BUY':
            summary += "💚 Các chỉ báo nghiêng về xu hướng TĂNG. Tìm điểm entry với RR tốt.\n"
        elif signal == 'SELL':
            summary += "❤️ Các chỉ báo nghiêng về xu hướng GIẢM. Cân nhắc short hoặc chờ.\n"
        else:
            summary += "⚪ Tín hiệu chưa rõ ràng. Nên CHỜ đợi setup tốt hơn.\n"
        
        summary += "\n⚠️ Lưu ý: Luôn sử dụng stop loss và quản lý rủi ro!"
        
        return summary