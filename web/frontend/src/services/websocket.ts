import { useStockStore } from '../stores/stockStore';

class WebSocketService {
  private socket: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private heartbeatInterval: NodeJS.Timeout | null = null;

  connect(url: string = 'ws://localhost:8001/ws') {
    try {
      this.socket = new WebSocket(url);
      this.setupEventListeners();
    } catch (error) {
      console.error('WebSocket connection failed:', error);
    }
  }

  private setupEventListeners() {
    if (!this.socket) return;

    // 连接成功
    this.socket.onopen = () => {
      console.log('WebSocket connected');
      useStockStore.getState().setWsConnected(true);
      this.reconnectAttempts = 0;
      
      // 启动心跳检测
      this.startHeartbeat();
    };

    // 连接断开
    this.socket.onclose = (event) => {
      console.log('WebSocket disconnected:', event.code, event.reason);
      useStockStore.getState().setWsConnected(false);
      
      // 停止心跳
      if (this.heartbeatInterval) {
        clearInterval(this.heartbeatInterval);
        this.heartbeatInterval = null;
      }
      
      // 尝试重连
      this.attemptReconnect();
    };

    // 连接错误
    this.socket.onerror = (error) => {
      console.error('WebSocket error:', error);
      useStockStore.getState().setWsConnected(false);
    };

    // 接收消息
    this.socket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        this.handleMessage(message);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };
  }

  private handleMessage(message: any) {
    switch (message.type) {
      case 'realtime_data':
        console.log('Received realtime data:', message);
        if (message.symbol && message.data) {
          useStockStore.getState().setRealtimeData(message.symbol, message.data);
        }
        break;

      case 'alert_notification':
        console.log('Received alert:', message);
        useStockStore.getState().addAlert(message);
        
        // 浏览器通知
        if (Notification.permission === 'granted') {
          new Notification(message.title, {
            body: message.message,
            icon: '/favicon.ico'
          });
        }
        break;

      case 'news_update':
        console.log('Received news update:', message);
        if (message.news && Array.isArray(message.news)) {
          useStockStore.getState().setNews(message.news);
        }
        break;

      case 'analysis_complete':
        console.log('Analysis complete:', message);
        useStockStore.getState().addAnalysisResult(message);
        break;

      case 'pong':
        console.log('Received pong');
        break;

      case 'error':
        console.error('WebSocket error message:', message.message);
        break;

      default:
        console.log('Unknown message type:', message.type);
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      
      setTimeout(() => {
        this.connect();
      }, this.reconnectDelay * this.reconnectAttempts);
    } else {
      console.error('Max reconnection attempts reached');
    }
  }

  // 订阅实时数据
  subscribeRealtimeData(symbol: string) {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({
        type: 'subscribe_realtime',
        symbol: symbol
      }));
    }
  }

  // 订阅提醒通知
  subscribeAlerts() {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({
        type: 'subscribe_alerts'
      }));
    }
  }

  // 发送心跳
  sendPing() {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({
        type: 'ping'
      }));
    }
  }

  // 发送自定义消息
  sendMessage(message: any) {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message));
    }
  }

  // 断开连接
  disconnect() {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
    
    if (this.socket) {
      this.socket.close();
      this.socket = null;
      useStockStore.getState().setWsConnected(false);
    }
  }

  // 获取连接状态
  isConnected(): boolean {
    return this.socket?.readyState === WebSocket.OPEN;
  }

  // 启动定时心跳
  startHeartbeat(interval: number = 30000) {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }
    
    this.heartbeatInterval = setInterval(() => {
      this.sendPing();
    }, interval);
  }
}

// 创建全局实例
export const wsService = new WebSocketService();

// 请求浏览器通知权限
export const requestNotificationPermission = async () => {
  if ('Notification' in window) {
    const permission = await Notification.requestPermission();
    return permission === 'granted';
  }
  return false;
};

export default WebSocketService;