"""
配置管理模块
"""
import os
from typing import Dict, Any
from pydantic import BaseSettings
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    app_name: str = "Stock Agent System"
    debug: bool = True
    
    # API配置
    api_host: str = "0.0.0.0"
    api_port: int = 8001
    
    # 数据源配置
    tushare_token: str = os.getenv("TUSHARE_TOKEN", "")
    
    # LLM配置
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    llm_provider: str = "openai"  # openai, anthropic, local
    llm_model: str = "gpt-4"
    
    # 数据库配置
    mongodb_url: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # 日志配置
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/stock_agent.log")
    
    # WebSocket配置
    websocket_port: int = int(os.getenv("WEBSOCKET_PORT", "8002"))
    
    class Config:
        env_file = ".env"

def get_agent_config() -> Dict[str, Any]:
    """获取Agent配置"""
    settings = Settings()
    
    return {
        "agents": {
            "data_agent": {
                "tushare_token": settings.tushare_token,
                "update_interval": 30,
                "symbols": ["000001", "000002", "399001"]  # 示例股票代码
            },
            "tech_agent": {
                "indicators": ["MA", "MACD", "RSI", "KDJ", "BOLL"],
                "cache_size": 1000
            },
            "analyst_agent": {
                "llm_provider": settings.llm_provider,
                "model_name": settings.llm_model,
                "api_key": settings.openai_api_key if settings.llm_provider == "openai" else settings.anthropic_api_key,
                "max_tokens": 2000,
                "temperature": 0.3
            },
            "viz_agent": {
                "default_chart_library": "echarts",
                "max_recommendations": 10
            }
        },
        "orchestrator": {
            "max_concurrent_workflows": 10,
            "workflow_timeout": 300  # 5分钟
        },
        "database": {
            "mongodb_url": settings.mongodb_url,
            "redis_url": settings.redis_url
        },
        "logging": {
            "level": settings.log_level,
            "file": settings.log_file
        }
    }