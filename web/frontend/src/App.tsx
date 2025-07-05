import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ConfigProvider, Layout } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import './App.css';

import HeaderComponent from './components/Header';
import SidebarComponent from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Analysis from './pages/Analysis';
import News from './pages/News';
import Alerts from './pages/Alerts';
import Settings from './pages/Settings';
import { wsService, requestNotificationPermission } from './services/websocket';

const { Content } = Layout;

const App: React.FC = () => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const handleSidebarCollapse = (collapsed: boolean) => {
    setSidebarCollapsed(collapsed);
  };

  // 初始化WebSocket连接
  useEffect(() => {
    console.log('Initializing WebSocket connection...');
    
    // 连接WebSocket服务器
    wsService.connect();
    
    // 请求浏览器通知权限
    requestNotificationPermission().then(granted => {
      if (granted) {
        console.log('Notification permission granted');
      } else {
        console.log('Notification permission denied');
      }
    });
    
    // 延迟订阅，确保连接建立后再订阅
    setTimeout(() => {
      // 订阅提醒通知
      wsService.subscribeAlerts();
      console.log('Subscribed to alerts');
    }, 1000);
    
    // 组件卸载时断开连接
    return () => {
      console.log('Disconnecting WebSocket...');
      wsService.disconnect();
    };
  }, []);

  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Layout style={{ minHeight: '100vh', background: '#0a0e1a' }}>
          <SidebarComponent onCollapse={handleSidebarCollapse} />
          
          {/* Header区域 */}
          <Layout 
            style={{ 
              marginLeft: sidebarCollapsed ? 64 : 240,
              transition: 'margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
              background: 'transparent'
            }}
          >
            <HeaderComponent />
            
            {/* 主内容区域 */}
            <Content
              style={{
                margin: 0,
                padding: 0,
                minHeight: 'calc(100vh - 64px)',
                background: 'linear-gradient(135deg, #0a0e1a 0%, #1a1a2e 50%, #16213e 100%)',
                position: 'relative',
                overflow: 'auto',
              }}
            >
              {/* 科技感背景装饰 */}
              <div style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                background: `
                  radial-gradient(circle at 20% 80%, rgba(74, 172, 254, 0.1) 0%, transparent 50%),
                  radial-gradient(circle at 80% 20%, rgba(0, 242, 254, 0.1) 0%, transparent 50%),
                  radial-gradient(circle at 40% 40%, rgba(102, 126, 234, 0.05) 0%, transparent 50%)
                `,
                pointerEvents: 'none',
                zIndex: 1,
              }} />
              
              {/* 网格背景 */}
              <div style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                backgroundImage: `
                  linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
                  linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px)
                `,
                backgroundSize: '20px 20px',
                pointerEvents: 'none',
                zIndex: 1,
              }} />
              
              {/* 页面内容 */}
              <div style={{ 
                position: 'relative', 
                zIndex: 2,
                minHeight: '100%',
                padding: '0'
              }}>
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/analysis" element={<Analysis />} />
                  <Route path="/news" element={<News />} />
                  <Route path="/alerts" element={<Alerts />} />
                  <Route path="/settings" element={<Settings />} />
                </Routes>
              </div>
            </Content>
          </Layout>
        </Layout>
      </Router>
    </ConfigProvider>
  );
};

export default App;