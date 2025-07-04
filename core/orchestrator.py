"""
Agent编排器
负责协调各个Agent的工作流程和数据流转
"""
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import json

from agents.base_agent import BaseAgent, AgentMessage, AgentResult
from agents.data_agent.data_agent import DataAgent
from agents.tech_agent.tech_agent import TechAgent
from agents.analyst_agent.analyst_agent import AnalystAgent
from agents.viz_agent.viz_agent import VizAgent

class AgentOrchestrator:
    """Agent编排器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.agents: Dict[str, BaseAgent] = {}
        self.message_queue = asyncio.Queue()
        self.workflow_state = {}
        self.logger = logging.getLogger("orchestrator")
        self.running = False
        
    async def initialize(self) -> bool:
        """初始化编排器和所有Agent"""
        try:
            self.logger.info("Initializing Agent Orchestrator...")
            
            # 初始化各个Agent
            agent_configs = self.config.get("agents", {})
            
            # 数据收集Agent
            if "data_agent" in agent_configs:
                self.agents["DataAgent"] = DataAgent(agent_configs["data_agent"])
                await self.agents["DataAgent"].initialize()
            
            # 技术分析Agent
            if "tech_agent" in agent_configs:
                self.agents["TechAgent"] = TechAgent(agent_configs["tech_agent"])
                await self.agents["TechAgent"].initialize()
            
            # LLM分析师Agent
            if "analyst_agent" in agent_configs:
                self.agents["AnalystAgent"] = AnalystAgent(agent_configs["analyst_agent"])
                await self.agents["AnalystAgent"].initialize()
            
            # 可视化推荐Agent
            if "viz_agent" in agent_configs:
                self.agents["VizAgent"] = VizAgent(agent_configs["viz_agent"])
                await self.agents["VizAgent"].initialize()
            
            self.logger.info(f"Initialized {len(self.agents)} agents")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize orchestrator: {e}")
            return False
    
    async def start_analysis_workflow(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """启动分析工作流"""
        try:
            workflow_id = request.get("workflow_id", f"workflow_{int(datetime.now().timestamp())}")
            analysis_type = request.get("analysis_type", "comprehensive")
            symbol = request.get("symbol", "000001")
            
            self.logger.info(f"Starting analysis workflow {workflow_id} for {symbol}")
            
            # 初始化工作流状态
            self.workflow_state[workflow_id] = {
                "status": "running",
                "start_time": datetime.now(),
                "symbol": symbol,
                "analysis_type": analysis_type,
                "results": {}
            }
            
            # 执行分析流程
            if analysis_type == "comprehensive":
                results = await self._comprehensive_analysis_flow(workflow_id, symbol, request)
            elif analysis_type == "realtime":
                results = await self._realtime_analysis_flow(workflow_id, symbol, request)
            elif analysis_type == "market_overview":
                results = await self._market_overview_flow(workflow_id, request)
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
            
            # 更新工作流状态
            self.workflow_state[workflow_id]["status"] = "completed"
            self.workflow_state[workflow_id]["end_time"] = datetime.now()
            self.workflow_state[workflow_id]["results"] = results
            
            return {
                "workflow_id": workflow_id,
                "status": "completed",
                "results": results,
                "execution_time": (self.workflow_state[workflow_id]["end_time"] - 
                                 self.workflow_state[workflow_id]["start_time"]).total_seconds()
            }
            
        except Exception as e:
            self.logger.error(f"Error in analysis workflow: {e}")
            if workflow_id in self.workflow_state:
                self.workflow_state[workflow_id]["status"] = "error"
                self.workflow_state[workflow_id]["error"] = str(e)
            
            return {
                "workflow_id": workflow_id,
                "status": "error",
                "error": str(e)
            }
    
    async def _comprehensive_analysis_flow(self, workflow_id: str, symbol: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """综合分析流程"""
        results = {}
        
        try:
            # 步骤1: 获取数据
            self.logger.info(f"Step 1: Fetching data for {symbol}")
            data_result = await self._get_stock_data(symbol, request)
            results["data"] = data_result
            
            # 步骤2: 技术分析
            self.logger.info(f"Step 2: Technical analysis for {symbol}")
            tech_result = await self._perform_technical_analysis(symbol, data_result)
            results["technical_analysis"] = tech_result
            
            # 步骤3: LLM综合分析
            self.logger.info(f"Step 3: LLM analysis for {symbol}")
            llm_result = await self._perform_llm_analysis(symbol, data_result, tech_result)
            results["llm_analysis"] = llm_result
            
            # 步骤4: 可视化推荐
            self.logger.info(f"Step 4: Visualization recommendations for {symbol}")
            viz_result = await self._get_visualization_recommendations(symbol, llm_result, tech_result)
            results["visualization"] = viz_result
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive analysis flow: {e}")
            results["error"] = str(e)
            return results
    
    async def _realtime_analysis_flow(self, workflow_id: str, symbol: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """实时分析流程"""
        results = {}
        
        try:
            # 获取实时数据
            if "DataAgent" in self.agents:
                data_task = {
                    "task_id": f"{workflow_id}_data",
                    "type": "realtime",
                    "symbol": symbol
                }
                data_result = await self.agents["DataAgent"].process(data_task)
                results["realtime_data"] = data_result.data
            
            # 快速技术分析
            if "TechAgent" in self.agents and "realtime_data" in results:
                tech_task = {
                    "task_id": f"{workflow_id}_tech",
                    "type": "signals",
                    "symbol": symbol,
                    "data": results["realtime_data"]
                }
                tech_result = await self.agents["TechAgent"].process(tech_task)
                results["signals"] = tech_result.data
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in realtime analysis flow: {e}")
            results["error"] = str(e)
            return results
    
    async def _market_overview_flow(self, workflow_id: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """市场概览流程"""
        results = {}
        
        try:
            # 获取市场数据
            if "DataAgent" in self.agents:
                market_task = {
                    "task_id": f"{workflow_id}_market",
                    "type": "market_overview"
                }
                market_result = await self.agents["DataAgent"].process(market_task)
                results["market_data"] = market_result.data
            
            # 市场前景分析
            if "AnalystAgent" in self.agents and "market_data" in results:
                analyst_task = {
                    "task_id": f"{workflow_id}_outlook",
                    "type": "market_outlook",
                    "market_data": results["market_data"]
                }
                analyst_result = await self.agents["AnalystAgent"].process(analyst_task)
                results["market_outlook"] = analyst_result.data
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in market overview flow: {e}")
            results["error"] = str(e)
            return results
    
    async def _get_stock_data(self, symbol: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """获取股票数据"""
        if "DataAgent" not in self.agents:
            return {"error": "DataAgent not available"}
        
        # 获取历史数据
        historical_task = {
            "task_id": f"data_{symbol}_{int(datetime.now().timestamp())}",
            "type": "historical",
            "symbol": symbol,
            "start_date": request.get("start_date", "20240101"),
            "end_date": request.get("end_date", datetime.now().strftime("%Y%m%d"))
        }
        
        result = await self.agents["DataAgent"].process(historical_task)
        return result.data if result.status == "success" else {"error": result.error_message}
    
    async def _perform_technical_analysis(self, symbol: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """执行技术分析"""
        if "TechAgent" not in self.agents:
            return {"error": "TechAgent not available"}
        
        tech_task = {
            "task_id": f"tech_{symbol}_{int(datetime.now().timestamp())}",
            "type": "full_analysis",
            "symbol": symbol,
            "data": data
        }
        
        result = await self.agents["TechAgent"].process(tech_task)
        return result.data if result.status == "success" else {"error": result.error_message}
    
    async def _perform_llm_analysis(self, symbol: str, data: Dict[str, Any], tech_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """执行LLM分析"""
        if "AnalystAgent" not in self.agents:
            return {"error": "AnalystAgent not available"}
        
        analyst_task = {
            "task_id": f"analyst_{symbol}_{int(datetime.now().timestamp())}",
            "type": "comprehensive_analysis",
            "symbol": symbol,
            "market_data": data,
            "technical_analysis": tech_analysis
        }
        
        result = await self.agents["AnalystAgent"].process(analyst_task)
        return result.data if result.status == "success" else {"error": result.error_message}
    
    async def _get_visualization_recommendations(self, symbol: str, llm_analysis: Dict[str, Any], 
                                               tech_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """获取可视化推荐"""
        if "VizAgent" not in self.agents:
            return {"error": "VizAgent not available"}
        
        viz_task = {
            "task_id": f"viz_{symbol}_{int(datetime.now().timestamp())}",
            "type": "chart_recommendation",
            "analysis_report": llm_analysis,
            "data_types": ["price_data", "volume_data", "technical_indicators"]
        }
        
        result = await self.agents["VizAgent"].process(viz_task)
        return result.data if result.status == "success" else {"error": result.error_message}
    
    async def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """获取工作流状态"""
        if workflow_id not in self.workflow_state:
            return {"error": "Workflow not found"}
        
        return self.workflow_state[workflow_id]
    
    async def list_active_workflows(self) -> List[Dict[str, Any]]:
        """列出活跃的工作流"""
        active_workflows = []
        for workflow_id, state in self.workflow_state.items():
            if state["status"] == "running":
                active_workflows.append({
                    "workflow_id": workflow_id,
                    "symbol": state.get("symbol"),
                    "analysis_type": state.get("analysis_type"),
                    "start_time": state.get("start_time").isoformat() if state.get("start_time") else None
                })
        return active_workflows
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        health_status = {
            "orchestrator": "healthy",
            "agents": {},
            "active_workflows": len([w for w in self.workflow_state.values() if w["status"] == "running"]),
            "total_workflows": len(self.workflow_state)
        }
        
        # 检查各Agent健康状态
        for agent_name, agent in self.agents.items():
            try:
                agent_health = await agent.health_check()
                health_status["agents"][agent_name] = agent_health
            except Exception as e:
                health_status["agents"][agent_name] = {"status": "error", "error": str(e)}
        
        return health_status
    
    async def cleanup(self) -> bool:
        """清理资源"""
        try:
            self.logger.info("Cleaning up orchestrator...")
            
            # 清理所有Agent
            for agent_name, agent in self.agents.items():
                try:
                    await agent.cleanup()
                    self.logger.info(f"Cleaned up {agent_name}")
                except Exception as e:
                    self.logger.error(f"Error cleaning up {agent_name}: {e}")
            
            # 清理工作流状态
            self.workflow_state.clear()
            
            self.logger.info("Orchestrator cleanup completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error during orchestrator cleanup: {e}")
            return False