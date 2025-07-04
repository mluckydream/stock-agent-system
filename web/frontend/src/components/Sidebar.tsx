import React, { useState, useEffect } from 'react';
import { Layout, Menu, Button } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  BarChartOutlined,
  GlobalOutlined,
  BellOutlined,
  SettingOutlined,
  MenuUnfoldOutlined,
  MenuFoldOutlined
} from '@ant-design/icons';

const { Sider } = Layout;

interface SidebarProps {
  onCollapse?: (collapsed: boolean) => void;
}

const SidebarComponent: React.FC<SidebarProps> = ({ onCollapse }) => {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined style={{ fontSize: '18px' }} />,
      label: '仪表板',
    },
    {
      key: '/analysis',
      icon: <BarChartOutlined style={{ fontSize: '18px' }} />,
      label: '智能分析',
    },
    {
      key: '/news',
      icon: <GlobalOutlined style={{ fontSize: '18px' }} />,
      label: '新闻监控',
    },
    {
      key: '/alerts',
      icon: <BellOutlined style={{ fontSize: '18px' }} />,
      label: '提醒中心',
    },
    {
      key: '/settings',
      icon: <SettingOutlined style={{ fontSize: '18px' }} />,
      label: '系统设置',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
  };

  const handleCollapse = (collapsed: boolean) => {
    setCollapsed(collapsed);
    onCollapse?.(collapsed);
  };

  useEffect(() => {
    onCollapse?.(collapsed);
  }, [collapsed, onCollapse]);

  return (
    <Sider 
      collapsible 
      collapsed={collapsed} 
      onCollapse={handleCollapse}
      trigger={null}
      style={{
        overflow: 'hidden',
        height: '100vh',
        position: 'fixed',
        left: 0,
        top: 0,
        zIndex: 50,
        background: 'linear-gradient(180deg, #001529 0%, #002140 50%, #001529 100%)',
        boxShadow: '4px 0 20px rgba(0, 21, 41, 0.3)',
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
      }}
      width={240}
      collapsedWidth={64}
    >
      {/* Logo区域 */}
      <div style={{
        height: '64px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: collapsed ? 'center' : 'space-between',
        padding: collapsed ? '0' : '0 16px',
        background: 'rgba(255, 255, 255, 0.05)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
        backdropFilter: 'blur(10px)',
      }}>
        {!collapsed && (
          <div style={{ 
            color: 'white', 
            fontSize: '18px', 
            fontWeight: '600',
            background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text'
          }}>
            📊 股票AI系统
          </div>
        )}
        <Button
          type="text"
          icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
          onClick={() => handleCollapse(!collapsed)}
          style={{
            fontSize: '16px',
            width: 40,
            height: 40,
            color: 'rgba(255, 255, 255, 0.8)',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '1px solid rgba(255, 255, 255, 0.2)',
            borderRadius: '8px',
            backdropFilter: 'blur(10px)',
          }}
        />
      </div>

      {/* 菜单区域 */}
      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[location.pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        style={{ 
          borderRight: 0,
          background: 'transparent',
          paddingTop: '20px',
          paddingBottom: '20px',
        }}
        className="tech-menu"
      />

      {/* 底部装饰 */}
      <div style={{
        position: 'absolute',
        bottom: '20px',
        left: '50%',
        transform: 'translateX(-50%)',
        width: collapsed ? '32px' : '80%',
        height: '2px',
        background: 'linear-gradient(90deg, transparent 0%, #4facfe 50%, transparent 100%)',
        borderRadius: '1px',
        opacity: 0.6,
        transition: 'all 0.3s ease',
      }} />
    </Sider>
  );
};

export default SidebarComponent;