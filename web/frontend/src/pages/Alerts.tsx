import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Table, 
  Button, 
  Modal, 
  Form, 
  Input, 
  Select, 
  InputNumber, 
  Switch, 
  Space, 
  Tag, 
  Popconfirm,
  Alert as AntAlert
} from 'antd';
import { 
  PlusOutlined, 
  DeleteOutlined, 
  EditOutlined, 
  BellOutlined,
  WarningOutlined
} from '@ant-design/icons';
import dayjs from 'dayjs';
import { useStockStore } from '../stores/stockStore';
import { api } from '../services/api';

const { Option } = Select;

interface AlertRule {
  id: string;
  symbol: string;
  alert_type: string;
  condition: Record<string, any>;
  priority: number;
  enabled: boolean;
  created_time: string;
}

interface AlertHistory {
  alert_id: string;
  symbol: string;
  title: string;
  message: string;
  priority: number;
  created_time: string;
  alert_type: string;
}

const Alerts: React.FC = () => {
  const { alerts } = useStockStore();
  
  const [alertRules, setAlertRules] = useState<AlertRule[]>([]);
  const [alertHistory, setAlertHistory] = useState<AlertHistory[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRule, setEditingRule] = useState<AlertRule | null>(null);
  const [form] = Form.useForm();

  useEffect(() => {
    loadAlertHistory();
  }, []);

  const loadAlertHistory = async () => {
    try {
      setLoading(true);
      const response = await api.getAlertHistory();
      
      if (response.success && response.data.alerts) {
        setAlertHistory(response.data.alerts);
      }
    } catch (error) {
      console.error('Failed to load alert history:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddRule = () => {
    setEditingRule(null);
    form.resetFields();
    setModalVisible(true);
  };

  const handleEditRule = (rule: AlertRule) => {
    setEditingRule(rule);
    form.setFieldsValue(rule);
    setModalVisible(true);
  };

  const handleDeleteRule = async (ruleId: string) => {
    // 这里应该调用删除API
    console.log('Delete rule:', ruleId);
  };

  const handleSubmitRule = async (values: any) => {
    try {
      const ruleData = {
        symbol: values.symbol,
        alert_type: values.alert_type,
        condition: values.condition || {},
        priority: values.priority,
        enabled: values.enabled
      };

      const response = await api.addAlertRule(ruleData);
      
      if (response.success) {
        setModalVisible(false);
        form.resetFields();
        // 刷新规则列表
        console.log('Rule added successfully');
      }
    } catch (error) {
      console.error('Failed to add alert rule:', error);
    }
  };

  const getPriorityColor = (priority: number) => {
    switch (priority) {
      case 1: return 'blue';
      case 2: return 'green';
      case 3: return 'orange';
      case 4: return 'red';
      default: return 'default';
    }
  };

  const getPriorityText = (priority: number) => {
    switch (priority) {
      case 1: return '低';
      case 2: return '中';
      case 3: return '高';
      case 4: return '紧急';
      default: return '未知';
    }
  };

  const getAlertTypeText = (type: string) => {
    switch (type) {
      case 'price_alert': return '价格提醒';
      case 'technical_signal': return '技术信号';
      case 'news_alert': return '新闻提醒';
      case 'risk_warning': return '风险预警';
      case 'opportunity': return '投资机会';
      default: return type;
    }
  };

  // 提醒规则表格列
  const ruleColumns = [
    {
      title: '股票代码',
      dataIndex: 'symbol',
      key: 'symbol',
    },
    {
      title: '提醒类型',
      dataIndex: 'alert_type',
      key: 'alert_type',
      render: (type: string) => getAlertTypeText(type),
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: number) => (
        <Tag color={getPriorityColor(priority)}>
          {getPriorityText(priority)}
        </Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'enabled',
      key: 'enabled',
      render: (enabled: boolean) => (
        <Tag color={enabled ? 'green' : 'red'}>
          {enabled ? '启用' : '禁用'}
        </Tag>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_time',
      key: 'created_time',
      render: (time: string) => dayjs(time).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: AlertRule) => (
        <Space>
          <Button
            type="link"
            icon={<EditOutlined />}
            onClick={() => handleEditRule(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个提醒规则吗？"
            onConfirm={() => handleDeleteRule(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button
              type="link"
              danger
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  // 提醒历史表格列
  const historyColumns = [
    {
      title: '股票代码',
      dataIndex: 'symbol',
      key: 'symbol',
    },
    {
      title: '提醒标题',
      dataIndex: 'title',
      key: 'title',
    },
    {
      title: '提醒内容',
      dataIndex: 'message',
      key: 'message',
      ellipsis: true,
    },
    {
      title: '类型',
      dataIndex: 'alert_type',
      key: 'alert_type',
      render: (type: string) => getAlertTypeText(type),
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: number) => (
        <Tag color={getPriorityColor(priority)}>
          {getPriorityText(priority)}
        </Tag>
      ),
    },
    {
      title: '触发时间',
      dataIndex: 'created_time',
      key: 'created_time',
      render: (time: string) => dayjs(time).format('MM-DD HH:mm'),
    },
  ];

  const renderConditionForm = (alertType: string) => {
    switch (alertType) {
      case 'price_alert':
        return (
          <>
            <Form.Item
              name={['condition', 'target_price']}
              label="目标价格"
              rules={[{ required: true, message: '请输入目标价格' }]}
            >
              <InputNumber
                placeholder="输入目标价格"
                style={{ width: '100%' }}
                precision={2}
              />
            </Form.Item>
            <Form.Item
              name={['condition', 'direction']}
              label="触发方向"
              rules={[{ required: true, message: '请选择触发方向' }]}
            >
              <Select placeholder="选择触发方向">
                <Option value="above">价格达到或超过</Option>
                <Option value="below">价格达到或低于</Option>
              </Select>
            </Form.Item>
          </>
        );
      
      case 'technical_signal':
        return (
          <>
            <Form.Item
              name={['condition', 'indicator']}
              label="技术指标"
              rules={[{ required: true, message: '请选择技术指标' }]}
            >
              <Select placeholder="选择技术指标">
                <Option value="rsi">RSI</Option>
                <Option value="macd">MACD</Option>
                <Option value="ma">移动平均线</Option>
              </Select>
            </Form.Item>
            <Form.Item
              name={['condition', 'threshold']}
              label="阈值"
              rules={[{ required: true, message: '请输入阈值' }]}
            >
              <InputNumber
                placeholder="输入阈值"
                style={{ width: '100%' }}
                precision={2}
              />
            </Form.Item>
          </>
        );
      
      default:
        return (
          <Form.Item
            name={['condition', 'keywords']}
            label="关键词"
          >
            <Select
              mode="tags"
              placeholder="输入关键词"
              style={{ width: '100%' }}
            />
          </Form.Item>
        );
    }
  };

  return (
    <div className="modern-page">
      {/* 页面标题 */}
      <div className="modern-header">
        <h1 className="modern-title">
          🔔 智能提醒中心
        </h1>
        <p className="modern-subtitle">
          AI驱动的股票提醒系统，实时监控价格变动、技术信号和新闻事件
        </p>
      </div>

      <div className="modern-content">
        {/* 实时提醒显示 */}
        {alerts.length > 0 && (
          <div className="modern-section">
            <h2 className="modern-section-title">
              ⚡ 实时提醒
            </h2>
            <Card className="tech-card">
              <div style={{ maxHeight: 300, overflowY: 'auto' }}>
                {alerts.slice(0, 5).map((alert, index) => (
                  <AntAlert
                    key={index}
                    message={alert.title}
                    description={alert.message}
                    type={alert.priority === 'high' ? 'warning' : 'info'}
                    showIcon
                    closable
                    style={{ 
                      marginBottom: 12,
                      background: 'rgba(255, 255, 255, 0.05)',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      borderRadius: '8px'
                    }}
                  />
                ))}
              </div>
            </Card>
          </div>
        )}

        {/* 提醒规则管理 */}
        <div className="modern-section">
          <h2 className="modern-section-title">
            ⚙️ 提醒规则管理
          </h2>
          <Card 
            className="tech-card"
            extra={
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={handleAddRule}
                className="tech-button"
              >
                添加规则
              </Button>
            }
          >
            <div className="tech-table">
              <Table
                columns={ruleColumns}
                dataSource={alertRules}
                loading={loading}
                pagination={{ pageSize: 10 }}
                rowKey="id"
              />
            </div>
          </Card>
        </div>

        {/* 提醒历史 */}
        <div className="modern-section">
          <h2 className="modern-section-title">
            📋 提醒历史
          </h2>
          <Card
            className="tech-card"
            extra={
              <Button
                icon={<BellOutlined />}
                onClick={loadAlertHistory}
                loading={loading}
                className="tech-button"
              >
                刷新历史
              </Button>
            }
          >
            <div className="tech-table">
              <Table
                columns={historyColumns}
                dataSource={alertHistory}
                loading={loading}
                pagination={{ 
                  pageSize: 20,
                  showSizeChanger: true,
                  showQuickJumper: true,
                  showTotal: (total, range) => 
                    `第 ${range[0]}-${range[1]} 条，共 ${total} 条提醒`,
                }}
                rowKey="alert_id"
              />
            </div>
          </Card>
        </div>
      </div>

      {/* 添加/编辑规则模态框 */}
      <Modal
        title={editingRule ? '编辑提醒规则' : '添加提醒规则'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        onOk={() => form.submit()}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmitRule}
          initialValues={{
            priority: 2,
            enabled: true
          }}
        >
          <Form.Item
            name="symbol"
            label="股票代码"
            rules={[{ required: true, message: '请输入股票代码' }]}
          >
            <Input placeholder="输入股票代码，如：000001" />
          </Form.Item>

          <Form.Item
            name="alert_type"
            label="提醒类型"
            rules={[{ required: true, message: '请选择提醒类型' }]}
          >
            <Select placeholder="选择提醒类型">
              <Option value="price_alert">价格提醒</Option>
              <Option value="technical_signal">技术信号</Option>
              <Option value="news_alert">新闻提醒</Option>
              <Option value="risk_warning">风险预警</Option>
              <Option value="opportunity">投资机会</Option>
            </Select>
          </Form.Item>

          <Form.Item shouldUpdate={(prevValues, currentValues) => 
            prevValues.alert_type !== currentValues.alert_type}>
            {({ getFieldValue }) => {
              const alertType = getFieldValue('alert_type');
              return alertType ? renderConditionForm(alertType) : null;
            }}
          </Form.Item>

          <Form.Item
            name="priority"
            label="优先级"
            rules={[{ required: true, message: '请选择优先级' }]}
          >
            <Select placeholder="选择优先级">
              <Option value={1}>低</Option>
              <Option value={2}>中</Option>
              <Option value={3}>高</Option>
              <Option value={4}>紧急</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="enabled"
            label="启用状态"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Alerts;