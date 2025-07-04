"""
可视化推荐Agent
基于LLM分析报告智能推荐图表类型和可视化方案
"""
import json
from typing import Dict, Any, List, Tuple
from datetime import datetime
import logging

from ..base_agent import BaseAgent, AgentResult

class VizAgent(BaseAgent):
    """可视化推荐Agent"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("VizAgent", config)
        self.chart_templates = self._load_chart_templates()
        self.recommendation_rules = self._load_recommendation_rules()
        
    async def initialize(self) -> bool:
        """初始化可视化Agent"""
        try:
            self.logger.info("Initializing VizAgent...")
            self.status = "ready"
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize VizAgent: {e}")
            self.status = "error"
            return False
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理可视化推荐请求"""
        start_time = datetime.now()
        task_id = input_data.get("task_id", f"viz_{int(start_time.timestamp())}")
        
        try:
            request_type = input_data.get("type", "chart_recommendation")
            
            if request_type == "chart_recommendation":
                result_data = await self._recommend_charts(input_data)
            elif request_type == "dashboard_layout":
                result_data = await self._recommend_dashboard_layout(input_data)
            elif request_type == "interactive_features":
                result_data = await self._recommend_interactive_features(input_data)
            else:
                raise ValueError(f"Unknown request type: {request_type}")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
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
            self.logger.error(f"Error in visualization recommendation: {e}")
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="error",
                data={"error": str(e)},
                timestamp=datetime.now(),
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _recommend_charts(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """推荐图表类型"""
        try:
            # 分析输入数据
            analysis_report = input_data.get("analysis_report", {})
            data_types = input_data.get("data_types", [])
            user_preferences = input_data.get("user_preferences", {})
            
            # 基于分析报告推荐图表
            chart_recommendations = []
            
            # 1. 基于数据类型推荐
            if "price_data" in data_types:
                chart_recommendations.extend(self._recommend_price_charts(analysis_report))
            
            if "volume_data" in data_types:
                chart_recommendations.extend(self._recommend_volume_charts(analysis_report))
            
            if "technical_indicators" in data_types:
                chart_recommendations.extend(self._recommend_indicator_charts(analysis_report))
            
            if "market_overview" in data_types:
                chart_recommendations.extend(self._recommend_market_charts(analysis_report))
            
            # 2. 基于分析内容推荐
            if analysis_report:
                content_recommendations = self._analyze_content_for_charts(analysis_report)
                chart_recommendations.extend(content_recommendations)
            
            # 3. 去重和优先级排序
            chart_recommendations = self._prioritize_recommendations(chart_recommendations, user_preferences)
            
            return {
                "chart_recommendations": chart_recommendations,
                "total_recommendations": len(chart_recommendations),
                "recommendation_basis": {
                    "data_types": data_types,
                    "analysis_available": bool(analysis_report),
                    "user_preferences": user_preferences
                },
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error recommending charts: {e}")
            return {"error": str(e)}
    
    def _recommend_price_charts(self, analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """推荐价格相关图表"""
        recommendations = []
        
        # K线图 - 基础必备
        recommendations.append({
            "chart_type": "candlestick",
            "title": "K线图",
            "description": "显示股票的开盘、收盘、最高、最低价",
            "priority": 10,
            "config": {
                "chart_library": "echarts",
                "features": ["zoom", "brush", "dataZoom"],
                "indicators": ["MA5", "MA10", "MA20"]
            },
            "reason": "价格分析的基础图表"
        })
        
        # 分时图
        recommendations.append({
            "chart_type": "line",
            "title": "分时图",
            "description": "显示股票实时价格走势",
            "priority": 8,
            "config": {
                "chart_library": "echarts",
                "features": ["realtime", "smooth"],
                "update_interval": 30
            },
            "reason": "实时监控价格变化"
        })
        
        # 如果有趋势分析，推荐趋势线图
        if self._has_trend_analysis(analysis_report):
            recommendations.append({
                "chart_type": "line_with_trend",
                "title": "趋势分析图",
                "description": "价格走势与趋势线",
                "priority": 7,
                "config": {
                    "chart_library": "plotly",
                    "features": ["trendline", "support_resistance"],
                    "annotations": True
                },
                "reason": "分析报告中提到趋势分析"
            })
        
        return recommendations
    
    def _recommend_volume_charts(self, analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """推荐成交量相关图表"""
        recommendations = []
        
        # 成交量柱状图
        recommendations.append({
            "chart_type": "bar",
            "title": "成交量图",
            "description": "显示成交量变化",
            "priority": 6,
            "config": {
                "chart_library": "echarts",
                "features": ["color_by_price_change"],
                "position": "below_price"
            },
            "reason": "量价分析必备"
        })
        
        # 如果有资金流向分析，推荐资金流图
        if self._has_money_flow_analysis(analysis_report):
            recommendations.append({
                "chart_type": "money_flow",
                "title": "资金流向图",
                "description": "显示主力资金流向",
                "priority": 7,
                "config": {
                    "chart_library": "d3",
                    "features": ["inflow_outflow", "net_flow"],
                    "time_periods": ["5min", "15min", "1h"]
                },
                "reason": "分析报告中提到资金流向"
            })
        
        return recommendations
    
    def _recommend_indicator_charts(self, analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """推荐技术指标图表"""
        recommendations = []
        
        # RSI指标
        recommendations.append({
            "chart_type": "line",
            "title": "RSI指标",
            "description": "相对强弱指标",
            "priority": 5,
            "config": {
                "chart_library": "echarts",
                "features": ["overbought_oversold_lines"],
                "thresholds": [30, 70]
            },
            "reason": "技术分析常用指标"
        })
        
        # MACD指标
        recommendations.append({
            "chart_type": "macd",
            "title": "MACD指标",
            "description": "移动平均收敛发散指标",
            "priority": 5,
            "config": {
                "chart_library": "echarts",
                "features": ["signal_line", "histogram"],
                "colors": {"positive": "#ef5350", "negative": "#26a69a"}
            },
            "reason": "技术分析核心指标"
        })
        
        # 如果报告中提到KDJ，推荐KDJ图
        if self._mentions_indicator(analysis_report, "KDJ"):
            recommendations.append({
                "chart_type": "kdj",
                "title": "KDJ指标",
                "description": "随机指标",
                "priority": 6,
                "config": {
                    "chart_library": "echarts",
                    "features": ["three_lines"],
                    "parameters": {"k": 9, "d": 3, "j": 3}
                },
                "reason": "分析报告中提到KDJ指标"
            })
        
        return recommendations
    
    def _recommend_market_charts(self, analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """推荐市场概览图表"""
        recommendations = []
        
        # 热力图
        recommendations.append({
            "chart_type": "heatmap",
            "title": "板块热力图",
            "description": "显示各板块涨跌情况",
            "priority": 4,
            "config": {
                "chart_library": "d3",
                "features": ["sector_classification", "color_gradient"],
                "color_scheme": "RdYlGn"
            },
            "reason": "市场概览分析"
        })
        
        # 散点图 - 风险收益
        recommendations.append({
            "chart_type": "scatter",
            "title": "风险收益散点图",
            "description": "显示风险与收益关系",
            "priority": 4,
            "config": {
                "chart_library": "plotly",
                "features": ["interactive_hover", "zoom"],
                "axes": {"x": "risk", "y": "return"}
            },
            "reason": "风险收益分析"
        })
        
        return recommendations
    
    def _analyze_content_for_charts(self, analysis_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """基于分析内容推荐图表"""
        recommendations = []
        
        try:
            # 分析报告文本
            report_text = ""
            if isinstance(analysis_report, dict):
                if "full_analysis" in analysis_report:
                    report_text = analysis_report["full_analysis"]
                elif "llm_analysis" in analysis_report:
                    llm_analysis = analysis_report["llm_analysis"]
                    if isinstance(llm_analysis, dict) and "full_analysis" in llm_analysis:
                        report_text = llm_analysis["full_analysis"]
            
            if not report_text:
                return recommendations
            
            # 关键词匹配推荐
            keywords_charts = {
                "支撑": {
                    "chart_type": "support_resistance",
                    "title": "支撑阻力位图",
                    "description": "显示关键支撑阻力位",
                    "priority": 6
                },
                "突破": {
                    "chart_type": "breakout",
                    "title": "突破分析图",
                    "description": "显示突破点和突破方向",
                    "priority": 7
                },
                "成交量": {
                    "chart_type": "volume_profile",
                    "title": "成交量分布图",
                    "description": "显示不同价位的成交量分布",
                    "priority": 5
                },
                "波动": {
                    "chart_type": "volatility",
                    "title": "波动率图",
                    "description": "显示价格波动率变化",
                    "priority": 4
                }
            }
            
            for keyword, chart_info in keywords_charts.items():
                if keyword in report_text:
                    recommendations.append({
                        **chart_info,
                        "config": {
                            "chart_library": "echarts",
                            "features": ["interactive"]
                        },
                        "reason": f"分析报告中提到'{keyword}'"
                    })
            
        except Exception as e:
            self.logger.error(f"Error analyzing content for charts: {e}")
        
        return recommendations
    
    def _prioritize_recommendations(self, recommendations: List[Dict[str, Any]], 
                                  user_preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """优先级排序和去重"""
        try:
            # 去重
            seen = set()
            unique_recommendations = []
            
            for rec in recommendations:
                key = rec.get("chart_type", "unknown")
                if key not in seen:
                    seen.add(key)
                    unique_recommendations.append(rec)
            
            # 基于用户偏好调整优先级
            preferred_types = user_preferences.get("preferred_chart_types", [])
            for rec in unique_recommendations:
                if rec["chart_type"] in preferred_types:
                    rec["priority"] += 2
            
            # 按优先级排序
            unique_recommendations.sort(key=lambda x: x.get("priority", 0), reverse=True)
            
            return unique_recommendations
            
        except Exception as e:
            self.logger.error(f"Error prioritizing recommendations: {e}")
            return recommendations
    
    async def _recommend_dashboard_layout(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """推荐仪表板布局"""
        try:
            chart_list = input_data.get("chart_list", [])
            screen_size = input_data.get("screen_size", "desktop")
            
            # 基于屏幕尺寸推荐布局
            if screen_size == "mobile":
                layout = self._mobile_layout(chart_list)
            elif screen_size == "tablet":
                layout = self._tablet_layout(chart_list)
            else:
                layout = self._desktop_layout(chart_list)
            
            return {
                "layout": layout,
                "screen_size": screen_size,
                "total_charts": len(chart_list),
                "layout_type": "responsive_grid"
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _desktop_layout(self, chart_list: List[Dict]) -> Dict[str, Any]:
        """桌面端布局"""
        return {
            "grid": {
                "columns": 12,
                "rows": "auto",
                "gap": "16px"
            },
            "areas": [
                {"name": "main_chart", "span": {"col": 8, "row": 4}, "priority": 1},
                {"name": "indicators", "span": {"col": 4, "row": 4}, "priority": 2},
                {"name": "volume", "span": {"col": 8, "row": 2}, "priority": 3},
                {"name": "news", "span": {"col": 4, "row": 2}, "priority": 4}
            ]
        }
    
    def _has_trend_analysis(self, analysis_report: Dict[str, Any]) -> bool:
        """检查是否有趋势分析"""
        try:
            report_text = str(analysis_report).lower()
            trend_keywords = ["趋势", "trend", "上涨", "下跌", "横盘"]
            return any(keyword in report_text for keyword in trend_keywords)
        except:
            return False
    
    def _has_money_flow_analysis(self, analysis_report: Dict[str, Any]) -> bool:
        """检查是否有资金流向分析"""
        try:
            report_text = str(analysis_report).lower()
            flow_keywords = ["资金流", "主力", "机构", "散户", "流入", "流出"]
            return any(keyword in report_text for keyword in flow_keywords)
        except:
            return False
    
    def _mentions_indicator(self, analysis_report: Dict[str, Any], indicator: str) -> bool:
        """检查是否提到特定指标"""
        try:
            report_text = str(analysis_report).lower()
            return indicator.lower() in report_text
        except:
            return False
    
    def _load_chart_templates(self) -> Dict[str, Any]:
        """加载图表模板"""
        return {
            "candlestick": {
                "echarts": "candlestick_template.json",
                "plotly": "candlestick_plotly.json"
            },
            "line": {
                "echarts": "line_template.json",
                "plotly": "line_plotly.json"
            }
        }
    
    def _load_recommendation_rules(self) -> Dict[str, Any]:
        """加载推荐规则"""
        return {
            "price_data": ["candlestick", "line", "area"],
            "volume_data": ["bar", "area"],
            "technical_indicators": ["line", "bar", "area"],
            "market_overview": ["heatmap", "treemap", "scatter"]
        }
    
    async def cleanup(self) -> bool:
        """清理资源"""
        try:
            self.status = "stopped"
            return True
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return False