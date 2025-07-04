"""
技术分析Agent
负责计算技术指标、识别形态和生成技术分析报告
"""
import pandas as pd
from typing import Dict, Any
from datetime import datetime
import logging

from ..base_agent import BaseAgent, AgentResult
from .technical_analyzer import TechnicalAnalyzer

class TechAgent(BaseAgent):
    """技术分析Agent"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("TechAgent", config)
        self.analyzer = TechnicalAnalyzer()
        self.analysis_cache = {}  # 缓存分析结果
        
    async def initialize(self) -> bool:
        """初始化技术分析Agent"""
        try:
            self.logger.info("Initializing TechAgent...")
            self.status = "ready"
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize TechAgent: {e}")
            self.status = "error"
            return False
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理技术分析请求"""
        start_time = datetime.now()
        task_id = input_data.get("task_id", f"tech_{int(start_time.timestamp())}")
        
        try:
            analysis_type = input_data.get("type", "full_analysis")
            symbol = input_data.get("symbol", "unknown")
            data = input_data.get("data", {})
            
            if analysis_type == "indicators":
                result_data = await self._calculate_indicators(symbol, data)
            elif analysis_type == "patterns":
                result_data = await self._identify_patterns(symbol, data)
            elif analysis_type == "signals":
                result_data = await self._generate_signals(symbol, data)
            elif analysis_type == "full_analysis":
                result_data = await self._full_technical_analysis(symbol, data)
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # 缓存结果
            cache_key = f"{symbol}_{analysis_type}_{int(start_time.timestamp())}"
            self.analysis_cache[cache_key] = result_data
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="success",
                data=result_data,
                timestamp=datetime.now(),
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Error in technical analysis: {e}")
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="error",
                data={},
                timestamp=datetime.now(),
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _calculate_indicators(self, symbol: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """计算技术指标"""
        try:
            # 将数据转换为DataFrame
            df = self._prepare_dataframe(data)
            
            if df.empty:
                return {"error": "No valid data provided"}
            
            # 计算技术指标
            indicators = self.analyzer.calculate_basic_indicators(df)
            
            return {
                "symbol": symbol,
                "indicators": indicators,
                "data_points": len(df),
                "analysis_time": datetime.now().isoformat(),
                "last_price": float(df['close'].iloc[-1]) if 'close' in df.columns else None
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating indicators for {symbol}: {e}")
            return {"error": str(e)}
    
    async def _identify_patterns(self, symbol: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """识别技术形态"""
        try:
            df = self._prepare_dataframe(data)
            
            if df.empty:
                return {"error": "No valid data provided"}
            
            # 识别形态
            patterns = self.analyzer.identify_patterns(df)
            
            return {
                "symbol": symbol,
                "patterns": patterns,
                "analysis_time": datetime.now().isoformat(),
                "data_period": f"{len(df)} trading days"
            }
            
        except Exception as e:
            self.logger.error(f"Error identifying patterns for {symbol}: {e}")
            return {"error": str(e)}
    
    async def _generate_signals(self, symbol: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """生成交易信号"""
        try:
            df = self._prepare_dataframe(data)
            
            if df.empty:
                return {"error": "No valid data provided"}
            
            # 计算指标
            indicators = self.analyzer.calculate_basic_indicators(df)
            
            # 识别形态
            patterns = self.analyzer.identify_patterns(df)
            
            # 生成信号
            signals = self.analyzer.generate_trading_signals(indicators, patterns)
            
            return {
                "symbol": symbol,
                "signals": signals,
                "current_price": float(df['close'].iloc[-1]) if 'close' in df.columns else None,
                "analysis_time": datetime.now().isoformat(),
                "confidence_level": self._calculate_confidence(signals, indicators)
            }
            
        except Exception as e:
            self.logger.error(f"Error generating signals for {symbol}: {e}")
            return {"error": str(e)}
    
    async def _full_technical_analysis(self, symbol: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """完整技术分析"""
        try:
            df = self._prepare_dataframe(data)
            
            if df.empty:
                return {"error": "No valid data provided"}
            
            # 完整分析
            indicators = self.analyzer.calculate_basic_indicators(df)
            patterns = self.analyzer.identify_patterns(df)
            signals = self.analyzer.generate_trading_signals(indicators, patterns)
            
            # 综合评估
            technical_score = self._calculate_technical_score(indicators, patterns, signals)
            risk_assessment = self._assess_risk(indicators, patterns)
            
            # 生成技术分析报告
            report = self._generate_technical_report(symbol, indicators, patterns, signals, technical_score, risk_assessment)
            
            return {
                "symbol": symbol,
                "current_price": float(df['close'].iloc[-1]) if 'close' in df.columns else None,
                "technical_score": technical_score,
                "risk_level": risk_assessment["risk_level"],
                "indicators": indicators,
                "patterns": patterns,
                "signals": signals,
                "report": report,
                "analysis_time": datetime.now().isoformat(),
                "data_quality": self._assess_data_quality(df)
            }
            
        except Exception as e:
            self.logger.error(f"Error in full technical analysis for {symbol}: {e}")
            return {"error": str(e)}
    
    def _prepare_dataframe(self, data: Dict[str, Any]) -> pd.DataFrame:
        """准备数据框架"""
        try:
            if isinstance(data, dict) and "data" in data:
                # 如果数据在data字段中
                df_data = data["data"]
            elif isinstance(data, list):
                # 如果直接是列表
                df_data = data
            else:
                # 尝试直接转换
                df_data = data
            
            # 转换为DataFrame
            if isinstance(df_data, list) and df_data:
                df = pd.DataFrame(df_data)
            elif isinstance(df_data, pd.DataFrame):
                df = df_data.copy()
            else:
                return pd.DataFrame()
            
            # 标准化列名
            column_mapping = {
                '开盘': 'open', '最高': 'high', '最低': 'low', 
                '收盘': 'close', '成交量': 'volume', '日期': 'date',
                '开盘价': 'open', '最高价': 'high', '最低价': 'low',
                '收盘价': 'close', '现价': 'close', '成交额': 'amount'
            }
            
            # 重命名列
            df = df.rename(columns=column_mapping)
            df.columns = df.columns.str.lower()
            
            # 确保必要的列存在
            required_cols = ['open', 'high', 'low', 'close']
            if not all(col in df.columns for col in required_cols):
                self.logger.warning(f"Missing required columns. Available: {df.columns.tolist()}")
                return pd.DataFrame()
            
            # 转换数据类型
            for col in required_cols:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            if 'volume' in df.columns:
                df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
            
            # 删除无效数据
            df = df.dropna(subset=required_cols)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error preparing dataframe: {e}")
            return pd.DataFrame()
    
    def _calculate_confidence(self, signals: Dict[str, Any], indicators: Dict[str, Any]) -> str:
        """计算信号置信度"""
        try:
            buy_signals = len(signals.get("buy_signals", []))
            sell_signals = len(signals.get("sell_signals", []))
            
            total_signals = buy_signals + sell_signals
            
            if total_signals >= 4:
                return "high"
            elif total_signals >= 2:
                return "medium"
            else:
                return "low"
                
        except:
            return "low"
    
    def _calculate_technical_score(self, indicators: Dict[str, Any], patterns: Dict[str, Any], signals: Dict[str, Any]) -> int:
        """计算技术评分 (0-100)"""
        try:
            score = 50  # 基础分
            
            # 基于信号强度调整分数
            signal_strength = signals.get("signal_strength", "hold")
            
            if signal_strength == "strong_buy":
                score += 30
            elif signal_strength == "buy":
                score += 15
            elif signal_strength == "strong_sell":
                score -= 30
            elif signal_strength == "sell":
                score -= 15
            
            # 基于技术指标调整
            if 'rsi' in indicators and indicators['rsi']:
                rsi = indicators['rsi'][-1]
                if 30 <= rsi <= 70:  # 正常范围
                    score += 5
            
            # 基于形态调整
            breakout_signals = patterns.get("breakout_signals", [])
            if breakout_signals:
                if any("向上突破" in signal for signal in breakout_signals):
                    score += 10
                elif any("向下突破" in signal for signal in breakout_signals):
                    score -= 10
            
            return max(0, min(100, score))
            
        except:
            return 50
    
    def _assess_risk(self, indicators: Dict[str, Any], patterns: Dict[str, Any]) -> Dict[str, Any]:
        """评估风险"""
        try:
            risk_factors = []
            risk_score = 0
            
            # 波动率风险
            if 'atr' in indicators and indicators['atr']:
                atr = indicators['atr'][-1]
                if atr > 5:  # 高波动
                    risk_factors.append("高波动率")
                    risk_score += 20
            
            # RSI极值风险
            if 'rsi' in indicators and indicators['rsi']:
                rsi = indicators['rsi'][-1]
                if rsi > 80:
                    risk_factors.append("RSI超买")
                    risk_score += 15
                elif rsi < 20:
                    risk_factors.append("RSI超卖")
                    risk_score += 15
            
            # 趋势风险
            trend_info = patterns.get("trend_info", {})
            if trend_info.get("volatility", 0) > 0.05:
                risk_factors.append("高波动趋势")
                risk_score += 10
            
            # 确定风险等级
            if risk_score > 40:
                risk_level = "high"
            elif risk_score > 20:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            return {
                "risk_level": risk_level,
                "risk_score": risk_score,
                "risk_factors": risk_factors
            }
            
        except:
            return {"risk_level": "unknown", "risk_score": 50, "risk_factors": []}
    
    def _generate_technical_report(self, symbol: str, indicators: Dict, patterns: Dict, 
                                 signals: Dict, technical_score: int, risk_assessment: Dict) -> str:
        """生成技术分析报告"""
        try:
            report = f"## {symbol} 技术分析报告\n\n"
            
            # 综合评价
            report += f"**技术评分**: {technical_score}/100\n"
            report += f"**风险等级**: {risk_assessment['risk_level']}\n\n"
            
            # 信号摘要
            signal_strength = signals.get("signal_strength", "hold")
            report += f"**交易信号**: {signal_strength}\n"
            
            if signals.get("buy_signals"):
                report += f"**买入信号**: {', '.join(signals['buy_signals'])}\n"
            
            if signals.get("sell_signals"):
                report += f"**卖出信号**: {', '.join(signals['sell_signals'])}\n"
            
            if signals.get("hold_signals"):
                report += f"**观望信号**: {', '.join(signals['hold_signals'])}\n"
            
            report += "\n"
            
            # 关键指标
            report += "### 关键技术指标\n"
            
            if 'rsi' in indicators and indicators['rsi']:
                rsi = indicators['rsi'][-1]
                report += f"- **RSI**: {rsi:.2f} "
                if rsi > 70:
                    report += "(超买)\n"
                elif rsi < 30:
                    report += "(超卖)\n"
                else:
                    report += "(正常)\n"
            
            if 'macd' in indicators and indicators['macd']:
                macd = indicators['macd'][-1]
                report += f"- **MACD**: {macd:.4f}\n"
            
            # 形态分析
            if patterns.get("breakout_signals") or patterns.get("reversal_signals"):
                report += "\n### 形态分析\n"
                
                if patterns.get("breakout_signals"):
                    report += f"- **突破信号**: {', '.join(patterns['breakout_signals'])}\n"
                
                if patterns.get("reversal_signals"):
                    report += f"- **反转信号**: {', '.join(patterns['reversal_signals'])}\n"
            
            # 风险提示
            if risk_assessment.get("risk_factors"):
                report += "\n### 风险提示\n"
                for factor in risk_assessment["risk_factors"]:
                    report += f"- {factor}\n"
            
            return report
            
        except Exception as e:
            return f"技术分析报告生成失败: {str(e)}"
    
    def _assess_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """评估数据质量"""
        try:
            return {
                "total_records": len(df),
                "missing_values": df.isnull().sum().to_dict(),
                "data_completeness": (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
                "date_range": {
                    "start": df.index[0] if not df.empty else None,
                    "end": df.index[-1] if not df.empty else None
                }
            }
        except:
            return {"data_quality": "unknown"}
    
    async def cleanup(self) -> bool:
        """清理资源"""
        try:
            self.analysis_cache.clear()
            self.status = "stopped"
            return True
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return False