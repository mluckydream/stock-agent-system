import React, { useState } from 'react';
import { Card, Form, Input, Select, Switch, Button, Divider, Space, message } from 'antd';
import { SaveOutlined, ReloadOutlined } from '@ant-design/icons';

const { Option } = Select;

const Settings: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values: any) => {
    try {
      setLoading(true);
      // 这里应该调用保存设置的API
      console.log('Settings to save:', values);
      
      // 模拟保存
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      message.success('设置已保存');
    } catch (error) {
      message.error('保存设置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    form.resetFields();
    message.info('设置已重置');
  };

  return (
    <div className="modern-page">
      {/* 页面标题 */}
      <div className="modern-header">
        <h1 className="modern-title">
          ⚙️ 系统设置
        </h1>
        <p className="modern-subtitle">
          配置数据源、AI模型、通知方式和系统参数，个性化您的股票分析体验
        </p>
      </div>

      <div className="modern-content">
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSave}
          className="tech-form"
          initialValues={{
          // 数据源设置
          tushare_token: '',
          data_update_interval: 30,
          enable_realtime: true,
          
          // LLM设置
          llm_provider: 'openai',
          openai_api_key: '',
          anthropic_api_key: '',
          llm_model: 'gpt-4',
          temperature: 0.3,
          max_tokens: 2000,
          
          // 提醒设置
          enable_alerts: true,
          max_alerts_per_day: 50,
          alert_cooldown: 300,
          notification_channels: ['console'],
          
          // 新闻设置
          news_update_interval: 300,
          news_keywords: ['股市', 'A股', '政策'],
          enable_sentiment_analysis: true,
          
          // 系统设置
          log_level: 'INFO',
          auto_backup: true,
          theme: 'light'
        }}
      >
        {/* 数据源设置 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              📊 数据源设置
            </span>
          }
          style={{ marginBottom: 24 }}
        >
          <div className="tech-input">
            <Form.Item
              name="tushare_token"
              label="Tushare Token"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  用于获取股票数据的API密钥
                </span>
              }
            >
              <Input.Password placeholder="输入Tushare Token" />
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="data_update_interval"
              label="数据更新间隔（秒）"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  实时数据更新的时间间隔
                </span>
              }
            >
              <Select>
                <Option value={15}>15秒</Option>
                <Option value={30}>30秒</Option>
                <Option value={60}>1分钟</Option>
                <Option value={300}>5分钟</Option>
              </Select>
            </Form.Item>
          </div>

          <Form.Item
            name="enable_realtime"
            label="启用实时数据"
            valuePropName="checked"
          >
            <Switch 
              style={{
                background: 'rgba(255, 255, 255, 0.2)',
              }}
              checkedChildren="ON" 
              unCheckedChildren="OFF"
            />
          </Form.Item>
        </Card>

        {/* LLM设置 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              🤖 AI分析设置
            </span>
          }
          style={{ marginBottom: 24 }}
        >
          <div className="tech-select">
            <Form.Item
              name="llm_provider"
              label="LLM提供商"
              rules={[{ required: true, message: '请选择LLM提供商' }]}
            >
              <Select>
                <Option value="openai">OpenAI</Option>
                <Option value="anthropic">Anthropic</Option>
                <Option value="local">本地模型</Option>
              </Select>
            </Form.Item>
          </div>

          <Form.Item shouldUpdate={(prevValues, currentValues) => 
            prevValues.llm_provider !== currentValues.llm_provider}>
            {({ getFieldValue }) => {
              const provider = getFieldValue('llm_provider');
              
              if (provider === 'openai') {
                return (
                  <div className="tech-input">
                    <Form.Item
                      name="openai_api_key"
                      label="OpenAI API Key"
                      rules={[{ required: true, message: '请输入OpenAI API Key' }]}
                    >
                      <Input.Password placeholder="输入OpenAI API Key" />
                    </Form.Item>
                  </div>
                );
              }
              
              if (provider === 'anthropic') {
                return (
                  <div className="tech-input">
                    <Form.Item
                      name="anthropic_api_key"
                      label="Anthropic API Key"
                      rules={[{ required: true, message: '请输入Anthropic API Key' }]}
                    >
                      <Input.Password placeholder="输入Anthropic API Key" />
                    </Form.Item>
                  </div>
                );
              }
              
              return null;
            }}
          </Form.Item>

          <div className="tech-select">
            <Form.Item
              name="llm_model"
              label="模型选择"
            >
              <Select>
                <Option value="gpt-4">GPT-4</Option>
                <Option value="gpt-3.5-turbo">GPT-3.5 Turbo</Option>
                <Option value="claude-3">Claude-3</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="temperature"
              label="Temperature"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  控制生成文本的随机性，范围0-1
                </span>
              }
            >
              <Select>
                <Option value={0.1}>0.1 (保守)</Option>
                <Option value={0.3}>0.3 (平衡)</Option>
                <Option value={0.5}>0.5 (中等)</Option>
                <Option value={0.7}>0.7 (创新)</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="max_tokens"
              label="最大Token数"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  生成文本的最大长度
                </span>
              }
            >
              <Select>
                <Option value={1000}>1000</Option>
                <Option value={2000}>2000</Option>
                <Option value={4000}>4000</Option>
              </Select>
            </Form.Item>
          </div>
        </Card>

        {/* 提醒设置 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              🔔 提醒设置
            </span>
          }
          style={{ marginBottom: 24 }}
        >
          <Form.Item
            name="enable_alerts"
            label="启用提醒功能"
            valuePropName="checked"
          >
            <Switch 
              style={{ background: 'rgba(255, 255, 255, 0.2)' }}
              checkedChildren="ON" 
              unCheckedChildren="OFF"
            />
          </Form.Item>

          <div className="tech-select">
            <Form.Item
              name="max_alerts_per_day"
              label="每日最大提醒数"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  防止提醒过多影响用户体验
                </span>
              }
            >
              <Select>
                <Option value={20}>20条</Option>
                <Option value={50}>50条</Option>
                <Option value={100}>100条</Option>
                <Option value={200}>200条</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="alert_cooldown"
              label="提醒冷却期（秒）"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  同一规则触发的最小时间间隔
                </span>
              }
            >
              <Select>
                <Option value={60}>1分钟</Option>
                <Option value={300}>5分钟</Option>
                <Option value={600}>10分钟</Option>
                <Option value={1800}>30分钟</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="notification_channels"
              label="通知渠道"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  选择接收提醒的方式
                </span>
              }
            >
              <Select mode="multiple">
                <Option value="console">控制台</Option>
                <Option value="email">邮件</Option>
                <Option value="webhook">Webhook</Option>
                <Option value="sms">短信</Option>
              </Select>
            </Form.Item>
          </div>
        </Card>

        {/* 新闻设置 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              📰 新闻监控设置
            </span>
          }
          style={{ marginBottom: 24 }}
        >
          <div className="tech-select">
            <Form.Item
              name="news_update_interval"
              label="新闻更新间隔（秒）"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  抓取新闻的时间间隔
                </span>
              }
            >
              <Select>
                <Option value={300}>5分钟</Option>
                <Option value={600}>10分钟</Option>
                <Option value={1800}>30分钟</Option>
                <Option value={3600}>1小时</Option>
              </Select>
            </Form.Item>
          </div>

          <div className="tech-select">
            <Form.Item
              name="news_keywords"
              label="关注关键词"
              extra={
                <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                  新闻过滤的关键词列表
                </span>
              }
            >
              <Select mode="tags" placeholder="输入关键词">
                <Option value="股市">股市</Option>
                <Option value="A股">A股</Option>
                <Option value="政策">政策</Option>
                <Option value="经济">经济</Option>
                <Option value="央行">央行</Option>
                <Option value="证监会">证监会</Option>
              </Select>
            </Form.Item>
          </div>

          <Form.Item
            name="enable_sentiment_analysis"
            label="启用情绪分析"
            valuePropName="checked"
            extra={
              <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                自动分析新闻的情绪倾向
              </span>
            }
          >
            <Switch 
              style={{ background: 'rgba(255, 255, 255, 0.2)' }}
              checkedChildren="ON" 
              unCheckedChildren="OFF"
            />
          </Form.Item>
        </Card>

        {/* 系统设置 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              ⚙️ 系统设置
            </span>
          }
          style={{ marginBottom: 24 }}
        >
          <div className="tech-select">
            <Form.Item
              name="log_level"
              label="日志级别"
            >
              <Select>
                <Option value="DEBUG">DEBUG</Option>
                <Option value="INFO">INFO</Option>
                <Option value="WARNING">WARNING</Option>
                <Option value="ERROR">ERROR</Option>
              </Select>
            </Form.Item>
          </div>

          <Form.Item
            name="auto_backup"
            label="自动备份"
            valuePropName="checked"
            extra={
              <span style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                定期备份系统数据和配置
              </span>
            }
          >
            <Switch 
              style={{ background: 'rgba(255, 255, 255, 0.2)' }}
              checkedChildren="ON" 
              unCheckedChildren="OFF"
            />
          </Form.Item>

          <div className="tech-select">
            <Form.Item
              name="theme"
              label="界面主题"
            >
              <Select>
                <Option value="light">浅色主题</Option>
                <Option value="dark">深色主题</Option>
                <Option value="auto">跟随系统</Option>
              </Select>
            </Form.Item>
          </div>
        </Card>

        {/* 操作按钮 */}
        <Card 
          className="tech-card"
          title={
            <span style={{ color: 'rgba(255, 255, 255, 0.9)', fontSize: '18px', fontWeight: 600 }}>
              💾 保存配置
            </span>
          }
        >
          <Space size="large">
            <Button
              type="primary"
              icon={<SaveOutlined />}
              htmlType="submit"
              loading={loading}
              size="large"
              className="tech-button"
              style={{
                background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
                border: 'none',
                borderRadius: '8px',
                fontWeight: 600,
                padding: '12px 32px',
                height: 'auto',
                boxShadow: '0 4px 15px rgba(74, 172, 254, 0.3)'
              }}
            >
              保存设置
            </Button>
            <Button
              icon={<ReloadOutlined />}
              onClick={handleReset}
              size="large"
              className="tech-button"
              style={{
                padding: '12px 32px',
                height: 'auto'
              }}
            >
              重置设置
            </Button>
          </Space>
          
          <Divider style={{ borderColor: 'rgba(255, 255, 255, 0.1)', margin: '32px 0' }} />
          
          {/* 可视化提示信息 */}
          <div style={{ 
            background: 'rgba(74, 172, 254, 0.1)',
            border: '1px solid rgba(74, 172, 254, 0.2)',
            borderRadius: '12px',
            padding: '20px',
            marginTop: '24px'
          }}>
            <h4 style={{ 
              color: '#4facfe', 
              margin: '0 0 16px 0', 
              fontSize: '16px',
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}>
              💡 配置说明
            </h4>
            <div style={{ color: 'rgba(255, 255, 255, 0.8)', lineHeight: 1.6 }}>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '8px', 
                marginBottom: '8px' 
              }}>
                <span style={{ color: '#4facfe' }}>🔄</span>
                <span>修改设置后需要重启系统才能生效</span>
              </div>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '8px', 
                marginBottom: '8px' 
              }}>
                <span style={{ color: '#4facfe' }}>🔐</span>
                <span>API密钥将被安全加密存储</span>
              </div>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '8px' 
              }}>
                <span style={{ color: '#4facfe' }}>💾</span>
                <span>建议定期备份重要配置</span>
              </div>
            </div>
          </div>
        </Card>
      </Form>
      </div>
    </div>
  );
};

export default Settings;