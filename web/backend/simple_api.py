"""
简化的FastAPI后端服务
仅包含基本的API和WebSocket功能，跳过复杂的Agent依赖
"""
from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import asyncio
import json
import logging
from datetime import datetime

# 创建FastAPI应用
app = FastAPI(title="Stock Agent System API - Simplified", version="1.0.0")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
websocket_connections: List[WebSocket] = []

# 请求模型
class NewsRequest(BaseModel):
    keywords: Optional[List[str]] = None
    limit: Optional[int] = 20

# 响应模型
class ApiResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: str

@app.get("/")
async def root():
    """根路径"""
    return {"message": "Stock Agent System API - Simplified", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return ApiResponse(
        success=True,
        data={"status": "healthy", "websocket_connections": len(websocket_connections)},
        timestamp=datetime.now().isoformat()
    )

@app.post("/data/realtime/{symbol}")
async def get_realtime_data(symbol: str):
    """获取实时数据 - 模拟数据"""
    # 返回模拟的股票数据
    mock_data = {
        f"stock_{symbol}": {
            "最新价": 12.50 + (hash(symbol) % 100) / 100,
            "涨跌幅": (hash(symbol) % 200 - 100) / 100,
            "成交量": hash(symbol) % 1000000,
            "成交额": hash(symbol) % 10000000,
            "最高": 13.00 + (hash(symbol) % 50) / 100,
            "最低": 12.00 + (hash(symbol) % 50) / 100,
            "名称": f"股票{symbol}",
            "代码": symbol
        }
    }
    
    return ApiResponse(
        success=True,
        data=mock_data,
        timestamp=datetime.now().isoformat()
    )

@app.get("/market/overview")
async def get_market_overview():
    """获取市场概览 - 模拟数据"""
    mock_data = {
        "market_stats": {
            "total_stocks": 4800,
            "rising_stocks": 2400,
            "falling_stocks": 2100,
            "rising_ratio": 50.0,
            "falling_ratio": 43.75
        },
        "top_gainers": [
            {"代码": "000001", "名称": "平安银行", "现价": 12.50, "涨跌幅": 8.5, "成交量": 1000000},
            {"代码": "000002", "名称": "万科A", "现价": 15.80, "涨跌幅": 6.2, "成交量": 800000},
            {"代码": "000858", "名称": "五粮液", "现价": 180.50, "涨跌幅": 5.8, "成交量": 600000}
        ],
        "top_volume": [
            {"代码": "000001", "名称": "平安银行", "现价": 12.50, "涨跌幅": 8.5, "成交量": 5000000},
            {"代码": "000002", "名称": "万科A", "现价": 15.80, "涨跌幅": 6.2, "成交量": 4500000},
            {"代码": "600036", "名称": "招商银行", "现价": 45.20, "涨跌幅": 3.1, "成交量": 4000000}
        ]
    }
    
    return ApiResponse(
        success=True,
        data=mock_data,
        timestamp=datetime.now().isoformat()
    )

@app.post("/news/latest")
async def get_latest_news(request: Optional[dict] = None):
    """获取最新新闻 - 模拟数据"""
    keywords = request.get('keywords') if request else None
    mock_news = [
        {
            "title": "A股三大指数集体上涨，科技股表现强势",
            "content": "今日A股三大指数集体上涨，上证指数涨1.2%，深证成指涨1.5%，创业板指涨2.1%。科技股表现强势，半导体、5G概念股领涨。",
            "source": "财经新闻",
            "publish_time": datetime.now().isoformat(),
            "link": "https://example.com/news1"
        },
        {
            "title": "央行：继续实施稳健的货币政策",
            "content": "央行表示将继续实施稳健的货币政策，保持流动性合理充裕，支持实体经济发展。",
            "source": "央行新闻",
            "publish_time": datetime.now().isoformat(),
            "link": "https://example.com/news2"
        }
    ]
    
    return ApiResponse(
        success=True,
        data={"news": mock_news, "total_count": len(mock_news)},
        timestamp=datetime.now().isoformat()
    )

@app.get("/alerts/history")
async def get_alert_history(symbol: Optional[str] = None, limit: int = 50):
    """获取提醒历史 - 模拟数据"""
    mock_alerts = [
        {
            "alert_id": "1",
            "symbol": "000001",
            "title": "价格突破提醒",
            "message": "平安银行(000001)突破12.5元阻力位",
            "priority": 3,
            "created_time": datetime.now().isoformat(),
            "alert_type": "price_alert"
        },
        {
            "alert_id": "2",
            "symbol": "000002",
            "title": "成交量异常",
            "message": "万科A(000002)成交量异常放大",
            "priority": 2,
            "created_time": datetime.now().isoformat(),
            "alert_type": "technical_signal"
        }
    ]
    
    return ApiResponse(
        success=True,
        data={"alerts": mock_alerts},
        timestamp=datetime.now().isoformat()
    )

# WebSocket端点
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接处理"""
    await websocket.accept()
    websocket_connections.append(websocket)
    print(f"WebSocket connected. Total connections: {len(websocket_connections)}")
    
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message = json.loads(data)
            print(f"Received WebSocket message: {message}")
            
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
        print(f"WebSocket error: {e}")
    finally:
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)
        print(f"WebSocket disconnected. Total connections: {len(websocket_connections)}")

async def handle_realtime_subscription(websocket: WebSocket, symbol: str):
    """处理实时数据订阅"""
    try:
        # 发送模拟实时数据
        mock_data = {
            "最新价": 12.50 + (hash(symbol) % 100) / 100,
            "涨跌幅": (hash(symbol) % 200 - 100) / 100,
            "成交量": hash(symbol) % 1000000,
            "名称": f"股票{symbol}",
            "代码": symbol
        }
        
        await websocket.send_text(json.dumps({
            "type": "realtime_data",
            "symbol": symbol,
            "data": {f"stock_{symbol}": mock_data},
            "timestamp": datetime.now().isoformat()
        }))
        
        print(f"Sent realtime data for {symbol}")
        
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
        print("Alert subscription confirmed")
    except Exception as e:
        print(f"Error in alert subscription: {e}")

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

# 定期广播模拟数据
async def periodic_broadcast():
    """定期广播模拟数据"""
    while True:
        if websocket_connections:
            # 广播模拟新闻更新
            mock_news = {
                "type": "news_update",
                "news": [
                    {
                        "title": f"实时新闻更新 - {datetime.now().strftime('%H:%M:%S')}",
                        "content": "这是一条模拟的实时新闻更新",
                        "source": "实时新闻",
                        "publish_time": datetime.now().isoformat()
                    }
                ],
                "timestamp": datetime.now().isoformat()
            }
            await broadcast_to_websockets(mock_news)
            
        await asyncio.sleep(30)  # 每30秒广播一次

@app.on_event("startup")
async def startup_event():
    """应用启动时启动定期广播任务"""
    asyncio.create_task(periodic_broadcast())
    print("Simple API server started with WebSocket support")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)