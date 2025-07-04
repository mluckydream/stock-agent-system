#!/bin/bash

# 智能股票分析Agent系统部署脚本

set -e

echo "🚀 智能股票分析Agent系统部署脚本"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 配置变量
DOCKER_REGISTRY=${DOCKER_REGISTRY:-""}
IMAGE_TAG=${IMAGE_TAG:-"latest"}
DEPLOY_ENV=${DEPLOY_ENV:-"production"}

# 部署函数
deploy_local() {
    echo -e "${BLUE}🏠 本地部署模式${NC}"
    
    # 停止现有服务
    echo "🛑 停止现有服务..."
    docker-compose down 2>/dev/null || true
    
    # 清理旧镜像
    echo "🧹 清理旧镜像..."
    docker system prune -f
    
    # 构建新镜像
    echo "🔨 构建镜像..."
    docker-compose build --no-cache
    
    # 启动服务
    echo "🚀 启动服务..."
    docker-compose up -d
    
    # 等待服务启动
    echo "⏳ 等待服务启动..."
    sleep 30
    
    # 健康检查
    echo "🔍 健康检查..."
    if curl -f http://localhost:8000/health >/dev/null 2>&1; then
        echo -e "${GREEN}✅ 后端服务启动成功${NC}"
    else
        echo -e "${RED}❌ 后端服务启动失败${NC}"
        exit 1
    fi
    
    if curl -f http://localhost:3000 >/dev/null 2>&1; then
        echo -e "${GREEN}✅ 前端服务启动成功${NC}"
    else
        echo -e "${RED}❌ 前端服务启动失败${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}🎉 本地部署完成！${NC}"
    echo "🌐 前端地址: http://localhost:3000"
    echo "🔌 后端地址: http://localhost:8000"
}

deploy_server() {
    echo -e "${BLUE}🖥️ 服务器部署模式${NC}"
    
    # 检查必要变量
    if [ -z "$SERVER_HOST" ] || [ -z "$SERVER_USER" ]; then
        echo -e "${RED}❌ 请设置 SERVER_HOST 和 SERVER_USER 环境变量${NC}"
        exit 1
    fi
    
    echo "📦 打包应用..."
    tar -czf stock-agent-system.tar.gz \
        --exclude='.git' \
        --exclude='node_modules' \
        --exclude='__pycache__' \
        --exclude='*.pyc' \
        --exclude='.env' \
        .
    
    echo "📤 上传到服务器..."
    scp stock-agent-system.tar.gz $SERVER_USER@$SERVER_HOST:~/
    
    echo "🚀 在服务器上部署..."
    ssh $SERVER_USER@$SERVER_HOST << 'EOF'
        # 解压应用
        rm -rf stock-agent-system
        tar -xzf stock-agent-system.tar.gz -C . --one-top-level=stock-agent-system
        cd stock-agent-system
        
        # 复制环境配置
        cp ~/.env .env 2>/dev/null || echo "警告: 未找到 .env 文件"
        
        # 停止现有服务
        docker-compose down 2>/dev/null || true
        
        # 构建并启动
        docker-compose build
        docker-compose up -d
        
        # 健康检查
        sleep 30
        if curl -f http://localhost:8000/health; then
            echo "✅ 部署成功"
        else
            echo "❌ 部署失败"
            exit 1
        fi
EOF
    
    # 清理临时文件
    rm -f stock-agent-system.tar.gz
    
    echo -e "${GREEN}🎉 服务器部署完成！${NC}"
}

deploy_kubernetes() {
    echo -e "${BLUE}☸️ Kubernetes部署模式${NC}"
    
    # 检查kubectl
    if ! command -v kubectl &> /dev/null; then
        echo -e "${RED}❌ 请先安装 kubectl${NC}"
        exit 1
    fi
    
    # 创建命名空间
    echo "📦 创建命名空间..."
    kubectl create namespace stock-agent-system --dry-run=client -o yaml | kubectl apply -f -
    
    # 创建ConfigMap
    echo "⚙️ 创建配置..."
    kubectl create configmap stock-agent-config \
        --from-file=config/ \
        --namespace=stock-agent-system \
        --dry-run=client -o yaml | kubectl apply -f -
    
    # 部署数据库
    echo "🗄️ 部署数据库..."
    cat << EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mongodb
  namespace: stock-agent-system
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mongodb
  template:
    metadata:
      labels:
        app: mongodb
    spec:
      containers:
      - name: mongodb
        image: mongo:6.0
        ports:
        - containerPort: 27017
        env:
        - name: MONGO_INITDB_ROOT_USERNAME
          value: admin
        - name: MONGO_INITDB_ROOT_PASSWORD
          value: password123
---
apiVersion: v1
kind: Service
metadata:
  name: mongodb
  namespace: stock-agent-system
spec:
  selector:
    app: mongodb
  ports:
  - port: 27017
    targetPort: 27017
EOF
    
    # 部署Redis
    echo "📦 部署Redis..."
    cat << EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
  namespace: stock-agent-system
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
        command: ["redis-server", "--requirepass", "redis123"]
---
apiVersion: v1
kind: Service
metadata:
  name: redis
  namespace: stock-agent-system
spec:
  selector:
    app: redis
  ports:
  - port: 6379
    targetPort: 6379
EOF
    
    # 构建并推送镜像
    if [ -n "$DOCKER_REGISTRY" ]; then
        echo "🔨 构建并推送镜像..."
        docker build -t $DOCKER_REGISTRY/stock-agent-backend:$IMAGE_TAG -f Dockerfile.backend .
        docker build -t $DOCKER_REGISTRY/stock-agent-frontend:$IMAGE_TAG -f web/frontend/Dockerfile web/frontend/
        
        docker push $DOCKER_REGISTRY/stock-agent-backend:$IMAGE_TAG
        docker push $DOCKER_REGISTRY/stock-agent-frontend:$IMAGE_TAG
        
        BACKEND_IMAGE="$DOCKER_REGISTRY/stock-agent-backend:$IMAGE_TAG"
        FRONTEND_IMAGE="$DOCKER_REGISTRY/stock-agent-frontend:$IMAGE_TAG"
    else
        BACKEND_IMAGE="stock-agent-backend:latest"
        FRONTEND_IMAGE="stock-agent-frontend:latest"
    fi
    
    # 部署后端
    echo "🔌 部署后端..."
    cat << EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: stock-agent-system
spec:
  replicas: 2
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: $BACKEND_IMAGE
        ports:
        - containerPort: 8000
        env:
        - name: MONGODB_URL
          value: mongodb://admin:password123@mongodb:27017/stock_agent?authSource=admin
        - name: REDIS_URL
          value: redis://:redis123@redis:6379
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: backend
  namespace: stock-agent-system
spec:
  selector:
    app: backend
  ports:
  - port: 8000
    targetPort: 8000
EOF
    
    # 部署前端
    echo "🎨 部署前端..."
    cat << EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: stock-agent-system
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: $FRONTEND_IMAGE
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: frontend
  namespace: stock-agent-system
spec:
  selector:
    app: frontend
  ports:
  - port: 80
    targetPort: 80
  type: LoadBalancer
EOF
    
    echo "⏳ 等待部署完成..."
    kubectl wait --for=condition=available --timeout=300s deployment/backend -n stock-agent-system
    kubectl wait --for=condition=available --timeout=300s deployment/frontend -n stock-agent-system
    
    echo -e "${GREEN}🎉 Kubernetes部署完成！${NC}"
    
    # 获取访问地址
    FRONTEND_IP=$(kubectl get service frontend -n stock-agent-system -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    if [ -n "$FRONTEND_IP" ]; then
        echo "🌐 前端地址: http://$FRONTEND_IP"
    else
        echo "🌐 前端地址: kubectl port-forward service/frontend 3000:80 -n stock-agent-system"
    fi
}

# 主菜单
echo "请选择部署模式："
echo "1) 本地部署 (Docker Compose)"
echo "2) 服务器部署 (远程Docker)"
echo "3) Kubernetes部署"
echo "4) 回滚到上一版本"
echo "5) 查看部署状态"

read -p "请输入选择 (1-5): " choice

case $choice in
    1)
        deploy_local
        ;;
    2)
        deploy_server
        ;;
    3)
        deploy_kubernetes
        ;;
    4)
        echo "🔄 回滚部署..."
        if [ -f docker-compose.yml ]; then
            docker-compose down
            git checkout HEAD~1 -- docker-compose.yml
            docker-compose up -d
            echo -e "${GREEN}✅ 回滚完成${NC}"
        else
            echo -e "${RED}❌ 未找到部署配置${NC}"
        fi
        ;;
    5)
        echo "📊 部署状态:"
        if command -v docker-compose &> /dev/null; then
            docker-compose ps
        fi
        if command -v kubectl &> /dev/null; then
            kubectl get pods -n stock-agent-system 2>/dev/null || echo "无Kubernetes部署"
        fi
        ;;
    *)
        echo -e "${RED}❌ 无效选择${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}🎯 部署完成！${NC}"
echo ""
echo "📋 部署后检查清单:"
echo "  ✓ 检查服务健康状态"
echo "  ✓ 验证API接口可用性"
echo "  ✓ 测试前端页面访问"
echo "  ✓ 检查日志输出"
echo "  ✓ 验证数据库连接"
echo ""
echo "🔧 常用命令:"
echo "  - 查看日志: docker-compose logs -f"
echo "  - 重启服务: docker-compose restart"
echo "  - 更新镜像: docker-compose pull && docker-compose up -d"