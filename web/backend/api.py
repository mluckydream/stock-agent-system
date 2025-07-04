"""
FastAPI后端服务
提供RESTful API和WebSocket接口
"""
from fastapi import FastAPI, WebSocket, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import asyncio
import json
import logging
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent.parent.parent))

from core.orchestrator import AgentOrchestrator
from config.config import get_agent_config

# 创建FastAPI应用
app = FastAPI(title="Stock Agent System API", version="1.0.0")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
orchestrator: Optional[AgentOrchestrator] = None
websocket_connections: List[WebSocket] = []

# 请求模型
class AnalysisRequest(BaseModel):
    symbol: str
    analysis_type: str = "comprehensive"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class AlertRuleRequest(BaseModel):
    symbol: str
    alert_type: str
    condition: Dict[str, Any]
    priority: int = 2
    enabled: bool = True

# 响应模型
class ApiResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: str

# 启动和关闭事件
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    global orchestrator
    
    try:
        # 配置日志
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        
        # 初始化编排器
        config = get_agent_config()
        orchestrator = AgentOrchestrator(config)
        
        if await orchestrator.initialize():
            logger.info("Agent Orchestrator initialized successfully")
        else:
            logger.error("Failed to initialize Agent Orchestrator")
            
    except Exception as e:
        logging.error(f"Error during startup: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时清理资源"""
    global orchestrator
    
    if orchestrator:
        await orchestrator.cleanup()
        logging.info("Agent Orchestrator cleaned up")

# API路由
@app.get("/")
async def root():
    """根路径"""
    return {"message": "Stock Agent System API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """健康检查"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        health_status = await orchestrator.health_check()
        return ApiResponse(
            success=True,
            data=health_status,
            timestamp=health_status.get("timestamp", "")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analysis/start")
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """启动股票分析"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        # 构建分析请求
        analysis_request = {
            "symbol": request.symbol,
            "analysis_type": request.analysis_type,
            "start_date": request.start_date,
            "end_date": request.end_date
        }
        
        if request.parameters:
            analysis_request.update(request.parameters)
        
        # 启动分析工作流
        result = await orchestrator.start_analysis_workflow(analysis_request)
        
        return ApiResponse(
            success=True,
            data=result,
            timestamp=result.get("timestamp", "")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analysis/status/{workflow_id}")
async def get_analysis_status(workflow_id: str):
    """获取分析状态"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        status = await orchestrator.get_workflow_status(workflow_id)
        
        if "error" in status:
            raise HTTPException(status_code=404, detail=status["error"])
        
        return ApiResponse(
            success=True,
            data=status,
            timestamp=status.get("end_time", status.get("start_time", ""))
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analysis/workflows")
async def list_workflows():
    """列出活跃的工作流"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        workflows = await orchestrator.list_active_workflows()
        
        return ApiResponse(
            success=True,
            data={"workflows": workflows, "count": len(workflows)},
            timestamp=""
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/data/realtime/{symbol}")
async def get_realtime_data(symbol: str):
    """获取实时数据"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "DataAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="DataAgent not available")
        
        data_task = {
            "task_id": f"realtime_{symbol}",
            "type": "realtime",
            "symbol": symbol
        }
        
        result = await orchestrator.agents["DataAgent"].process(data_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market/overview")
async def get_market_overview():
    """获取市场概览"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "DataAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="DataAgent not available")
        
        market_task = {
            "task_id": "market_overview",
            "type": "market_overview"
        }
        
        result = await orchestrator.agents["DataAgent"].process(market_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/news/latest")
async def get_latest_news(keywords: Optional[List[str]] = None):
    """获取最新新闻"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "NewsAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="NewsAgent not available")
        
        news_task = {
            "task_id": "latest_news",
            "type": "fetch_news",
            "keywords": keywords or []
        }
        
        result = await orchestrator.agents["NewsAgent"].process(news_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/alerts/rules")
async def add_alert_rule(request: AlertRuleRequest):
    """添加提醒规则"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "AlertAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="AlertAgent not available")
        
        alert_task = {
            "task_id": "add_alert_rule",
            "type": "add_rule",
            "rule": {
                "symbol": request.symbol,
                "alert_type": request.alert_type,
                "condition": request.condition,
                "priority": request.priority,
                "enabled": request.enabled
            }
        }
        
        result = await orchestrator.agents["AlertAgent"].process(alert_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/alerts/history")
async def get_alert_history(symbol: Optional[str] = None, limit: int = 50):
    """获取提醒历史"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "AlertAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="AlertAgent not available")
        
        alert_task = {
            "task_id": "get_alert_history",
            "type": "get_alerts",
            "symbol": symbol,
            "limit": limit
        }
        
        result = await orchestrator.agents["AlertAgent"].process(alert_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/visualization/recommend")
async def get_visualization_recommendations(analysis_report: Dict[str, Any], data_types: List[str]):
    """获取可视化推荐"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    try:
        if "VizAgent" not in orchestrator.agents:
            raise HTTPException(status_code=503, detail="VizAgent not available")
        
        viz_task = {
            "task_id": "viz_recommendation",
            "type": "chart_recommendation",
            "analysis_report": analysis_report,
            "data_types": data_types
        }
        
        result = await orchestrator.agents["VizAgent"].process(viz_task)
        
        return ApiResponse(
            success=result.status == "success",
            data=result.data,
            error=result.error_message if result.status != "success" else None,
            timestamp=result.timestamp.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket端点
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接处理"""
    await websocket.accept()
    websocket_connections.append(websocket)
    
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # 处理不同类型的消息
            if message.get("type") == "subscribe_realtime":
                # 订阅实时数据
                symbol = message.get("symbol")
                await handle_realtime_subscription(websocket, symbol)
                
            elif message.get("type") == "subscribe_alerts":
                # 订阅提醒通知
                await handle_alert_subscription(websocket)
                
            elif message.get("type") == "ping":
                # 心跳检测
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
    finally:
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)

async def handle_realtime_subscription(websocket: WebSocket, symbol: str):
    """处理实时数据订阅"""
    try:
        if not orchestrator or "DataAgent" not in orchestrator.agents:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "DataAgent not available"
            }))
            return
        
        # 获取实时数据
        data_task = {
            "task_id": f"ws_realtime_{symbol}",
            "type": "realtime",
            "symbol": symbol
        }
        
        result = await orchestrator.agents["DataAgent"].process(data_task)
        
        # 发送数据到客户端
        await websocket.send_text(json.dumps({
            "type": "realtime_data",
            "symbol": symbol,
            "data": result.data,
            "timestamp": result.timestamp.isoformat()
        }))
        
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": str(e)
        }))

async def handle_alert_subscription(websocket: WebSocket):
    """处理提醒订阅"""
    try:
        await websocket.send_text(json.dumps({
            "type": "alert_subscription",
            "message": "已订阅提醒通知"
        }))
    except Exception as e:
        logging.error(f"Error in alert subscription: {e}")

async def broadcast_to_websockets(message: Dict[str, Any]):
    """广播消息到所有WebSocket连接"""
    if not websocket_connections:
        return
    
    message_text = json.dumps(message)
    
    # 发送到所有连接的客户端
    disconnected = []
    for websocket in websocket_connections:
        try:
            await websocket.send_text(message_text)
        except:
            disconnected.append(websocket)
    
    # 移除断开的连接
    for websocket in disconnected:
        websocket_connections.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)