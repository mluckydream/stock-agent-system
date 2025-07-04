#!/bin/bash

# 智能股票分析Agent系统启动脚本

set -e

echo "🚀 启动智能股票分析Agent系统"

# 检查环境变量
if [ ! -f .env ]; then
    echo "❌ 未找到 .env 文件，请先配置环境变量"
    echo "请复制 .env.example 为 .env 并填写配置"
    exit 1
fi

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装 Python 3.8+"
    exit 1
fi

# 检查Node.js环境
if ! command -v node &> /dev/null; then
    echo "❌ 未找到 Node.js，请先安装 Node.js 16+"
    exit 1
fi

# 创建日志目录
mkdir -p logs

# 启动方式选择
echo "请选择启动方式："
echo "1) 开发模式 (本地启动)"
echo "2) Docker模式 (容器启动)"
echo "3) 生产模式 (Docker + Nginx)"

read -p "请输入选择 (1-3): " choice

case $choice in
    1)
        echo "🔧 开发模式启动..."
        
        # 安装Python依赖
        echo "📦 安装Python依赖..."
        pip install -r requirements.txt
        
        # 安装前端依赖
        echo "📦 安装前端依赖..."
        cd web/frontend
        npm install
        cd ../..
        
        # 启动后端 (后台运行)
        echo "🚀 启动后端服务..."
        python web/backend/api.py &
        BACKEND_PID=$!
        
        # 等待后端启动
        sleep 5
        
        # 启动前端
        echo "🚀 启动前端服务..."
        cd web/frontend
        npm start &
        FRONTEND_PID=$!
        cd ../..
        
        echo "✅ 系统启动完成！"
        echo "🌐 前端地址: http://localhost:3000"
        echo "🔌 后端地址: http://localhost:8000"
        echo "📚 API文档: http://localhost:8000/docs"
        
        # 等待用户中断
        echo "按 Ctrl+C 停止服务..."
        trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
        wait
        ;;
        
    2)
        echo "🐳 Docker模式启动..."
        
        # 检查Docker
        if ! command -v docker &> /dev/null; then
            echo "❌ 未找到 Docker，请先安装 Docker"
            exit 1
        fi
        
        # 构建并启动容器
        echo "🔨 构建Docker镜像..."
        docker-compose build
        
        echo "🚀 启动Docker容器..."
        docker-compose up -d
        
        echo "✅ 系统启动完成！"
        echo "🌐 前端地址: http://localhost:3000"
        echo "🔌 后端地址: http://localhost:8000"
        echo "📊 监控面板: http://localhost:3001 (Grafana)"
        echo "📈 指标收集: http://localhost:9090 (Prometheus)"
        
        # 显示容器状态
        echo ""
        echo "📋 容器状态:"
        docker-compose ps
        ;;
        
    3)
        echo "🏭 生产模式启动..."
        
        # 检查Docker
        if ! command -v docker &> /dev/null; then
            echo "❌ 未找到 Docker，请先安装 Docker"
            exit 1
        fi
        
        # 使用生产配置启动
        echo "🔨 构建生产镜像..."
        docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
        
        echo "🚀 启动生产环境..."
        docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
        
        echo "✅ 生产环境启动完成！"
        echo "🌐 应用地址: http://localhost"
        echo "🔒 HTTPS地址: https://localhost"
        echo "📊 监控面板: http://localhost:3001"
        ;;
        
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

echo ""
echo "🎉 智能股票分析Agent系统已启动！"
echo ""
echo "📖 使用说明:"
echo "  - 在设置页面配置API密钥"
echo "  - 在仪表板查看市场概览"
echo "  - 在分析页面进行股票分析"
echo "  - 在新闻页面查看财经资讯"
echo "  - 在提醒页面设置投资提醒"
echo ""
echo "🔗 相关链接:"
echo "  - 项目文档: README.md"
echo "  - 健康检查: http://localhost:8000/health"
echo "  - 系统状态: docker-compose ps"