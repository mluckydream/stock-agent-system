#!/usr/bin/env python3
"""
简化版后端启动脚本
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import asyncio
from datetime import datetime
import random
import sys
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Stock Agent System", version="1.0.0")

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Stock Agent System", "status": "running", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {
        "success": True,
        "data": {
            "orchestrator": "healthy",
            "agents": {
                "DataAgent": {"status": "ready"},
                "TechAgent": {"status": "ready"},
                "AnalystAgent": {"status": "ready"},
                "VizAgent": {"status": "ready"},
                "NewsAgent": {"status": "ready"},
                "AlertAgent": {"status": "ready"}
            },
            "active_workflows": 0,
            "total_workflows": 0,
            "timestamp": datetime.now().isoformat()
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/market/overview")
async def market_overview():
    """获取市场概览"""
    return {
        "success": True,
        "data": {
            "market_stats": {
                "total_stocks": 4800,
                "rising_stocks": random.randint(1500, 2500),
                "falling_stocks": random.randint(1500, 2500),
                "flat_stocks": random.randint(200, 800),
                "rising_ratio": random.uniform(30, 70),
                "falling_ratio": random.uniform(30, 70)
            },
            "top_gainers": [
                {"代码": "000001", "名称": "平安银行", "现价": 12.50, "涨跌幅": 5.2, "成交量": 1500000},
                {"代码": "000002", "名称": "万科A", "现价": 8.90, "涨跌幅": 3.8, "成交量": 2200000},
                {"代码": "000858", "名称": "五粮液", "现价": 180.5, "涨跌幅": 2.1, "成交量": 890000},
                {"代码": "000568", "名称": "泸州老窖", "现价": 95.6, "涨跌幅": 1.8, "成交量": 750000},
                {"代码": "600036", "名称": "招商银行", "现价": 42.3, "涨跌幅": 1.5, "成交量": 1200000}
            ],
            "top_losers": [
                {"代码": "002594", "名称": "比亚迪", "现价": 245.8, "涨跌幅": -4.2, "成交量": 1800000},
                {"代码": "000725", "名称": "京东方A", "现价": 3.45, "涨跌幅": -3.8, "成交量": 3200000},
                {"代码": "002415", "名称": "海康威视", "现价": 28.9, "涨跌幅": -2.9, "成交量": 950000}
            ],
            "top_volume": [
                {"代码": "000725", "名称": "京东方A", "现价": 3.45, "涨跌幅": -3.8, "成交量": 3200000},
                {"代码": "000001", "名称": "平安银行", "现价": 12.50, "涨跌幅": 5.2, "成交量": 1500000},
                {"代码": "002594", "名称": "比亚迪", "现价": 245.8, "涨跌幅": -4.2, "成交量": 1800000}
            ],
            "timestamp": datetime.now().isoformat()
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/data/realtime/{symbol}")
async def realtime_data(symbol: str):
    """获取实时数据"""
    return {
        "success": True,
        "data": {
            f"stock_{symbol}": {
                "current_price": round(random.uniform(10, 200), 2),
                "change": round(random.uniform(-8, 8), 2),
                "volume": random.randint(100000, 5000000),
                "amount": random.randint(1000000, 50000000),
                "high": round(random.uniform(15, 250), 2),
                "low": round(random.uniform(5, 180), 2)
            }
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/analysis/start")
async def start_analysis(request: dict):
    """启动分析"""
    workflow_id = f"workflow_{int(datetime.now().timestamp())}"
    symbol = request.get("symbol", "000001")
    
    # 模拟分析延迟
    await asyncio.sleep(2)
    
    return {
        "success": True,
        "data": {
            "workflow_id": workflow_id,
            "status": "completed",
            "results": {
                "data": {
                    "symbol": symbol,
                    "data": [
                        {"open": 12.0, "high": 12.8, "low": 11.5, "close": 12.5, "volume": 1500000},
                        {"open": 12.5, "high": 13.2, "low": 12.1, "close": 12.8, "volume": 1800000},
                        {"open": 12.8, "high": 13.5, "low": 12.3, "close": 13.1, "volume": 1650000}
                    ]
                },
                "technical_analysis": {
                    "indicators": {
                        "rsi": [45.2, 48.7, 52.1, 49.8, 51.3],
                        "ma5": [12.1, 12.3, 12.5, 12.7, 12.9],
                        "ma10": [11.8, 11.9, 12.0, 12.2, 12.4],
                        "ma20": [11.5, 11.6, 11.8, 12.0, 12.1],
                        "macd": [0.1, 0.15, 0.12, 0.18, 0.22],
                        "kdj": {"k": [45, 52, 48, 55, 58], "d": [42, 49, 46, 51, 54]}
                    },
                    "patterns": {
                        "trend_info": {"short_trend": "上涨", "medium_trend": "横盘", "long_trend": "上涨"},
                        "support_level": 11.8,
                        "resistance_level": 13.5
                    },
                    "signals": {
                        "signal_strength": "buy",
                        "buy_signals": ["RSI回调至支撑位", "MACD金叉"],
                        "sell_signals": [],
                        "hold_signals": []
                    },
                    "technical_score": 75,
                    "risk_level": "medium"
                },
                "llm_analysis": {
                    "llm_analysis": {
                        "full_analysis": f"""## {symbol} 技术分析报告

### 技术面综合评估
基于当前技术指标分析，{symbol}呈现以下特征：

**技术指标分析:**
- RSI指标当前为51.3，处于相对均衡状态，显示买卖力量相对平衡
- MACD指标显示金叉形态，短期趋势偏向积极
- 移动平均线系统呈现多头排列，MA5 > MA10 > MA20，技术面偏强

**支撑阻力位分析:**
- 关键支撑位：11.8元附近
- 重要阻力位：13.5元附近
- 当前价格处于支撑阻力区间中上部

**趋势分析:**
- 短期趋势：上涨
- 中期趋势：横盘整理
- 长期趋势：上涨通道

### 投资建议
综合技术面分析，建议：
1. 可在支撑位附近分批买入
2. 关注成交量配合情况
3. 设置止损位于11.5元附近
4. 目标位看向13.2-13.5元区间

### 风险提示
- 注意大盘整体走势影响
- 关注成交量是否放大确认突破
- 建议控制仓位，分散投资风险""",
                        "summary": "技术面偏强，建议适度配置",
                        "key_points": [
                            "MACD金叉信号积极",
                            "均线系统呈多头排列",
                            "RSI指标相对均衡",
                            "存在向上突破可能"
                        ],
                        "recommendation": "谨慎看好，建议在支撑位分批买入",
                        "risk_level": "medium"
                    },
                    "confidence_level": "high"
                },
                "visualization": {
                    "chart_recommendations": [
                        {
                            "chart_type": "candlestick",
                            "title": "K线图",
                            "description": "显示股票的开盘、收盘、最高、最低价",
                            "priority": 10,
                            "reason": "价格分析的基础图表"
                        },
                        {
                            "chart_type": "line",
                            "title": "RSI指标",
                            "description": "相对强弱指标",
                            "priority": 8,
                            "reason": "分析报告中提到RSI指标"
                        },
                        {
                            "chart_type": "macd",
                            "title": "MACD指标",
                            "description": "移动平均收敛发散指标",
                            "priority": 9,
                            "reason": "报告中提到MACD金叉"
                        }
                    ],
                    "total_recommendations": 3
                }
            },
            "execution_time": 2.5
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/analysis/status/{workflow_id}")
async def get_analysis_status(workflow_id: str):
    """获取分析状态"""
    return {
        "success": True,
        "data": {
            "workflow_id": workflow_id,
            "status": "completed",
            "symbol": "000001",
            "analysis_type": "comprehensive",
            "start_time": datetime.now().isoformat(),
            "end_time": datetime.now().isoformat()
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/news/latest")
async def latest_news():
    """获取最新新闻"""
    return {
        "success": True,
        "data": {
            "news": [
                {
                    "title": "A股三大指数集体收涨，科技股领涨市场",
                    "summary": "今日A股市场表现活跃，上证指数上涨1.2%，深证成指上涨1.8%，创业板指上涨2.1%。科技板块表现突出，半导体、人工智能等板块涨幅居前。",
                    "source": "财经网",
                    "publish_time": datetime.now().isoformat(),
                    "category": "市场动态",
                    "sentiment": "positive"
                },
                {
                    "title": "央行发布金融支持实体经济新措施",
                    "summary": "央行宣布将进一步优化货币政策工具，加大对实体经济的支持力度。此次政策将重点支持制造业、小微企业等重点领域。",
                    "source": "新华社",
                    "publish_time": datetime.now().isoformat(),
                    "category": "政策",
                    "sentiment": "positive"
                },
                {
                    "title": "新能源汽车销量再创新高，产业链公司受益",
                    "summary": "11月新能源汽车销量同比增长35%，连续多月保持高增长态势。产业链上下游公司业绩预期向好。",
                    "source": "证券日报",
                    "publish_time": datetime.now().isoformat(),
                    "category": "行业",
                    "sentiment": "positive"
                }
            ],
            "total_count": 3,
            "fetch_time": datetime.now().isoformat()
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/alerts/rules")
async def add_alert_rule(request: dict):
    """添加提醒规则"""
    rule_id = f"rule_{int(datetime.now().timestamp())}"
    
    return {
        "success": True,
        "data": {
            "status": "success",
            "rule_id": rule_id,
            "message": f"已添加提醒规则: {request.get('symbol')} - {request.get('alert_type')}"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/alerts/history")
async def get_alert_history():
    """获取提醒历史"""
    return {
        "success": True,
        "data": {
            "alerts": [
                {
                    "alert_id": "alert_001",
                    "symbol": "000001",
                    "title": "价格提醒",
                    "message": "平安银行价格突破12.50元",
                    "priority": 2,
                    "created_time": datetime.now().isoformat(),
                    "alert_type": "price_alert"
                }
            ],
            "total_count": 1
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/visualization/recommend")
async def get_visualization_recommendations(request: dict):
    """获取可视化推荐"""
    return {
        "success": True,
        "data": {
            "chart_recommendations": [
                {
                    "chart_type": "candlestick",
                    "title": "K线图",
                    "description": "显示股票的开盘、收盘、最高、最低价",
                    "priority": 10,
                    "reason": "价格分析的基础图表"
                },
                {
                    "chart_type": "line",
                    "title": "技术指标图",
                    "description": "显示RSI、MACD等技术指标",
                    "priority": 8,
                    "reason": "技术分析必备"
                }
            ],
            "total_recommendations": 2
        },
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    print("🚀 启动智能股票分析Agent系统后端...")
    print("🌐 访问地址: http://localhost:8001")
    print("📚 API文档: http://localhost:8001/docs")
    print("🔍 健康检查: http://localhost:8001/health")
    print("")
    logger.info("Starting Stock Agent System backend...")
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
    except KeyboardInterrupt:
        print("\n✅ 服务已停止")
        sys.exit(0)
    except Exception as e:
        logger.error(f"启动失败: {e}")
        sys.exit(1)