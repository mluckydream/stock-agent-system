#!/bin/bash

# 智能股票分析Agent系统测试脚本

set -e

echo "🧪 智能股票分析Agent系统测试套件"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 测试结果统计
TESTS_PASSED=0
TESTS_FAILED=0
TOTAL_TESTS=0

# 测试函数
run_test() {
    local test_name="$1"
    local test_command="$2"
    
    echo -e "\n📋 运行测试: ${YELLOW}$test_name${NC}"
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    if eval "$test_command"; then
        echo -e "✅ ${GREEN}通过${NC}: $test_name"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        echo -e "❌ ${RED}失败${NC}: $test_name"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

# 环境检查
echo "🔍 环境检查..."

# 检查Python
run_test "Python环境" "python3 --version"

# 检查必要的Python包
run_test "Python依赖检查" "python3 -c 'import pandas, numpy, fastapi, asyncio'"

# 检查Node.js (如果需要前端测试)
if command -v node &> /dev/null; then
    run_test "Node.js环境" "node --version"
fi

# 单元测试
echo -e "\n🧪 运行单元测试..."

# Agent基础功能测试
run_test "数据Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.data_agent.data_agent import DataAgent

async def test():
    agent = DataAgent({'tushare_token': '', 'update_interval': 30})
    result = await agent.initialize()
    assert result == True, 'DataAgent初始化失败'
    print('DataAgent测试通过')

asyncio.run(test())
\""

run_test "技术分析Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.tech_agent.tech_agent import TechAgent

async def test():
    agent = TechAgent({})
    result = await agent.initialize()
    assert result == True, 'TechAgent初始化失败'
    
    # 测试技术指标计算
    test_data = {
        'data': [
            {'open': 10.0, 'high': 11.0, 'low': 9.5, 'close': 10.5, 'volume': 1000},
            {'open': 10.5, 'high': 11.5, 'low': 10.0, 'close': 11.0, 'volume': 1200}
        ]
    }
    
    task = {
        'task_id': 'test',
        'type': 'indicators',
        'symbol': 'TEST001',
        'data': test_data
    }
    
    result = await agent.process(task)
    assert result.status == 'success', 'TechAgent处理失败'
    print('TechAgent测试通过')

asyncio.run(test())
\""

run_test "LLM分析师Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.analyst_agent.analyst_agent import AnalystAgent

async def test():
    agent = AnalystAgent({'llm_provider': 'mock', 'api_key': 'test'})
    result = await agent.initialize()
    assert result == True, 'AnalystAgent初始化失败'
    
    # 测试分析功能
    task = {
        'task_id': 'test',
        'type': 'comprehensive_analysis',
        'symbol': 'TEST001',
        'market_data': {'current_price': 10.5},
        'technical_analysis': {'signals': {'signal_strength': 'buy'}}
    }
    
    result = await agent.process(task)
    assert result.status == 'success', 'AnalystAgent处理失败'
    print('AnalystAgent测试通过')

asyncio.run(test())
\""

run_test "可视化Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.viz_agent.viz_agent import VizAgent

async def test():
    agent = VizAgent({})
    result = await agent.initialize()
    assert result == True, 'VizAgent初始化失败'
    
    # 测试图表推荐
    task = {
        'task_id': 'test',
        'type': 'chart_recommendation',
        'analysis_report': {'full_analysis': '技术分析报告，包含RSI和MACD指标'},
        'data_types': ['price_data', 'volume_data']
    }
    
    result = await agent.process(task)
    assert result.status == 'success', 'VizAgent处理失败'
    assert 'chart_recommendations' in result.data, '缺少图表推荐'
    print('VizAgent测试通过')

asyncio.run(test())
\""

run_test "新闻Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.news_agent.news_agent import NewsAgent

async def test():
    agent = NewsAgent({'news_sources': {}, 'keywords': ['股市', 'A股']})
    result = await agent.initialize()
    assert result == True, 'NewsAgent初始化失败'
    print('NewsAgent测试通过')

asyncio.run(test())
\""

run_test "提醒Agent测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from agents.alert_agent.alert_agent import AlertAgent

async def test():
    agent = AlertAgent({'notification_channels': ['console']})
    result = await agent.initialize()
    assert result == True, 'AlertAgent初始化失败'
    print('AlertAgent测试通过')

asyncio.run(test())
\""

# 集成测试
echo -e "\n🔗 运行集成测试..."

run_test "编排器初始化测试" "python3 -c \"
import asyncio
import sys
sys.path.append('.')
from core.orchestrator import AgentOrchestrator
from config.config import get_agent_config

async def test():
    config = get_agent_config()
    orchestrator = AgentOrchestrator(config)
    result = await orchestrator.initialize()
    
    # 检查健康状态
    health = await orchestrator.health_check()
    assert health['orchestrator'] == 'healthy', '编排器健康检查失败'
    
    await orchestrator.cleanup()
    print('编排器集成测试通过')

asyncio.run(test())
\""

# API测试 (如果后端正在运行)
if curl -f http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "\n🌐 运行API测试..."
    
    run_test "健康检查API" "curl -f http://localhost:8000/health"
    
    run_test "市场概览API" "curl -f -X GET http://localhost:8000/market/overview"
    
    run_test "分析启动API" "curl -f -X POST http://localhost:8000/analysis/start \
        -H 'Content-Type: application/json' \
        -d '{\"symbol\":\"000001\",\"analysis_type\":\"comprehensive\"}'"
else
    echo -e "\n⚠️ ${YELLOW}跳过API测试 - 后端服务未运行${NC}"
fi

# 前端测试 (如果前端正在运行)
if curl -f http://localhost:3000 >/dev/null 2>&1; then
    echo -e "\n🎨 运行前端测试..."
    
    run_test "前端页面访问" "curl -f http://localhost:3000"
else
    echo -e "\n⚠️ ${YELLOW}跳过前端测试 - 前端服务未运行${NC}"
fi

# 配置测试
echo -e "\n⚙️ 配置测试..."

run_test "配置文件加载" "python3 -c \"
import sys
sys.path.append('.')
from config.config import get_agent_config

config = get_agent_config()
assert 'agents' in config, '配置缺少agents字段'
assert 'data_agent' in config['agents'], '配置缺少data_agent'
assert 'tech_agent' in config['agents'], '配置缺少tech_agent'
print('配置文件测试通过')
\""

# 依赖检查
echo -e "\n📦 依赖检查..."

run_test "关键依赖检查" "python3 -c \"
import importlib

required_packages = [
    'pandas', 'numpy', 'fastapi', 'asyncio', 'aiohttp',
    'pandas_ta', 'akshare', 'tushare', 'feedparser'
]

for package in required_packages:
    try:
        importlib.import_module(package)
        print(f'✓ {package}')
    except ImportError:
        print(f'✗ {package} - 缺少依赖')
        raise ImportError(f'缺少必要依赖: {package}')

print('所有关键依赖检查通过')
\""

# 输出测试结果
echo -e "\n📊 测试结果汇总"
echo "===================="
echo -e "总测试数: ${TOTAL_TESTS}"
echo -e "通过数: ${GREEN}${TESTS_PASSED}${NC}"
echo -e "失败数: ${RED}${TESTS_FAILED}${NC}"

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "\n🎉 ${GREEN}所有测试通过！系统运行正常${NC}"
    exit 0
else
    echo -e "\n❌ ${RED}有 ${TESTS_FAILED} 个测试失败，请检查系统配置${NC}"
    exit 1
fi