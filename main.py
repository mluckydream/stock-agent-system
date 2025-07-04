"""
股票分析Agent系统主程序
"""
import asyncio
import logging
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from core.orchestrator import AgentOrchestrator
from config.config import get_agent_config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """主程序"""
    logger.info("Starting Stock Agent System...")
    
    try:
        # 获取配置
        config = get_agent_config()
        
        # 初始化编排器
        orchestrator = AgentOrchestrator(config)
        
        # 初始化所有Agent
        if not await orchestrator.initialize():
            logger.error("Failed to initialize orchestrator")
            return
        
        # 健康检查
        health = await orchestrator.health_check()
        logger.info(f"System health: {health}")
        
        # 示例: 运行综合分析
        logger.info("Running example comprehensive analysis...")
        
        request = {
            "workflow_id": "example_analysis",
            "analysis_type": "comprehensive",
            "symbol": "000001",
            "start_date": "20240101",
            "end_date": "20241201"
        }
        
        result = await orchestrator.start_analysis_workflow(request)
        logger.info(f"Analysis result: {result}")
        
        # 清理资源
        await orchestrator.cleanup()
        logger.info("Stock Agent System stopped")
        
    except Exception as e:
        logger.error(f"Error in main program: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())