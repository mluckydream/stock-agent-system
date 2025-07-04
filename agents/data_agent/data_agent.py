"""
数据收集Agent
负责从各种数据源获取A股实时行情数据
"""
import asyncio
from typing import Dict, Any, List
import tushare as ts
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import logging

from ..base_agent import BaseAgent, AgentResult

class DataAgent(BaseAgent):
    """数据收集Agent"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("DataAgent", config)
        self.tushare_token = config.get("tushare_token")
        self.update_interval = config.get("update_interval", 30)  # 秒
        self.symbols = config.get("symbols", [])  # 关注的股票代码
        self.running = False
        
    async def initialize(self) -> bool:
        """初始化数据源连接"""
        try:
            # 初始化tushare
            if self.tushare_token:
                ts.set_token(self.tushare_token)
                self.ts_pro = ts.pro_api()
                self.logger.info("Tushare initialized successfully")
            
            # 测试akshare连接
            test_data = ak.stock_zh_a_hist(symbol="000001", start_date="20240101", end_date="20240102")
            if not test_data.empty:
                self.logger.info("AkShare initialized successfully")
            
            self.status = "ready"
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize data sources: {e}")
            self.status = "error"
            return False
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理数据请求"""
        start_time = datetime.now()
        task_id = input_data.get("task_id", f"data_{int(start_time.timestamp())}")
        
        try:
            request_type = input_data.get("type", "realtime")
            
            if request_type == "realtime":
                result_data = await self._get_realtime_data()
            elif request_type == "historical":
                result_data = await self._get_historical_data(input_data)
            elif request_type == "market_overview":
                result_data = await self._get_market_overview()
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
            self.logger.error(f"Error processing data request: {e}")
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="error",
                data={},
                timestamp=datetime.now(),
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _get_realtime_data(self) -> Dict[str, Any]:
        """获取实时行情数据"""
        realtime_data = {}
        
        # 获取主要指数实时数据
        indices = ["000001", "399001", "399006"]  # 上证、深证、创业板
        for index in indices:
            try:
                data = ak.stock_zh_index_spot_em()
                realtime_data[f"index_{index}"] = data[data['代码'] == index].to_dict('records')[0] if not data.empty else {}
            except Exception as e:
                self.logger.warning(f"Failed to get index {index} data: {e}")
        
        # 获取个股实时数据
        if self.symbols:
            for symbol in self.symbols:
                try:
                    data = ak.stock_zh_a_spot_em()
                    stock_data = data[data['代码'] == symbol]
                    if not stock_data.empty:
                        realtime_data[f"stock_{symbol}"] = stock_data.to_dict('records')[0]
                except Exception as e:
                    self.logger.warning(f"Failed to get stock {symbol} data: {e}")
        
        # 获取市场概况
        try:
            market_data = ak.stock_zh_a_spot_em()
            realtime_data["market_stats"] = {
                "total_stocks": len(market_data),
                "rising_stocks": len(market_data[market_data['涨跌幅'] > 0]),
                "falling_stocks": len(market_data[market_data['涨跌幅'] < 0]),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.warning(f"Failed to get market stats: {e}")
        
        return realtime_data
    
    async def _get_historical_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """获取历史数据"""
        symbol = input_data.get("symbol", "000001")
        start_date = input_data.get("start_date", "20240101")
        end_date = input_data.get("end_date", datetime.now().strftime("%Y%m%d"))
        
        try:
            # 使用akshare获取历史数据
            hist_data = ak.stock_zh_a_hist(symbol=symbol, start_date=start_date, end_date=end_date)
            
            return {
                "symbol": symbol,
                "data": hist_data.to_dict('records'),
                "start_date": start_date,
                "end_date": end_date,
                "total_records": len(hist_data)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get historical data for {symbol}: {e}")
            return {"error": str(e)}
    
    async def _get_market_overview(self) -> Dict[str, Any]:
        """获取市场概况"""
        try:
            # 获取A股市场概况
            market_data = ak.stock_zh_a_spot_em()
            
            # 计算市场统计
            total_stocks = len(market_data)
            rising_stocks = len(market_data[market_data['涨跌幅'] > 0])
            falling_stocks = len(market_data[market_data['涨跌幅'] < 0])
            
            # 获取涨幅榜
            top_gainers = market_data.nlargest(10, '涨跌幅')[['代码', '名称', '涨跌幅', '现价']].to_dict('records')
            
            # 获取跌幅榜
            top_losers = market_data.nsmallest(10, '涨跌幅')[['代码', '名称', '涨跌幅', '现价']].to_dict('records')
            
            # 获取成交量榜
            top_volume = market_data.nlargest(10, '成交量')[['代码', '名称', '成交量', '现价']].to_dict('records')
            
            return {
                "market_stats": {
                    "total_stocks": total_stocks,
                    "rising_stocks": rising_stocks,
                    "falling_stocks": falling_stocks,
                    "flat_stocks": total_stocks - rising_stocks - falling_stocks,
                    "rising_ratio": rising_stocks / total_stocks * 100,
                    "falling_ratio": falling_stocks / total_stocks * 100
                },
                "top_gainers": top_gainers,
                "top_losers": top_losers,
                "top_volume": top_volume,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get market overview: {e}")
            return {"error": str(e)}
    
    async def start_realtime_monitoring(self):
        """启动实时监控"""
        self.running = True
        self.logger.info("Starting realtime monitoring...")
        
        while self.running:
            try:
                # 获取实时数据
                realtime_data = await self._get_realtime_data()
                
                # 更新内存
                self.update_memory("last_realtime_data", realtime_data)
                
                # 发送数据到其他Agent
                await self.send_message(
                    receiver="TechAgent",
                    message_type="realtime_data",
                    content=realtime_data,
                    priority=3
                )
                
                await asyncio.sleep(self.update_interval)
                
            except Exception as e:
                self.logger.error(f"Error in realtime monitoring: {e}")
                await asyncio.sleep(60)  # 错误时等待更长时间
    
    async def stop_realtime_monitoring(self):
        """停止实时监控"""
        self.running = False
        self.logger.info("Stopping realtime monitoring...")
    
    async def cleanup(self) -> bool:
        """清理资源"""
        try:
            await self.stop_realtime_monitoring()
            self.status = "stopped"
            return True
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return False