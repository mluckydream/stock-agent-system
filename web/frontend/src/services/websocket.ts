import { io, Socket } from 'socket.io-client';
import { useStockStore } from '../stores/stockStore';

class WebSocketService {
  private socket: Socket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;

  connect(url: string = 'ws://localhost:8000') {
    try {
      this.socket = io(url, {
        transports: ['websocket'],
        autoConnect: true,
        reconnection: true,
        reconnectionAttempts: this.maxReconnectAttempts,
        reconnectionDelay: this.reconnectDelay,
      });

      this.setupEventListeners();
      
    } catch (error) {
      console.error('WebSocket connection failed:', error);
    }
  }

  private setupEventListeners() {
    if (!this.socket) return;

    // 连接成功
    this.socket.on('connect', () => {
      console.log('WebSocket connected');
      useStockStore.getState().setWsConnected(true);
      this.reconnectAttempts = 0;
    });

    // 连接断开
    this.socket.on('disconnect', (reason) => {
      console.log('WebSocket disconnected:', reason);
      useStockStore.getState().setWsConnected(false);
    });

    // 连接错误
    this.socket.on('connect_error', (error) => {
      console.error('WebSocket connection error:', error);
      useStockStore.getState().setWsConnected(false);
      
      this.reconnectAttempts++;
      if (this.reconnectAttempts >= this.maxReconnectAttempts) {
        console.error('Max reconnection attempts reached');
        this.socket?.disconnect();
      }
    });

    // 重连
    this.socket.on('reconnect', (attemptNumber) => {
      console.log('WebSocket reconnected after', attemptNumber, 'attempts');
      useStockStore.getState().setWsConnected(true);
      this.reconnectAttempts = 0;
    });

    // 实时数据更新
    this.socket.on('realtime_data', (data) => {
      console.log('Received realtime data:', data);
      if (data.symbol && data.data) {
        useStockStore.getState().setRealtimeData(data.symbol, data.data);
      }
    });

    // 提醒通知
    this.socket.on('alert_notification', (alert) => {
      console.log('Received alert:', alert);
      useStockStore.getState().addAlert(alert);
      
      // 可以在这里添加浏览器通知
      if (Notification.permission === 'granted') {
        new Notification(alert.title, {
          body: alert.message,
          icon: '/favicon.ico'
        });
      }
    });

    // 新闻更新
    this.socket.on('news_update', (news) => {
      console.log('Received news update:', news);
      if (news.news && Array.isArray(news.news)) {
        useStockStore.getState().setNews(news.news);
      }
    });

    // 分析完成通知
    this.socket.on('analysis_complete', (result) => {
      console.log('Analysis complete:', result);
      useStockStore.getState().addAnalysisResult(result);
    });

    // Pong响应
    this.socket.on('pong', () => {
      console.log('Received pong');
    });

    // 错误消息
    this.socket.on('error', (error) => {
      console.error('WebSocket error:', error);
    });
  }

  // 订阅实时数据
  subscribeRealtimeData(symbol: string) {
    if (this.socket?.connected) {
      this.socket.emit('message', JSON.stringify({
        type: 'subscribe_realtime',
        symbol: symbol
      }));
    }
  }

  // 订阅提醒通知
  subscribeAlerts() {
    if (this.socket?.connected) {
      this.socket.emit('message', JSON.stringify({
        type: 'subscribe_alerts'
      }));
    }
  }

  // 发送心跳
  sendPing() {
    if (this.socket?.connected) {
      this.socket.emit('message', JSON.stringify({
        type: 'ping'
      }));
    }
  }

  // 发送自定义消息
  sendMessage(message: any) {
    if (this.socket?.connected) {
      this.socket.emit('message', JSON.stringify(message));
    }
  }

  // 断开连接
  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      useStockStore.getState().setWsConnected(false);
    }
  }

  // 获取连接状态
  isConnected(): boolean {
    return this.socket?.connected || false;
  }

  // 启动定时心跳
  startHeartbeat(interval: number = 30000) {
    setInterval(() => {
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