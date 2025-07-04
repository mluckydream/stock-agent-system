"""
技术分析模块
计算各种技术指标和识别技术形态
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
import pandas_ta as ta

class TechnicalAnalyzer:
    """技术分析器"""
    
    def __init__(self):
        self.indicators = {}
    
    def calculate_basic_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """计算基础技术指标"""
        if df.empty or len(df) < 20:
            return {}
        
        # 确保数据列名标准化
        price_cols = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in df.columns.str.lower() for col in price_cols):
            # 尝试映射中文列名
            column_mapping = {
                '开盘': 'open', '最高': 'high', '最低': 'low', 
                '收盘': 'close', '成交量': 'volume',
                '开盘价': 'open', '最高价': 'high', '最低价': 'low',
                '收盘价': 'close', '现价': 'close'
            }
            df = df.rename(columns=column_mapping)
            df.columns = df.columns.str.lower()
        
        try:
            close = df['close']
            high = df['high']
            low = df['low']
            volume = df['volume'] if 'volume' in df.columns else pd.Series([0] * len(df))
            
            indicators = {}
            
            # 移动平均线
            indicators['ma5'] = ta.sma(close, length=5)
            indicators['ma10'] = ta.sma(close, length=10)
            indicators['ma20'] = ta.sma(close, length=20)
            indicators['ma60'] = ta.sma(close, length=60)
            
            # MACD
            macd_data = ta.macd(close)
            if macd_data is not None:
                indicators['macd'] = macd_data['MACD_12_26_9']
                indicators['macd_signal'] = macd_data['MACDs_12_26_9']
                indicators['macd_hist'] = macd_data['MACDh_12_26_9']
            
            # RSI
            indicators['rsi'] = ta.rsi(close, length=14)
            
            # KDJ
            stoch_data = ta.stoch(high, low, close)
            if stoch_data is not None:
                indicators['k'] = stoch_data['STOCHk_14_3_3']
                indicators['d'] = stoch_data['STOCHd_14_3_3']
                # J值计算
                indicators['j'] = 3 * indicators['k'] - 2 * indicators['d']
            
            # 布林带
            bb_data = ta.bbands(close, length=20)
            if bb_data is not None:
                indicators['bb_upper'] = bb_data['BBU_20_2.0']
                indicators['bb_middle'] = bb_data['BBM_20_2.0']
                indicators['bb_lower'] = bb_data['BBL_20_2.0']
            
            # 成交量指标
            if not volume.isna().all():
                indicators['volume_ma5'] = ta.sma(volume, length=5)
                indicators['volume_ma10'] = ta.sma(volume, length=10)
                
                # OBV
                indicators['obv'] = ta.obv(close, volume)
            
            # ATR (平均真实波幅)
            indicators['atr'] = ta.atr(high, low, close, length=14)
            
            # 威廉指标
            indicators['wr'] = ta.willr(high, low, close, length=14)
            
            return {k: v.tolist() if hasattr(v, 'tolist') else v for k, v in indicators.items() if v is not None}
            
        except Exception as e:
            print(f"Error calculating indicators: {e}")
            return {}
    
    def identify_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """识别技术形态"""
        if df.empty or len(df) < 20:
            return {}
        
        patterns = {}
        close = df['close']
        high = df['high']
        low = df['low']
        
        try:
            # 支撑阻力位
            patterns.update(self._find_support_resistance(high, low, close))
            
            # 趋势判断
            patterns.update(self._analyze_trend(close))
            
            # 反转形态
            patterns.update(self._detect_reversal_patterns(high, low, close))
            
            # 突破形态
            patterns.update(self._detect_breakout_patterns(high, low, close))
            
        except Exception as e:
            print(f"Error identifying patterns: {e}")
        
        return patterns
    
    def _find_support_resistance(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict[str, Any]:
        """寻找支撑阻力位"""
        try:
            # 近期最高最低点
            recent_high = high.tail(20).max()
            recent_low = low.tail(20).min()
            current_price = close.iloc[-1]
            
            # 计算关键位
            pivot = (recent_high + recent_low + current_price) / 3
            resistance1 = 2 * pivot - recent_low
            support1 = 2 * pivot - recent_high
            
            return {
                "support_level": float(support1),
                "resistance_level": float(resistance1),
                "pivot_point": float(pivot),
                "recent_high": float(recent_high),
                "recent_low": float(recent_low)
            }
        except:
            return {}
    
    def _analyze_trend(self, close: pd.Series) -> Dict[str, Any]:
        """分析趋势"""
        try:
            # 短期趋势 (5日)
            short_trend = close.tail(5).pct_change().mean()
            
            # 中期趋势 (20日)
            medium_trend = close.tail(20).pct_change().mean()
            
            # 长期趋势 (60日)
            long_trend = close.tail(60).pct_change().mean() if len(close) >= 60 else medium_trend
            
            # 趋势强度
            volatility = close.tail(20).std() / close.tail(20).mean()
            
            return {
                "short_trend": "上涨" if short_trend > 0.005 else "下跌" if short_trend < -0.005 else "横盘",
                "medium_trend": "上涨" if medium_trend > 0.002 else "下跌" if medium_trend < -0.002 else "横盘",
                "long_trend": "上涨" if long_trend > 0.001 else "下跌" if long_trend < -0.001 else "横盘",
                "trend_strength": "强" if volatility < 0.02 else "中" if volatility < 0.05 else "弱",
                "volatility": float(volatility)
            }
        except:
            return {}
    
    def _detect_reversal_patterns(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict[str, Any]:
        """检测反转形态"""
        patterns = {"reversal_signals": []}
        
        try:
            if len(close) < 10:
                return patterns
            
            # 检测双顶/双底
            recent_highs = high.tail(20).rolling(5).max()
            recent_lows = low.tail(20).rolling(5).min()
            
            # 简单的双顶检测
            if len(recent_highs.dropna()) >= 2:
                max_points = recent_highs.dropna().tail(10)
                if len(max_points) >= 2:
                    last_two_highs = max_points.tail(2).values
                    if abs(last_two_highs[0] - last_two_highs[1]) / last_two_highs[0] < 0.03:
                        patterns["reversal_signals"].append("可能双顶形态")
            
            # 简单的双底检测
            if len(recent_lows.dropna()) >= 2:
                min_points = recent_lows.dropna().tail(10)
                if len(min_points) >= 2:
                    last_two_lows = min_points.tail(2).values
                    if abs(last_two_lows[0] - last_two_lows[1]) / last_two_lows[0] < 0.03:
                        patterns["reversal_signals"].append("可能双底形态")
            
            # 头肩形态检测（简化版）
            if len(close) >= 15:
                recent_data = close.tail(15)
                mid_point = len(recent_data) // 2
                
                if (recent_data.iloc[mid_point] > recent_data.iloc[0] and 
                    recent_data.iloc[mid_point] > recent_data.iloc[-1]):
                    patterns["reversal_signals"].append("可能头肩顶形态")
                elif (recent_data.iloc[mid_point] < recent_data.iloc[0] and 
                      recent_data.iloc[mid_point] < recent_data.iloc[-1]):
                    patterns["reversal_signals"].append("可能头肩底形态")
        
        except Exception as e:
            print(f"Error detecting reversal patterns: {e}")
        
        return patterns
    
    def _detect_breakout_patterns(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict[str, Any]:
        """检测突破形态"""
        patterns = {"breakout_signals": []}
        
        try:
            if len(close) < 20:
                return patterns
            
            current_price = close.iloc[-1]
            
            # 近20日最高最低
            period_high = high.tail(20).max()
            period_low = low.tail(20).min()
            
            # 突破检测
            if current_price > period_high * 0.98:  # 接近或突破最高点
                patterns["breakout_signals"].append("向上突破")
            elif current_price < period_low * 1.02:  # 接近或跌破最低点
                patterns["breakout_signals"].append("向下突破")
            
            # 成交量突破检测（如果有成交量数据）
            # 这里可以添加成交量相关的突破判断
            
            # 箱体突破检测
            price_range = period_high - period_low
            box_size = price_range * 0.1  # 10%的箱体大小
            
            if price_range / period_low < 0.05:  # 价格在5%范围内震荡
                if current_price > period_high - box_size:
                    patterns["breakout_signals"].append("箱体上轨突破")
                elif current_price < period_low + box_size:
                    patterns["breakout_signals"].append("箱体下轨突破")
        
        except Exception as e:
            print(f"Error detecting breakout patterns: {e}")
        
        return patterns
    
    def generate_trading_signals(self, indicators: Dict[str, Any], patterns: Dict[str, Any]) -> Dict[str, Any]:
        """生成交易信号"""
        signals = {
            "buy_signals": [],
            "sell_signals": [],
            "hold_signals": [],
            "signal_strength": "weak"
        }
        
        try:
            # 基于技术指标的信号
            if 'rsi' in indicators and len(indicators['rsi']) > 0:
                current_rsi = indicators['rsi'][-1]
                if current_rsi < 30:
                    signals["buy_signals"].append("RSI超卖")
                elif current_rsi > 70:
                    signals["sell_signals"].append("RSI超买")
            
            # MACD信号
            if ('macd' in indicators and 'macd_signal' in indicators and 
                len(indicators['macd']) > 1 and len(indicators['macd_signal']) > 1):
                
                macd_current = indicators['macd'][-1]
                macd_prev = indicators['macd'][-2]
                signal_current = indicators['macd_signal'][-1]
                signal_prev = indicators['macd_signal'][-2]
                
                # 金叉死叉
                if macd_prev <= signal_prev and macd_current > signal_current:
                    signals["buy_signals"].append("MACD金叉")
                elif macd_prev >= signal_prev and macd_current < signal_current:
                    signals["sell_signals"].append("MACD死叉")
            
            # KDJ信号
            if ('k' in indicators and 'd' in indicators and 
                len(indicators['k']) > 0 and len(indicators['d']) > 0):
                
                k_value = indicators['k'][-1]
                d_value = indicators['d'][-1]
                
                if k_value < 20 and d_value < 20:
                    signals["buy_signals"].append("KDJ超卖")
                elif k_value > 80 and d_value > 80:
                    signals["sell_signals"].append("KDJ超买")
            
            # 移动平均线信号
            if ('ma5' in indicators and 'ma20' in indicators and 
                len(indicators['ma5']) > 0 and len(indicators['ma20']) > 0):
                
                ma5 = indicators['ma5'][-1]
                ma20 = indicators['ma20'][-1]
                
                if ma5 > ma20:
                    signals["buy_signals"].append("短期均线在长期均线之上")
                else:
                    signals["sell_signals"].append("短期均线在长期均线之下")
            
            # 形态信号
            if "breakout_signals" in patterns:
                for signal in patterns["breakout_signals"]:
                    if "向上突破" in signal:
                        signals["buy_signals"].append(signal)
                    elif "向下突破" in signal:
                        signals["sell_signals"].append(signal)
            
            # 计算信号强度
            total_buy = len(signals["buy_signals"])
            total_sell = len(signals["sell_signals"])
            
            if total_buy >= 3:
                signals["signal_strength"] = "strong_buy"
            elif total_buy >= 2:
                signals["signal_strength"] = "buy"
            elif total_sell >= 3:
                signals["signal_strength"] = "strong_sell"
            elif total_sell >= 2:
                signals["signal_strength"] = "sell"
            else:
                signals["signal_strength"] = "hold"
                signals["hold_signals"].append("信号不明确，建议观望")
        
        except Exception as e:
            print(f"Error generating trading signals: {e}")
            signals["hold_signals"].append("技术分析出错，建议观望")
        
        return signals