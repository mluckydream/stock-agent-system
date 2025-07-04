import React, { useState, useEffect, useCallback } from 'react';
import { Card, List, Button, Input, Space, Select, Row, Col } from 'antd';
import { ReloadOutlined, SearchOutlined, LinkOutlined, ClockCircleOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import { useStockStore } from '../stores/stockStore';
import { api } from '../services/api';

const { Search } = Input;
const { Option } = Select;

const News: React.FC = () => {
  const { news, setNews } = useStockStore();
  
  const [loading, setLoading] = useState(false);
  const [keywords, setKeywords] = useState<string[]>(['股市', 'A股']);
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [searchKeyword, setSearchKeyword] = useState('');
  const [newsLimit] = useState(50);
  const [miningMode, setMiningMode] = useState(false);

  const loadLatestNews = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.getLatestNews(keywords);
      
      if (response.success && response.data.news) {
        let newsData = response.data.news;
        
        // 深度数据挖掘模式
        if (miningMode) {
          newsData = enhanceNewsWithMining(newsData);
        }
        
        // 限制新闻数量
        newsData = newsData.slice(0, newsLimit);
        
        setNews(newsData);
      }
    } catch (error) {
      console.error('Failed to load news:', error);
    } finally {
      setLoading(false);
    }
  }, [keywords, miningMode, newsLimit, setNews]);

  useEffect(() => {
    loadLatestNews();
  }, [loadLatestNews]);

  
  // 增强新闻数据挖掘功能
  const enhanceNewsWithMining = (newsData: any[]) => {
    return newsData.map(item => {
      // 关键词频率分析
      const keywordMatches = keywords.filter(keyword => 
        item.title.includes(keyword) || item.summary.includes(keyword)
      );
      
      // 影响力评分（基于标题关键词、情绪、时间等）
      let impactScore = 0;
      if (item.sentiment === 'positive') impactScore += 30;
      if (item.sentiment === 'negative') impactScore += 25;
      impactScore += keywordMatches.length * 10;
      
      // 热度分析（基于发布时间的新鲜度）
      const publishTime = new Date(item.publish_time);
      const hoursAgo = (Date.now() - publishTime.getTime()) / (1000 * 60 * 60);
      const freshness = Math.max(0, 100 - hoursAgo * 2); // 越新鲜分数越高
      
      return {
        ...item,
        keywordMatches,
        impactScore,
        freshness: Math.round(freshness),
        analysisDate: new Date().toISOString()
      };
    });
  };

  const handleSearch = (value: string) => {
    setSearchKeyword(value);
  };

  const handleKeywordChange = (value: string[]) => {
    setKeywords(value);
  };

  const handleCategoryChange = (value: string) => {
    setSelectedCategory(value);
  };

  // 过滤新闻
  const filteredNews = news.filter((item) => {
    const matchesSearch = !searchKeyword || 
      item.title.toLowerCase().includes(searchKeyword.toLowerCase()) ||
      item.summary.toLowerCase().includes(searchKeyword.toLowerCase());
    
    const matchesCategory = selectedCategory === 'all' || 
      item.category === selectedCategory;
    
    return matchesSearch && matchesCategory;
  });


  // 获取情绪标签文本
  const getSentimentText = (sentiment?: string) => {
    switch (sentiment) {
      case 'positive': return '利好';
      case 'negative': return '利空';
      case 'neutral': return '中性';
      default: return '未知';
    }
  };

  // 获取分类统计
  const categoryStats = news.reduce((acc: Record<string, number>, item) => {
    const category = item.category || '其他';
    acc[category] = (acc[category] || 0) + 1;
    return acc;
  }, {});
  
  // 深度数据分析
  const getNewsAnalytics = () => {
    if (news.length === 0) return null;
    
    // 情绪分析统计
    const sentimentStats = news.reduce((acc: Record<string, number>, item) => {
      const sentiment = item.sentiment || 'unknown';
      acc[sentiment] = (acc[sentiment] || 0) + 1;
      return acc;
    }, {});
    
    // 关键词热度分析
    const keywordHeatmap = keywords.reduce((acc: Record<string, number>, keyword) => {
      acc[keyword] = news.filter(item => 
        item.title.includes(keyword) || item.summary.includes(keyword)
      ).length;
      return acc;
    }, {});
    
    // 时间分布分析
    const timeDistribution = news.reduce((acc: Record<string, number>, item) => {
      const hour = new Date(item.publish_time).getHours();
      const timeSlot = `${hour}:00-${hour + 1}:00`;
      acc[timeSlot] = (acc[timeSlot] || 0) + 1;
      return acc;
    }, {});
    
    // 影响力评分（如果开启了挖掘模式）
    const avgImpactScore = miningMode && news.some(item => item.impactScore) ?
      news.reduce((sum, item) => sum + (item.impactScore || 0), 0) / news.length : 0;
    
    return {
      sentimentStats,
      keywordHeatmap,
      timeDistribution,
      avgImpactScore: Math.round(avgImpactScore),
      totalNews: news.length
    };
  };
  
  const analytics = getNewsAnalytics();

  return (
    <div className="modern-page">
      {/* 页面标题 */}
      <div className="modern-header">
        <h1 className="modern-title">
          📰 财经新闻监控
        </h1>
        <p className="modern-subtitle">
          实时财经新闻追踪，AI智能情绪分析，助您把握市场脉搏
        </p>
      </div>

      <div className="modern-content">
        {/* 搜索和过滤控件 */}
        <div className="modern-section">
          <h2 className="modern-section-title">
            🔍 新闻筛选
          </h2>
          <Card className="tech-card">
            <Row gutter={[24, 16]}>
              <Col span={8}>
                <div className="tech-search">
                  <label style={{ color: 'rgba(255, 255, 255, 0.8)', display: 'block', marginBottom: 8, fontWeight: 500 }}>
                    搜索新闻
                  </label>
                  <Search
                    placeholder="搜索新闻标题或内容..."
                    onSearch={handleSearch}
                    size="large"
                    style={{ width: '100%' }}
                    enterButton={<SearchOutlined />}
                  />
                </div>
              </Col>
              <Col span={6}>
                <div className="tech-select">
                  <label style={{ color: 'rgba(255, 255, 255, 0.8)', display: 'block', marginBottom: 8, fontWeight: 500 }}>
                    关键词筛选
                  </label>
                  <Select
                    mode="multiple"
                    placeholder="选择关键词"
                    value={keywords}
                    onChange={handleKeywordChange}
                    size="large"
                    style={{ width: '100%' }}
                  >
                    <Option value="股市">📈 股市</Option>
                    <Option value="A股">🇨🇳 A股</Option>
                    <Option value="政策">📋 政策</Option>
                    <Option value="经济">💰 经济</Option>
                    <Option value="央行">🏦 央行</Option>
                    <Option value="证监会">⚖️ 证监会</Option>
                  </Select>
                </div>
              </Col>
              <Col span={4}>
                <div className="tech-select">
                  <label style={{ color: 'rgba(255, 255, 255, 0.8)', display: 'block', marginBottom: 8, fontWeight: 500 }}>
                    新闻分类
                  </label>
                  <Select
                    placeholder="选择分类"
                    value={selectedCategory}
                    onChange={handleCategoryChange}
                    size="large"
                    style={{ width: '100%' }}
                  >
                    <Option value="all">📁 全部</Option>
                    {Object.entries(categoryStats).map(([category, count]) => (
                      <Option key={category} value={category}>
                        📂 {category} ({count})
                      </Option>
                    ))}
                  </Select>
                </div>
              </Col>
              {/* <Col span={4}>
                <div className="tech-select">
                  <label style={{ color: 'rgba(255, 255, 255, 0.8)', display: 'block', marginBottom: 8, fontWeight: 500 }}>
                    数据挖掘
                  </label>
                  <Select
                    value={miningMode ? 'deep' : 'normal'}
                    onChange={(value) => setMiningMode(value === 'deep')}
                    size="large"
                    style={{ width: '100%' }}
                  >
                    <Option value="normal">🔍 标准模式</Option>
                    <Option value="deep">⚡ 深度挖掘</Option>
                  </Select>
                </div>
              </Col> */}
              <Col span={4}>
                <div style={{ marginTop: 32 }}>
                  <Button
                    type="primary"
                    icon={<ReloadOutlined />}
                    onClick={loadLatestNews}
                    loading={loading}
                    size="large"
                    className="tech-button"
                    style={{ width: '100%' }}
                  >
                    {miningMode ? '深度挖掘' : '刷新新闻'}
                  </Button>
                </div>
              </Col>
            </Row>
          </Card>
        </div>

        {/* 新闻统计 */}
        <div className="modern-section">
          <h2 className="modern-section-title">
            📊 {miningMode ? '深度数据挖掘分析' : '数据统计'}
          </h2>
          <Row gutter={24}>
            <Col span={6}>
              <div className="tech-stat-card">
                <div className="tech-stat-value">
                  {filteredNews.length}
                </div>
                <div className="tech-stat-label">📑 总新闻数</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="tech-stat-card">
                <div className="tech-stat-value" style={{ color: '#52c41a' }}>
                  {filteredNews.filter(item => item.sentiment === 'positive').length}
                </div>
                <div className="tech-stat-label">📈 利好消息</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="tech-stat-card">
                <div className="tech-stat-value" style={{ color: '#ff4d4f' }}>
                  {filteredNews.filter(item => item.sentiment === 'negative').length}
                </div>
                <div className="tech-stat-label">📉 利空消息</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="tech-stat-card">
                <div className="tech-stat-value" style={{ color: miningMode ? '#4facfe' : '#faad14' }}>
                  {miningMode ? (analytics?.avgImpactScore || 0) : Object.keys(categoryStats).length}
                </div>
                <div className="tech-stat-label">{miningMode ? '⚡ 平均影响力' : '📂 新闻分类'}</div>
              </div>
            </Col>
          </Row>
          
          {/* 深度挖掘模式下的额外分析 */}
          {miningMode && analytics && (
            <div style={{ marginTop: 24 }}>
              <Row gutter={24}>
                <Col span={12}>
                  <Card className="tech-card" title="🔥 关键词热度分析">
                    <div style={{ maxHeight: 200, overflowY: 'auto' }}>
                      {Object.entries(analytics.keywordHeatmap).map(([keyword, count]) => (
                        <div key={keyword} style={{ 
                          display: 'flex', 
                          justifyContent: 'space-between', 
                          alignItems: 'center',
                          padding: '8px 0',
                          borderBottom: '1px solid rgba(255, 255, 255, 0.05)'
                        }}>
                          <span style={{ color: 'rgba(255, 255, 255, 0.8)' }}>🔑 {keyword}</span>
                          <div className="tech-tag">{count} 次</div>
                        </div>
                      ))}
                    </div>
                  </Card>
                </Col>
                <Col span={12}>
                  <Card className="tech-card" title="📈 情绪分布">
                    <div style={{ maxHeight: 200, overflowY: 'auto' }}>
                      {Object.entries(analytics.sentimentStats).map(([sentiment, count]) => (
                        <div key={sentiment} style={{ 
                          display: 'flex', 
                          justifyContent: 'space-between', 
                          alignItems: 'center',
                          padding: '8px 0',
                          borderBottom: '1px solid rgba(255, 255, 255, 0.05)'
                        }}>
                          <span style={{ color: 'rgba(255, 255, 255, 0.8)' }}>
                            {sentiment === 'positive' ? '📈 利好' : 
                             sentiment === 'negative' ? '📉 利空' : 
                             sentiment === 'neutral' ? '📊 中性' : '❓ 未知'}
                          </span>
                          <div className="tech-tag" style={{
                            background: sentiment === 'positive' ? 'rgba(82, 196, 26, 0.2)' :
                                       sentiment === 'negative' ? 'rgba(255, 77, 79, 0.2)' :
                                       'rgba(74, 172, 254, 0.2)'
                          }}>
                            {count} 条 ({Math.round((count / analytics.totalNews) * 100)}%)
                          </div>
                        </div>
                      ))}
                    </div>
                  </Card>
                </Col>
              </Row>
            </div>
          )}
        </div>

        {/* 新闻列表 */}
        <div className="modern-section">
          <h2 className="modern-section-title">
            📰 最新财经新闻 ({filteredNews.length})
          </h2>
          <Card className="tech-card">
            {filteredNews.length > 0 ? (
              <List
                loading={loading}
                itemLayout="vertical"
                size="large"
                pagination={{
                  onChange: (page) => {
                    console.log(page);
                  },
                  pageSize: 10,
                  total: filteredNews.length,
                  showSizeChanger: true,
                  showQuickJumper: true,
                  showTotal: (total, range) => 
                    `第 ${range[0]}-${range[1]} 条，共 ${total} 条新闻`,
                  style: { color: 'rgba(255, 255, 255, 0.8)' }
                }}
                dataSource={filteredNews}
                renderItem={(item, index) => (
                  <List.Item
                    key={index}
                    style={{
                      borderBottom: '1px solid rgba(255, 255, 255, 0.05)',
                      padding: '20px 0',
                      transition: 'all 0.3s ease'
                    }}
                    actions={[
                      <Space style={{ color: 'rgba(255, 255, 255, 0.6)' }}>
                        <ClockCircleOutlined />
                        {dayjs(item.publish_time).format('MM-DD HH:mm')}
                      </Space>,
                      item.link && (
                        <Button 
                          type="link" 
                          icon={<LinkOutlined />}
                          onClick={() => window.open(item.link, '_blank')}
                          className="tech-button"
                          size="small"
                          style={{ color: '#4facfe' }}
                        >
                          查看原文
                        </Button>
                      )
                    ]}
                    extra={
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ marginBottom: 8 }}>
                          <div className="tech-tag">
                            📡 {item.source}
                          </div>
                        </div>
                        {item.category && (
                          <div style={{ marginBottom: 8 }}>
                            <div className="tech-tag">
                              📂 {item.category}
                            </div>
                          </div>
                        )}
                        {miningMode && item.impactScore && (
                          <div style={{ marginBottom: 8 }}>
                            <div className="tech-tag" style={{
                              background: item.impactScore > 50 ? 'rgba(255, 193, 7, 0.2)' : 'rgba(74, 172, 254, 0.2)',
                              borderColor: item.impactScore > 50 ? 'rgba(255, 193, 7, 0.4)' : 'rgba(74, 172, 254, 0.4)'
                            }}>
                              ⚡ 影响力: {item.impactScore}
                            </div>
                          </div>
                        )}
                        {miningMode && item.freshness && (
                          <div style={{ marginBottom: 8 }}>
                            <div className="tech-tag" style={{
                              background: item.freshness > 80 ? 'rgba(82, 196, 26, 0.2)' : 'rgba(255, 193, 7, 0.2)',
                              borderColor: item.freshness > 80 ? 'rgba(82, 196, 26, 0.4)' : 'rgba(255, 193, 7, 0.4)'
                            }}>
                              🔥 新鲜度: {item.freshness}%
                            </div>
                          </div>
                        )}
                        {item.sentiment && (
                          <div>
                            <div 
                              className="tech-tag"
                              style={{
                                background: item.sentiment === 'positive' ? 'rgba(82, 196, 26, 0.2)' :
                                           item.sentiment === 'negative' ? 'rgba(255, 77, 79, 0.2)' :
                                           'rgba(74, 172, 254, 0.2)',
                                borderColor: item.sentiment === 'positive' ? 'rgba(82, 196, 26, 0.4)' :
                                            item.sentiment === 'negative' ? 'rgba(255, 77, 79, 0.4)' :
                                            'rgba(74, 172, 254, 0.4)'
                              }}
                            >
                              {item.sentiment === 'positive' ? '📈' : 
                               item.sentiment === 'negative' ? '📉' : '📊'} {getSentimentText(item.sentiment)}
                            </div>
                          </div>
                        )}
                      </div>
                    }
                  >
                    <List.Item.Meta
                      title={
                        <a 
                          href={item.link} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          style={{ 
                            color: 'rgba(255, 255, 255, 0.9)',
                            textDecoration: 'none',
                            fontSize: '16px',
                            fontWeight: 500,
                            lineHeight: 1.4,
                            transition: 'color 0.3s ease'
                          }}
                          onMouseEnter={(e) => (e.target as HTMLElement).style.color = '#4facfe'}
                          onMouseLeave={(e) => (e.target as HTMLElement).style.color = 'rgba(255, 255, 255, 0.9)'}
                        >
                          {item.title}
                        </a>
                      }
                      description={
                        <div style={{ 
                          color: 'rgba(255, 255, 255, 0.7)',
                          lineHeight: 1.6,
                          marginTop: 8,
                          display: '-webkit-box',
                          WebkitLineClamp: 3,
                          WebkitBoxOrient: 'vertical',
                          overflow: 'hidden'
                        }}>
                          {item.summary || '📝 暂无摘要信息'}
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <div style={{ 
                textAlign: 'center', 
                padding: 80,
                color: 'rgba(255, 255, 255, 0.6)'
              }}>
                <div style={{ fontSize: '64px', marginBottom: 24 }}>📰</div>
                <div style={{ fontSize: '18px', marginBottom: 8 }}>
                  {loading ? (miningMode ? '正在进行深度数据挖掘...' : '正在加载最新财经新闻...') : '暂无新闻数据'}
                </div>
                <div style={{ fontSize: '14px' }}>
                  {!loading && (miningMode ? '请启用深度挖掘模式获取更多分析' : '请点击刷新按钮获取最新新闻')}
                </div>
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
};

export default News;