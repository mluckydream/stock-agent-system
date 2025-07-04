import React from 'react';
import { Layout, Space, Badge, Button, Dropdown } from 'antd';
import { 
  BellOutlined, 
  SettingOutlined, 
  UserOutlined
} from '@ant-design/icons';
import type { MenuProps } from 'antd';
import { useStockStore } from '../stores/stockStore';

const { Header } = Layout;

const HeaderComponent: React.FC = () => {
  const { alerts, wsConnected } = useStockStore();

  const userMenuItems: MenuProps['items'] = [
    {
      key: 'profile',
      label: '个人资料',
      icon: <UserOutlined />,
    },
    {
      key: 'settings',
      label: '设置',
      icon: <SettingOutlined />,
    },
    {
      type: 'divider',
    },
    {
      key: 'logout',
      label: '退出登录',
    },
  ];

  const handleUserMenuClick: MenuProps['onClick'] = ({ key }) => {
    switch (key) {
      case 'profile':
        // 打开个人资料页面
        break;
      case 'settings':
        // 打开设置页面
        break;
      case 'logout':
        // 退出登录
        break;
    }
  };

  return (
    <Header 
      style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between',
        background: 'rgba(0, 21, 41, 0.8)',
        backdropFilter: 'blur(20px)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
        padding: '0 24px',
        height: '64px',
        boxShadow: '0 2px 20px rgba(0, 0, 0, 0.1)',
        position: 'relative',
        zIndex: 100
      }}
    >
      {/* 左侧：实时数据展示 */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        {/* <div >
          <span style={{ color: 'white', fontSize: '13px', fontWeight: '600' }}>
            🤖 AI智能分析系统
          </span>
        </div> */}
        
        {/* 系统状态指示器 */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          // padding: '4px 4px',
          // background: 'rgba(255, 255, 255, 0.05)',
          borderRadius: '12px',
          // border: '1px solid rgba(255, 255, 255, 0.15)'
        }}>
          <div style={{
            width: '8px',
            height: '5px',
            borderRadius: '50%',
            background: wsConnected ? '#52c41a' : '#ff4d4f',
            boxShadow: `0 0 6px ${wsConnected ? '#52c41a' : '#ff4d4f'}`,
            animation: wsConnected ? 'pulse 2s infinite' : 'none'
          }} />
          <span style={{ 
            color: 'rgba(255, 255, 255, 0.8)', 
            fontSize: '12px',
            fontWeight: '500'
          }}>
            {wsConnected ? '实时连接' : '连接断开'}
          </span>
        </div>
      </div>

      {/* 右侧：操作区域 */}
      <Space size="large">
        {/* 通知中心 */}
        <div style={{ position: 'relative' }}>
          <Badge 
            count={alerts.length} 
            size="small"
            style={{ 
              background: 'linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)',
              boxShadow: '0 2px 8px rgba(255, 107, 107, 0.4)'
            }}
          >
            <Button 
              type="text" 
              icon={<BellOutlined style={{ fontSize: '18px' }} />} 
              style={{ 
                color: 'rgba(255, 255, 255, 0.8)',
                background: 'rgba(255, 255, 255, 0.1)',
                border: '1px solid rgba(255, 255, 255, 0.2)',
                borderRadius: '8px',
                width: '40px',
                height: '40px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}
              onClick={() => {
                // 打开通知面板
                console.log('打开通知面板');
              }}
            />
          </Badge>
        </div>

        {/* 用户菜单 */}
        <Dropdown 
          menu={{ 
            items: userMenuItems, 
            onClick: handleUserMenuClick 
          }} 
          placement="bottomRight"
        >
          <Button 
            type="text" 
            icon={<UserOutlined style={{ fontSize: '16px' }} />} 
            style={{ 
              color: 'rgba(255, 255, 255, 0.8)',
              background: 'rgba(255, 255, 255, 0.1)',
              border: '1px solid rgba(255, 255, 255, 0.2)',
              borderRadius: '8px',
              height: '40px',
              padding: '0 16px',
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}
          >
            <span style={{ fontSize: '14px' }}>用户</span>
          </Button>
        </Dropdown>
      </Space>
    </Header>
  );
};

export default HeaderComponent;