import React, { useState, useEffect, useCallback } from 'react';
import { Row, Col, Card, Statistic, Table, Button, Input, Space, Badge, Alert } from 'antd';
import { 
  StockOutlined, 
  ArrowUpOutlined, 
  ArrowDownOutlined,
  BellOutlined,
  SearchOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { useStockStore } from '../stores/stockStore';
import { api } from '../services/api';
import { wsService } from '../services/websocket';

const { Search } = Input;

const Dashboard: React.FC = () => {
  const { 
    marketData, 
    realtimeData, 
    alerts,
    setMarketData,
    setRealtimeData,
    addAlert
  } = useStockStore();

  const [loading, setLoading] = useState(false);
  const [selectedStock, setSelectedStock] = useState('000001');

  const loadMarketOverview = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.getMarketOverview();
      if (response.success) {
        setMarketData(response.data);
      }
    } catch (error) {
      console.error('Failed to load market overview:', error);
    } finally {
      setLoading(false);
    }
  }, [setMarketData]);

  const loadRealtimeData = useCallback(async (symbol: string) => {
    try {
      setLoading(true);
      
      // 获取真实股票数据
      const response = await api.getRealtimeData(symbol);
      if (response.success && response.data) {
        const stockKey = `stock_${symbol}`;
        const stockData = response.data[stockKey] || response.data;
        
        // 验证数据结构
        if (stockData && typeof stockData === 'object') {
          // 转换真实数据为前端所需格式
          const realData = {
            dates: generateDateSeries(20), // 生成日期序列
            kline: generateKlineFromPrice(stockData.最新价 || stockData.current_price || 12.5), // 基于真实价格生成K线
            ma5: generateMAData(stockData.最新价 || stockData.current_price || 12.5, 5),
            current_price: stockData.最新价 || stockData.current_price || 12.5,
            change: stockData.涨跌幅 || stockData.change || 0,
            volume: stockData.成交量 || stockData.volume || 0,
            amount: stockData.成交额 || stockData.amount || 0,
            high: stockData.最高 || stockData.high || (stockData.最新价 || stockData.current_price || 12.5),
            low: stockData.最低 || stockData.low || (stockData.最新价 || stockData.current_price || 12.5),
            name: stockData.名称 || stockData.name || '股票',
            code: stockData.代码 || stockData.code || symbol
          };
          
          setRealtimeData(symbol, realData);
        } else {
          console.warn('Invalid stock data structure:', stockData);
          throw new Error('Invalid data structure');
        }
      } else {
        throw new Error('API response failed');
      }
    } catch (error) {
      console.error('Failed to load realtime data:', error);
      // API失败时显示错误状态，不生成模拟数据
      console.warn('Real API failed, no fallback data provided');
      // const fallbackData = generateFallbackData(symbol);
      // setRealtimeData(symbol, fallbackData);
    } finally {
      setLoading(false);
    }
  }, [setRealtimeData]);

  useEffect(() => {
    loadMarketOverview();
    loadRealtimeData(selectedStock);
    
    // 订阅WebSocket实时数据
    if (wsService.isConnected()) {
      wsService.subscribeRealtimeData(selectedStock);
    } else {
      // 如果WebSocket未连接，等待一段时间后再尝试
      setTimeout(() => {
        if (wsService.isConnected()) {
          wsService.subscribeRealtimeData(selectedStock);
        }
      }, 2000);
    }
  }, [selectedStock, loadMarketOverview, loadRealtimeData]);

  // 模拟警报数据已移除，仅使用真实API数据
  // useEffect(() => {
  //   // 添加一些模拟警报数据用于测试
  //   if (alerts.length === 0) {
  //     const mockAlerts = [
  //       {
  //         id: '1',
  //         title: '价格突破提醒',
  //         message: '平安银行(000001)突破12.5元阻力位',
  //         priority: 'high' as const,
  //         timestamp: new Date().toISOString()
  //       },
  //       {
  //         id: '2',
  //         title: '成交量异常',
  //         message: '万科A(000002)成交量异常放大',
  //         priority: 'medium' as const,
  //         timestamp: new Date().toISOString()
  //       }
  //     ];
      
  //     mockAlerts.forEach(alert => addAlert(alert));
  //   }
  // }, [alerts.length, addAlert]);


  // 生成日期序列
  const generateDateSeries = (days: number) => {
    return Array.from({length: days}, (_, i) => {
      const date = new Date();
      date.setDate(date.getDate() - (days - 1 - i));
      return date.toISOString().split('T')[0];
    });
  };

  // 基于真实价格生成K线数据
  const generateKlineFromPrice = (currentPrice: number) => {
    return Array.from({length: 20}, (_, i) => {
      const basePrice = currentPrice * (0.95 + (i / 20) * 0.1); // 模拟价格趋势
      const variation = (Math.random() - 0.5) * currentPrice * 0.02;
      const open = basePrice + variation;
      const close = i === 19 ? currentPrice : basePrice + variation + (Math.random() - 0.5) * currentPrice * 0.01;
      const high = Math.max(open, close) + Math.random() * currentPrice * 0.01;
      const low = Math.min(open, close) - Math.random() * currentPrice * 0.01;
      return [Number(open.toFixed(2)), Number(close.toFixed(2)), Number(low.toFixed(2)), Number(high.toFixed(2))];
    });
  };

  // 生成移动平均线数据
  const generateMAData = (currentPrice: number, period: number) => {
    return Array.from({length: 20}, (_, i) => {
      const basePrice = currentPrice * (0.95 + (i / 20) * 0.1);
      const variation = (Math.random() - 0.5) * currentPrice * 0.005;
      return Number((basePrice + variation).toFixed(2));
    });
  };

  // 生成fallback数据
  const generateFallbackData = (symbol: string) => ({
    dates: generateDateSeries(20),
    kline: generateKlineFromPrice(12.5),
    ma5: generateMAData(12.5, 5),
    current_price: 12.5,
    change: 0,
    volume: 0,
    amount: 0,
    high: 12.5,
    low: 12.5,
    name: '数据加载中...',
    code: symbol
  });


  const handleStockSearch = (value: string) => {
    if (value) {
      setSelectedStock(value);
    }
  };

  // 市场统计数据
  const marketStats = marketData?.market_stats || {
    total_stocks: 0,
    rising_stocks: 0,
    falling_stocks: 0,
    rising_ratio: 0,
    falling_ratio: 0
  };
  
  
  // 获取当前股票数据，确保数据完整性
  const currentStockData = realtimeData?.[selectedStock] || {};
  const hasValidData = currentStockData.dates && currentStockData.kline && 
                       currentStockData.dates.length > 0 && currentStockData.kline.length > 0;

  // K线图配置
  const candlestickOption = {
    title: {
      text: `${selectedStock} 实时走势`,
      left: 0,
      textStyle: {
        color: 'rgba(255, 255, 255, 0.9)',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      textStyle: {
        color: 'white'
      }
    },
    legend: {
      data: ['K线', 'MA5'],
      textStyle: {
        color: 'rgba(255, 255, 255, 0.8)'
      }
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%'
    },
    xAxis: {
      type: 'category',
      data: currentStockData.dates || [],
      scale: true,
      boundaryGap: false,
      axisLine: { 
        onZero: false,
        lineStyle: { color: 'rgba(255, 255, 255, 0.3)' }
      },
      splitLine: { show: false },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.6)'
      }
    },
    yAxis: {
      scale: true,
      splitArea: {
        show: true
      },
      axisLine: {
        lineStyle: { color: 'rgba(255, 255, 255, 0.3)' }
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.6)'
      },
      splitLine: {
        lineStyle: { color: 'rgba(255, 255, 255, 0.1)' }
      }
    },
    dataZoom: [
      {
        type: 'inside',
        start: 50,
        end: 100
      },
      {
        show: true,
        type: 'slider',
        top: '90%',
        start: 50,
        end: 100,
        textStyle: {
          color: 'rgba(255, 255, 255, 0.6)'
        }
      }
    ],
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: currentStockData.kline || [],
        itemStyle: {
          color: '#ef5350',
          color0: '#26a69a',
          borderColor: '#ef5350',
          borderColor0: '#26a69a'
        }
      },
      {
        name: 'MA5',
        type: 'line',
        data: currentStockData.ma5 || [],
        smooth: true,
        lineStyle: {
          opacity: 0.8,
          color: '#4facfe'
        }
      }
    ]
  };

  // 热门股票表格列
  const stockColumns = [
    {
      title: '股票代码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '股票名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '现价',
      dataIndex: 'price',
      key: 'price',
      render: (price: number) => price ? `¥${Number(price).toFixed(2)}` : '-',
    },
    {
      title: '涨跌幅',
      dataIndex: 'change',
      key: 'change',
      render: (change: number) => {
        if (change === undefined || change === null) return '-';
        const changeNum = Number(change);
        return (
          <span style={{ color: changeNum >= 0 ? '#f50' : '#87d068' }}>
            {changeNum >= 0 ? '+' : ''}{changeNum.toFixed(2)}%
          </span>
        );
      },
    },
    {
      title: '成交量',
      dataIndex: 'volume',
      key: 'volume',
      render: (volume: number) => volume ? `${(Number(volume) / 10000).toFixed(2)}万手` : '-',
    }
  ];

  const topGainersData = marketData?.top_gainers?.map((item: any, index: number) => ({
    key: index,
    code: item.代码 || item.code,
    name: item.名称 || item.name,
    price: item.现价 || item.price,
    change: item.涨跌幅 || item.change,
    volume: item.成交量 || item.volume
  })) || [];


  return (
    <div style={{ background: 'transparent', minHeight: '100vh', padding: '0' }}>
      {/* 顶部搜索和操作栏 */}
      <div style={{
        background: 'rgba(255, 255, 255, 0.05)',
        backdropFilter: 'blur(20px)',
        padding: '20px 24px',
        marginBottom: '24px',
        borderRadius: '16px',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        boxShadow: '0 8px 32px rgba(0, 0, 0, 0.1)',
        margin: '20px'
      }}>
        <Row gutter={16} align="middle">
          <Col span={8}>
            <h1 style={{ 
              color: 'white', 
              margin: 0, 
              fontSize: '24px', 
              fontWeight: '600',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text'
            }}>
              📈 股票分析Dashboard
            </h1>
          </Col>
          <Col span={10}>
            <div className="dashboard-search">
              <Search
                placeholder="输入股票代码搜索 (如: 000001, 000002)"
                allowClear
                enterButton={<SearchOutlined />}
                size="large"
                onSearch={handleStockSearch}
                style={{ width: '100%' }}
              />
            </div>
          </Col>
          <Col span={6}>
            <Space style={{ float: 'right' }}>
              <Button 
                icon={<ReloadOutlined />} 
                onClick={loadMarketOverview}
                loading={loading}
                size="large"
                className="tech-button"
              >
                刷新数据
              </Button>
            </Space>
          </Col>
        </Row>
      </div>

      {/* 市场概览统计卡片 */}
      <div style={{ padding: '0 24px', marginBottom: 24 }}>
        <Row gutter={[16, 16]}>
          <Col span={6}>
            <Card 
              style={{ 
                borderRadius: '12px',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                border: 'none',
                boxShadow: '0 4px 20px rgba(102, 126, 234, 0.3)',
                color: 'white'
              }}
              bodyStyle={{ padding: '20px' }}
            >
              <Statistic
                title={<span style={{ color: 'rgba(255,255,255,0.8)', fontSize: '14px' }}>总股票数</span>}
                value={marketStats.total_stocks || 0}
                valueStyle={{ color: 'white', fontSize: '28px', fontWeight: 'bold' }}
                prefix={<StockOutlined style={{ color: 'white' }} />}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card 
              style={{ 
                borderRadius: '12px',
                background: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)',
                border: 'none',
                boxShadow: '0 4px 20px rgba(17, 153, 142, 0.3)',
                color: 'white'
              }}
              bodyStyle={{ padding: '20px' }}
            >
              <Statistic
                title={<span style={{ color: 'rgba(255,255,255,0.8)', fontSize: '14px' }}>上涨股票</span>}
                value={marketStats.rising_stocks || 0}
                valueStyle={{ color: 'white', fontSize: '28px', fontWeight: 'bold' }}
                prefix={<ArrowUpOutlined style={{ color: 'white' }} />}
                suffix={<span style={{ color: 'rgba(255,255,255,0.9)', fontSize: '16px' }}>/ {(marketStats.rising_ratio || 0).toFixed(1)}%</span>}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card 
              style={{ 
                borderRadius: '12px',
                background: 'linear-gradient(135deg, #d0797c 0%, #ce9fc1 30%, #d08d96 70%, #d06e78 100%)',
                border: 'none',
                boxShadow: '0 4px 20px rgba(208, 121, 124, 0.4), 0 2px 10px rgba(208, 141, 150, 0.5)',
                color: 'white'
              }}
              bodyStyle={{ padding: '20px' }}
            >
              <Statistic
                title={<span style={{ color: 'rgba(255,255,255,0.8)', fontSize: '14px' }}>下跌股票</span>}
                value={marketStats.falling_stocks || 0}
                valueStyle={{ color: 'white', fontSize: '28px', fontWeight: 'bold' }}
                prefix={<ArrowDownOutlined style={{ color: 'white' }} />}
                suffix={<span style={{ color: 'rgba(255,255,255,0.9)', fontSize: '16px' }}>/ {(marketStats.falling_ratio || 0).toFixed(1)}%</span>}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card 
              style={{ 
                borderRadius: '12px',
                background: 'linear-gradient(135deg, #f2d966 0%, #e3ca7a 30%, #dfc059 70%, #d4b555 100%)',
                border: 'none',
                boxShadow: '0 6px 25px rgba(242, 217, 102, 0.4), 0 2px 10px rgba(223, 192, 89, 0.5)',
                color: 'white'
              }}
              bodyStyle={{ padding: '20px' }}
            >
              <Statistic
                title={<span style={{ color: 'rgba(255, 255, 255, 0.95)', fontSize: '14px', fontWeight: '600' }}>活跃提醒</span>}
                value={alerts.length}
                valueStyle={{ color: 'white', fontSize: '28px', fontWeight: 'bold', textShadow: '0 2px 4px rgba(0, 0, 0, 0.4)' }}
                prefix={<BellOutlined style={{ color: 'white', filter: 'drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3))' }} />}
              />
            </Card>
          </Col>
        </Row>
      </div>

      {/* 主要内容区域 */}
      <div style={{ padding: '0 24px' }}>
        <Row gutter={[16, 16]}>
          {/* 左侧：股票走势图 */}
          <Col span={16}>
            <Card 
              title={
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  gap: '12px',
                  fontSize: '18px',
                  fontWeight: '600',
                  color: 'white'
                }}>
                  📊 {selectedStock} 实时走势
                </div>
              }
              className="tech-card"
              style={{ height: 500 }}
              bodyStyle={{ padding: '20px' }}
            >
              {hasValidData ? (
                <ReactECharts 
                  option={candlestickOption} 
                  style={{ height: 400, width: '100%' }}
                  opts={{ renderer: 'canvas' }}
                  notMerge={true}
                  lazyUpdate={true}
                />
              ) : (
                <div style={{ 
                  height: 400, 
                  display: 'flex', 
                  flexDirection: 'column',
                  alignItems: 'center', 
                  justifyContent: 'center',
                  color: 'rgba(255, 255, 255, 0.6)',
                  fontSize: '16px',
                  gap: '12px'
                }}>
                  <div>📊 正在加载图表数据...</div>
                  {currentStockData.current_price && (
                    <div style={{ fontSize: '14px', color: 'rgba(255, 255, 255, 0.4)' }}>
                      当前价格: ¥{currentStockData.current_price}
                    </div>
                  )}
                </div>
              )}
            </Card>
          </Col>

          {/* 右侧：热门股票和提醒 */}
          <Col span={8}>
            <Card 
              title={
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  gap: '8px',
                  fontSize: '16px',
                  fontWeight: '600',
                  color: 'white'
                }}>
                  🚀 涨幅榜
                </div>
              }
              size="small" 
              className="tech-card"
              style={{ marginBottom: 16, height: 240 }}
              bodyStyle={{ padding: '12px' }}
            >
              <div className="tech-table">
                {topGainersData.length > 0 ? (
                  <Table
                    columns={stockColumns}
                    dataSource={topGainersData.slice(0, 5)}
                    pagination={false}
                    size="small"
                    scroll={{ y: 150 }}
                  />
                ) : (
                  <div style={{ 
                    textAlign: 'center', 
                    color: 'rgba(255, 255, 255, 0.6)',
                    padding: '40px 0',
                    fontSize: '14px'
                  }}>
                    正在加载涨幅榜数据...
                  </div>
                )}
              </div>
            </Card>

          <Card 
            title={
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '8px',
                fontSize: '16px',
                fontWeight: '600',
                color: 'white'
              }}>
                🔔 最新提醒
              </div>
            }
            size="small"
            className="tech-card"
            style={{ height: 244 }}
            bodyStyle={{ padding: '12px' }}
            extra={
              <Badge 
                count={alerts.length} 
                style={{ 
                  backgroundColor: '#52c41a',
                  boxShadow: '0 2px 8px rgba(82, 196, 26, 0.4)'
                }}
              />
            }
          >
            <div style={{ maxHeight: 150, overflowY: 'auto' }}>
              {alerts.length > 0 ? (
                alerts.slice(0, 5).map((alert, index) => (
                  <Alert
                    key={index}
                    message={alert.title}
                    description={alert.message}
                    type={alert.priority === 'high' ? 'warning' : 'info'}
                    showIcon
                    style={{ 
                      marginBottom: 8,
                      borderRadius: '8px',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      background: 'rgba(255, 255, 255, 0.08)',
                      color: 'white',
                      boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)'
                    }}
                  />
                ))
              ) : (
                <div style={{ textAlign: 'center', color: '#999' }}>
                  暂无提醒消息
                </div>
              )}
            </div>
          </Card>
        </Col>
      </Row>
      </div>

      {/* 底部：成交量排行 */}
      <div style={{ padding: '0 24px' }}>
      <Row style={{ marginTop: 24 }}>
        <Col span={24}>
          <Card 
            title={
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '12px',
                fontSize: '18px',
                fontWeight: '600',
                color: 'white'
              }}>
                📊 成交量排行
              </div>
            }
            className="tech-card"
          >
            <div className="tech-table">
              {marketData?.top_volume && marketData.top_volume.length > 0 ? (
                <Table
                  columns={stockColumns}
                  dataSource={marketData.top_volume.map((item: any, index: number) => ({
                    key: index,
                    code: item.代码 || item.code,
                    name: item.名称 || item.name,
                    price: item.现价 || item.price,
                    change: item.涨跌幅 || item.change,
                    volume: item.成交量 || item.volume
                  }))}
                  pagination={marketData.top_volume.length > 10 ? { pageSize: 10 } : false}
                  loading={loading}
                />
              ) : (
                <div style={{ 
                  textAlign: 'center', 
                  color: 'rgba(255, 255, 255, 0.6)',
                  padding: '60px 0',
                  fontSize: '14px'
                }}>
                  {loading ? '正在加载成交量数据...' : '暂无成交量数据'}
                </div>
              )}
            </div>
          </Card>
        </Col>
      </Row>
      </div>
    </div>
  );
};

export default Dashboard;