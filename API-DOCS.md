# 🚀 Stock Agent System API 接口文档

## 📋 基本信息

- **基础URL**: `http://localhost:8001`
- **API版本**: v1.0.0
- **文档版本**: 2025-07-04
- **交互式文档**: http://localhost:8001/docs

## 🔧 通用响应格式

所有API响应都遵循统一的格式：

```json
{
  "success": boolean,
  "data": object,
  "error": string,
  "timestamp": string
}
```

## 📡 API 端点列表

### 1. 系统管理

#### 1.1 根路径
```http
GET /
```
**描述**: 获取API基本信息
**响应**:
```json
{
  "message": "Stock Agent System API",
  "version": "1.0.0"
}
```

#### 1.2 健康检查
```http
GET /health
```
**描述**: 检查系统健康状态
**响应**:
```json
{
  "success": true,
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
    "timestamp": "2025-07-04T20:38:05.588495"
  }
}
```

### 2. 数据获取

#### 2.1 获取实时股票数据
```http
POST /data/realtime/{symbol}
```
**参数**:
- `symbol` (string): 股票代码 (如: 000001, 000002)

**响应**:
```json
{
  "success": true,
  "data": {
    "stock_000001": {
      "代码": "000001",
      "名称": "平安银行",
      "最新价": 12.60,
      "涨跌幅": 2.02,
      "成交量": 125000,
      "成交额": 1575000000
    }
  },
  "timestamp": "2025-07-04T20:38:05"
}
```

#### 2.2 获取市场概览
```http
GET /market/overview
```
**描述**: 获取整体市场数据、涨幅榜、成交量榜等
**响应**:
```json
{
  "success": true,
  "data": {
    "market_stats": {
      "total_stocks": 4800,
      "rising_stocks": 2247,
      "falling_stocks": 1935,
      "flat_stocks": 618,
      "rising_ratio": 46.8,
      "falling_ratio": 40.3
    },
    "top_gainers": [
      {
        "代码": "300xxx",
        "名称": "xxx科技",
        "涨跌幅": 10.00,
        "现价": 25.30
      }
    ],
    "top_losers": [
      {
        "代码": "600xxx",
        "名称": "xxx股份",
        "涨跌幅": -9.98,
        "现价": 8.15
      }
    ],
    "top_volume": [
      {
        "代码": "000001",
        "名称": "平安银行",
        "成交量": 125000000,
        "现价": 12.60
      }
    ]
  }
}
```

### 3. 智能分析

#### 3.1 启动股票分析
```http
POST /analysis/start
```
**请求体**:
```json
{
  "symbol": "000001",
  "analysis_type": "comprehensive",
  "start_date": "20240101",
  "end_date": "20241231",
  "parameters": {}
}
```

**参数说明**:
- `symbol` (string): 股票代码
- `analysis_type` (string): 分析类型
  - `comprehensive`: 综合分析
  - `technical`: 技术分析
  - `fundamental`: 基本面分析
  - `sentiment`: 情绪分析
- `start_date` (string, optional): 开始日期 (YYYYMMDD)
- `end_date` (string, optional): 结束日期 (YYYYMMDD)
- `parameters` (object, optional): 额外参数

**响应**:
```json
{
  "success": true,
  "data": {
    "workflow_id": "workflow_1234567890",
    "status": "started",
    "symbol": "000001",
    "analysis_type": "comprehensive",
    "estimated_time": 30
  }
}
```

#### 3.2 获取分析状态
```http
GET /analysis/status/{workflow_id}
```
**参数**:
- `workflow_id` (string): 工作流ID

**响应**:
```json
{
  "success": true,
  "data": {
    "workflow_id": "workflow_1234567890",
    "status": "completed",
    "progress": 100,
    "results": {
      "summary": "技术分析显示该股票呈现上升趋势...",
      "technical_indicators": {
        "RSI": 65.5,
        "MACD": 0.25,
        "MA5": 12.45,
        "MA20": 12.10
      },
      "recommendation": "建议持有",
      "risk_level": "中等"
    },
    "start_time": "2025-07-04T20:30:00",
    "end_time": "2025-07-04T20:30:30"
  }
}
```

#### 3.3 列出活跃工作流
```http
GET /analysis/workflows
```
**响应**:
```json
{
  "success": true,
  "data": {
    "workflows": [
      {
        "workflow_id": "workflow_1234567890",
        "symbol": "000001",
        "status": "running",
        "start_time": "2025-07-04T20:30:00"
      }
    ],
    "count": 1
  }
}
```

### 4. 新闻监控

#### 4.1 获取最新新闻
```http
POST /news/latest
```
**请求体**:
```json
{
  "limit": 20,
  "keywords": ["股市", "A股"],
  "category": "finance"
}
```

**响应**:
```json
{
  "success": true,
  "data": {
    "news": [
      {
        "title": "A股三大指数集体收涨",
        "content": "今日A股市场表现强劲...",
        "source": "财经网",
        "publish_time": "2025-07-04T15:30:00",
        "sentiment": "positive",
        "relevance_score": 0.85,
        "impact_analysis": "对市场整体偏正面"
      }
    ],
    "total": 20
  }
}
```

### 5. 提醒系统

#### 5.1 创建提醒规则
```http
POST /alerts/rules
```
**请求体**:
```json
{
  "symbol": "000001",
  "alert_type": "price_change",
  "condition": {
    "operator": ">=",
    "value": 13.0,
    "field": "price"
  },
  "priority": 2,
  "enabled": true
}
```

**响应**:
```json
{
  "success": true,
  "data": {
    "rule_id": "rule_1234567890",
    "symbol": "000001",
    "status": "active",
    "created_at": "2025-07-04T20:40:00"
  }
}
```

#### 5.2 获取提醒历史
```http
GET /alerts/history
```
**查询参数**:
- `limit` (int, optional): 限制返回数量，默认50
- `offset` (int, optional): 偏移量，默认0

**响应**:
```json
{
  "success": true,
  "data": {
    "alerts": [
      {
        "id": "alert_1234567890",
        "title": "价格突破提醒",
        "message": "平安银行(000001)突破13.0元",
        "symbol": "000001",
        "alert_type": "price_change",
        "priority": "high",
        "status": "sent",
        "timestamp": "2025-07-04T14:30:00"
      }
    ],
    "total": 1,
    "limit": 50,
    "offset": 0
  }
}
```

### 6. 可视化推荐

#### 6.1 获取图表推荐
```http
POST /visualization/recommend
```
**请求体**:
```json
{
  "data_type": "stock_price",
  "symbol": "000001",
  "timeframe": "daily",
  "analysis_results": {}
}
```

**响应**:
```json
{
  "success": true,
  "data": {
    "recommendations": [
      {
        "chart_type": "candlestick",
        "title": "K线图",
        "description": "显示股票价格走势",
        "priority": 1,
        "config": {
          "indicators": ["MA5", "MA20"],
          "timeframe": "daily"
        }
      }
    ]
  }
}
```

### 7. WebSocket 实时通信

#### 7.1 WebSocket连接
```http
WebSocket /ws
```
**描述**: 建立WebSocket连接以接收实时数据推送

**连接示例**:
```javascript
const ws = new WebSocket('ws://localhost:8001/ws');

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

**推送消息格式**:
```json
{
  "type": "market_data",
  "data": {
    "symbol": "000001",
    "price": 12.60,
    "change": 0.25,
    "timestamp": "2025-07-04T20:45:00"
  }
}
```

## 🔒 错误处理

### HTTP状态码
- `200`: 成功
- `400`: 请求参数错误
- `404`: 资源未找到
- `500`: 服务器内部错误
- `503`: 服务不可用

### 错误响应格式
```json
{
  "success": false,
  "error": "错误描述",
  "timestamp": "2025-07-04T20:45:00"
}
```

## 📝 使用示例

### Python示例
```python
import requests

# 获取市场概览
response = requests.get('http://localhost:8001/market/overview')
data = response.json()

if data['success']:
    market_stats = data['data']['market_stats']
    print(f"总股票数: {market_stats['total_stocks']}")
    print(f"上涨股票: {market_stats['rising_stocks']}")
```

### JavaScript示例
```javascript
// 获取实时数据
const getRealtimeData = async (symbol) => {
  try {
    const response = await fetch(`http://localhost:8001/data/realtime/${symbol}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    
    const data = await response.json();
    if (data.success) {
      console.log('实时数据:', data.data);
    }
  } catch (error) {
    console.error('获取数据失败:', error);
  }
};
```

### curl示例
```bash
# 健康检查
curl -X GET http://localhost:8001/health

# 获取市场概览
curl -X GET http://localhost:8001/market/overview

# 获取实时数据
curl -X POST http://localhost:8001/data/realtime/000001 \
  -H "Content-Type: application/json"

# 启动分析
curl -X POST http://localhost:8001/analysis/start \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "000001",
    "analysis_type": "comprehensive"
  }'
```

## 🔄 版本更新记录

### v1.0.0 (2025-07-04)
- ✅ 基础API框架搭建
- ✅ 真实股票数据接入 (Tushare + AKShare)
- ✅ 智能分析工作流
- ✅ WebSocket实时通信
- ✅ 新闻监控功能
- ✅ 提醒系统
- ✅ 可视化推荐

## 📞 技术支持

如有问题，请查看：
- 📚 在线文档: http://localhost:8001/docs
- 🔍 健康检查: http://localhost:8001/health
- 📊 系统状态: 所有Agent应处于"ready"状态