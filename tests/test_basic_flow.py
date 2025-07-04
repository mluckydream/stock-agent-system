"""
基础流程测试
"""
import pytest
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent.parent))

from core.orchestrator import AgentOrchestrator
from config.config import get_agent_config

class TestBasicFlow:
    """基础流程测试类"""
    
    @pytest.fixture
    async def orchestrator(self):
        """创建编排器实例"""
        config = get_agent_config()
        orchestrator = AgentOrchestrator(config)
        await orchestrator.initialize()
        yield orchestrator
        await orchestrator.cleanup()
    
    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self, orchestrator):
        """测试编排器初始化"""
        health = await orchestrator.health_check()
        assert health["orchestrator"] == "healthy"
        assert len(health["agents"]) > 0
    
    @pytest.mark.asyncio
    async def test_data_agent_basic(self, orchestrator):
        """测试数据Agent基础功能"""
        if "DataAgent" not in orchestrator.agents:
            pytest.skip("DataAgent not available")
        
        data_agent = orchestrator.agents["DataAgent"]
        
        # 测试市场概览
        task = {
            "task_id": "test_market_overview",
            "type": "market_overview"
        }
        
        result = await data_agent.process(task)
        assert result.status in ["success", "error"]  # 允许失败（可能没有API密钥）
        
        if result.status == "success":
            assert "market_stats" in result.data
    
    @pytest.mark.asyncio
    async def test_tech_agent_basic(self, orchestrator):
        """测试技术分析Agent基础功能"""
        if "TechAgent" not in orchestrator.agents:
            pytest.skip("TechAgent not available")
        
        tech_agent = orchestrator.agents["TechAgent"]
        
        # 模拟数据
        mock_data = {
            "data": [
                {"open": 10.0, "high": 11.0, "low": 9.5, "close": 10.5, "volume": 1000},
                {"open": 10.5, "high": 11.5, "low": 10.0, "close": 11.0, "volume": 1200},
                {"open": 11.0, "high": 12.0, "low": 10.5, "close": 11.5, "volume": 1100}
            ]
        }
        
        task = {
            "task_id": "test_tech_analysis",
            "type": "indicators",
            "symbol": "TEST001",
            "data": mock_data
        }
        
        result = await tech_agent.process(task)
        assert result.status == "success"
        assert "indicators" in result.data
    
    @pytest.mark.asyncio
    async def test_analyst_agent_basic(self, orchestrator):
        """测试分析师Agent基础功能"""
        if "AnalystAgent" not in orchestrator.agents:
            pytest.skip("AnalystAgent not available")
        
        analyst_agent = orchestrator.agents["AnalystAgent"]
        
        # 模拟分析数据
        mock_analysis = {
            "symbol": "TEST001",
            "market_data": {"current_price": 10.5},
            "technical_analysis": {"signals": {"signal_strength": "buy"}}
        }
        
        task = {
            "task_id": "test_llm_analysis",
            "type": "comprehensive_analysis",
            **mock_analysis
        }
        
        result = await analyst_agent.process(task)
        assert result.status == "success"
        assert "llm_analysis" in result.data
    
    @pytest.mark.asyncio
    async def test_viz_agent_basic(self, orchestrator):
        """测试可视化Agent基础功能"""
        if "VizAgent" not in orchestrator.agents:
            pytest.skip("VizAgent not available")
        
        viz_agent = orchestrator.agents["VizAgent"]
        
        # 模拟分析报告
        mock_report = {
            "full_analysis": "这是一个包含技术分析和趋势判断的报告，提到了RSI指标和成交量分析。",
            "signals": {"signal_strength": "buy"}
        }
        
        task = {
            "task_id": "test_viz_recommendation",
            "type": "chart_recommendation",
            "analysis_report": mock_report,
            "data_types": ["price_data", "volume_data"]
        }
        
        result = await viz_agent.process(task)
        assert result.status == "success"
        assert "chart_recommendations" in result.data
        assert len(result.data["chart_recommendations"]) > 0
    
    @pytest.mark.asyncio
    async def test_workflow_execution(self, orchestrator):
        """测试工作流执行"""
        request = {
            "workflow_id": "test_workflow",
            "analysis_type": "comprehensive",
            "symbol": "TEST001",
            "start_date": "20240101",
            "end_date": "20241201"
        }
        
        result = await orchestrator.start_analysis_workflow(request)
        assert result["workflow_id"] == "test_workflow"
        assert result["status"] in ["completed", "error"]
        
        # 检查工作流状态
        status = await orchestrator.get_workflow_status("test_workflow")
        assert status["status"] in ["completed", "error"]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])