"""
新闻监控Agent
负责监控财经新闻、政策信息和市场舆情
"""
import asyncio
import aiohttp
from typing import Dict, Any, List
from datetime import datetime, timedelta
import feedparser
import re
import logging
from bs4 import BeautifulSoup

from ..base_agent import BaseAgent, AgentResult

class NewsAgent(BaseAgent):
    """新闻监控Agent"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("NewsAgent", config)
        self.news_sources = config.get("news_sources", self._get_default_sources())
        self.keywords = config.get("keywords", ["股市", "A股", "政策", "经济"])
        self.update_interval = config.get("update_interval", 300)  # 5分钟
        self.max_news_per_source = config.get("max_news_per_source", 20)
        self.news_cache = []
        self.running = False
        
    async def initialize(self) -> bool:
        """初始化新闻监控Agent"""
        try:
            self.logger.info("Initializing NewsAgent...")
            
            # 测试网络连接
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get("https://httpbin.org/status/200", timeout=5) as response:
                        if response.status == 200:
                            self.logger.info("Network connection test passed")
                except:
                    self.logger.warning("Network connection test failed, continuing anyway")
            
            self.status = "ready"
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize NewsAgent: {e}")
            self.status = "error"
            return False
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理新闻监控请求"""
        start_time = datetime.now()
        task_id = input_data.get("task_id", f"news_{int(start_time.timestamp())}")
        
        try:
            request_type = input_data.get("type", "fetch_news")
            
            if request_type == "fetch_news":
                result_data = await self._fetch_latest_news(input_data)
            elif request_type == "search_news":
                result_data = await self._search_news(input_data)
            elif request_type == "sentiment_analysis":
                result_data = await self._analyze_news_sentiment(input_data)
            elif request_type == "policy_monitor":
                result_data = await self._monitor_policy_news(input_data)
            else:
                raise ValueError(f"Unknown request type: {request_type}")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="success",
                data=result_data,
                timestamp=datetime.now(),
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Error in news monitoring: {e}")
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="error",
                data={"error": str(e)},
                timestamp=datetime.now(),
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _fetch_latest_news(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """获取最新新闻"""
        try:
            all_news = []
            source_results = {}
            
            # 并发获取各个新闻源
            tasks = []
            for source_name, source_config in self.news_sources.items():
                tasks.append(self._fetch_from_source(source_name, source_config))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, (source_name, source_config) in enumerate(self.news_sources.items()):
                result = results[i]
                if isinstance(result, Exception):
                    self.logger.error(f"Error fetching from {source_name}: {result}")
                    source_results[source_name] = {"error": str(result), "count": 0}
                else:
                    news_list = result or []
                    all_news.extend(news_list)
                    source_results[source_name] = {"count": len(news_list), "status": "success"}
            
            # 按时间排序
            all_news.sort(key=lambda x: x.get("publish_time", ""), reverse=True)
            
            # 去重和过滤
            unique_news = self._deduplicate_news(all_news)
            filtered_news = self._filter_relevant_news(unique_news, input_data.get("keywords", self.keywords))
            
            # 更新缓存
            self.news_cache = filtered_news[:100]  # 保留最新100条
            
            return {
                "news": filtered_news,
                "total_count": len(filtered_news),
                "source_results": source_results,
                "fetch_time": datetime.now().isoformat(),
                "keywords_used": input_data.get("keywords", self.keywords)
            }
            
        except Exception as e:
            self.logger.error(f"Error fetching latest news: {e}")
            return {"error": str(e)}
    
    async def _fetch_from_source(self, source_name: str, source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """从单个新闻源获取新闻"""
        try:
            source_type = source_config.get("type", "rss")
            
            if source_type == "rss":
                return await self._fetch_rss_news(source_name, source_config)
            elif source_type == "api":
                return await self._fetch_api_news(source_name, source_config)
            elif source_type == "scrape":
                return await self._scrape_web_news(source_name, source_config)
            else:
                self.logger.warning(f"Unknown source type: {source_type}")
                return []
                
        except Exception as e:
            self.logger.error(f"Error fetching from {source_name}: {e}")
            return []
    
    async def _fetch_rss_news(self, source_name: str, source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """从RSS源获取新闻"""
        try:
            rss_url = source_config["url"]
            
            async with aiohttp.ClientSession() as session:
                async with session.get(rss_url, timeout=10) as response:
                    if response.status != 200:
                        return []
                    
                    content = await response.text()
                    
            # 解析RSS
            feed = feedparser.parse(content)
            news_list = []
            
            for entry in feed.entries[:self.max_news_per_source]:
                news_item = {
                    "source": source_name,
                    "title": entry.get("title", ""),
                    "summary": entry.get("summary", ""),
                    "link": entry.get("link", ""),
                    "publish_time": self._parse_publish_time(entry.get("published", "")),
                    "author": entry.get("author", ""),
                    "category": source_config.get("category", "财经")
                }
                
                # 提取正文（如果有的话）
                if hasattr(entry, 'content') and entry.content:
                    news_item["content"] = entry.content[0].value if entry.content else ""
                
                news_list.append(news_item)
            
            return news_list
            
        except Exception as e:
            self.logger.error(f"Error fetching RSS from {source_name}: {e}")
            return []
    
    async def _fetch_api_news(self, source_name: str, source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """从API获取新闻"""
        try:
            api_url = source_config["url"]
            headers = source_config.get("headers", {})
            params = source_config.get("params", {})
            
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url, headers=headers, params=params, timeout=10) as response:
                    if response.status != 200:
                        return []
                    
                    data = await response.json()
                    
            # 根据API格式解析数据
            news_list = []
            items = data.get(source_config.get("data_path", "articles"), [])
            
            for item in items[:self.max_news_per_source]:
                news_item = {
                    "source": source_name,
                    "title": item.get("title", ""),
                    "summary": item.get("description", ""),
                    "content": item.get("content", ""),
                    "link": item.get("url", ""),
                    "publish_time": self._parse_publish_time(item.get("publishedAt", "")),
                    "author": item.get("author", ""),
                    "category": source_config.get("category", "财经")
                }
                news_list.append(news_item)
            
            return news_list
            
        except Exception as e:
            self.logger.error(f"Error fetching API from {source_name}: {e}")
            return []
    
    async def _scrape_web_news(self, source_name: str, source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """爬取网页新闻"""
        try:
            url = source_config["url"]
            selectors = source_config.get("selectors", {})
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    if response.status != 200:
                        return []
                    
                    html = await response.text()
            
            soup = BeautifulSoup(html, 'html.parser')
            news_list = []
            
            # 使用CSS选择器提取新闻
            title_selector = selectors.get("title", "h2 a, h3 a")
            link_selector = selectors.get("link", "h2 a, h3 a")
            time_selector = selectors.get("time", ".time, .date")
            
            titles = soup.select(title_selector)
            
            for i, title_elem in enumerate(titles[:self.max_news_per_source]):
                news_item = {
                    "source": source_name,
                    "title": title_elem.get_text().strip(),
                    "link": title_elem.get("href", ""),
                    "summary": "",
                    "publish_time": "",
                    "category": source_config.get("category", "财经")
                }
                
                # 补全链接
                if news_item["link"] and not news_item["link"].startswith("http"):
                    base_url = source_config.get("base_url", url)
                    news_item["link"] = base_url + news_item["link"]
                
                news_list.append(news_item)
            
            return news_list
            
        except Exception as e:
            self.logger.error(f"Error scraping from {source_name}: {e}")
            return []
    
    async def _search_news(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """搜索特定关键词的新闻"""
        try:
            keywords = input_data.get("keywords", [])
            time_range = input_data.get("time_range", "24h")  # 24h, 7d, 30d
            
            # 从缓存中搜索
            filtered_news = []
            
            for news in self.news_cache:
                # 检查关键词匹配
                text_to_search = f"{news.get('title', '')} {news.get('summary', '')}"
                
                if any(keyword in text_to_search for keyword in keywords):
                    # 检查时间范围
                    if self._is_within_time_range(news.get("publish_time", ""), time_range):
                        filtered_news.append(news)
            
            return {
                "news": filtered_news,
                "total_count": len(filtered_news),
                "search_keywords": keywords,
                "time_range": time_range,
                "search_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _analyze_news_sentiment(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析新闻情绪"""
        try:
            news_list = input_data.get("news", self.news_cache[:20])
            
            sentiment_results = []
            overall_sentiment = {"positive": 0, "negative": 0, "neutral": 0}
            
            for news in news_list:
                # 简单的情绪分析
                sentiment = self._analyze_text_sentiment(news.get("title", "") + " " + news.get("summary", ""))
                
                sentiment_results.append({
                    "title": news.get("title", ""),
                    "sentiment": sentiment,
                    "confidence": 0.7  # 模拟置信度
                })
                
                overall_sentiment[sentiment] += 1
            
            # 计算总体情绪
            total_news = len(sentiment_results)
            if total_news > 0:
                sentiment_percentages = {
                    "positive": overall_sentiment["positive"] / total_news * 100,
                    "negative": overall_sentiment["negative"] / total_news * 100,
                    "neutral": overall_sentiment["neutral"] / total_news * 100
                }
            else:
                sentiment_percentages = {"positive": 0, "negative": 0, "neutral": 0}
            
            return {
                "sentiment_analysis": sentiment_results,
                "overall_sentiment": sentiment_percentages,
                "total_analyzed": total_news,
                "analysis_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _monitor_policy_news(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """监控政策相关新闻"""
        try:
            policy_keywords = ["央行", "证监会", "银保监会", "发改委", "财政部", "政策", "法规", "监管"]
            
            # 从缓存中筛选政策相关新闻
            policy_news = []
            
            for news in self.news_cache:
                text_to_search = f"{news.get('title', '')} {news.get('summary', '')}"
                
                if any(keyword in text_to_search for keyword in policy_keywords):
                    # 添加政策相关性评分
                    relevance_score = sum(1 for keyword in policy_keywords if keyword in text_to_search)
                    news_copy = news.copy()
                    news_copy["policy_relevance_score"] = relevance_score
                    policy_news.append(news_copy)
            
            # 按相关性排序
            policy_news.sort(key=lambda x: x.get("policy_relevance_score", 0), reverse=True)
            
            return {
                "policy_news": policy_news,
                "total_count": len(policy_news),
                "monitored_keywords": policy_keywords,
                "monitor_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _deduplicate_news(self, news_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重新闻"""
        seen_titles = set()
        unique_news = []
        
        for news in news_list:
            title = news.get("title", "").strip()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        
        return unique_news
    
    def _filter_relevant_news(self, news_list: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """过滤相关新闻"""
        if not keywords:
            return news_list
        
        relevant_news = []
        
        for news in news_list:
            text_to_search = f"{news.get('title', '')} {news.get('summary', '')}".lower()
            
            if any(keyword.lower() in text_to_search for keyword in keywords):
                relevant_news.append(news)
        
        return relevant_news
    
    def _analyze_text_sentiment(self, text: str) -> str:
        """简单的文本情绪分析"""
        positive_words = ["上涨", "增长", "利好", "回升", "突破", "强势", "乐观", "积极"]
        negative_words = ["下跌", "下降", "利空", "暴跌", "破位", "疲软", "悲观", "风险"]
        
        text_lower = text.lower()
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    def _parse_publish_time(self, time_str: str) -> str:
        """解析发布时间"""
        try:
            if not time_str:
                return datetime.now().isoformat()
            
            # 尝试解析各种时间格式
            import dateutil.parser
            parsed_time = dateutil.parser.parse(time_str)
            return parsed_time.isoformat()
            
        except:
            return datetime.now().isoformat()
    
    def _is_within_time_range(self, publish_time: str, time_range: str) -> bool:
        """检查是否在时间范围内"""
        try:
            if not publish_time:
                return True
            
            from dateutil.parser import parse
            pub_time = parse(publish_time)
            now = datetime.now(pub_time.tzinfo) if pub_time.tzinfo else datetime.now()
            
            if time_range == "24h":
                return (now - pub_time).total_seconds() <= 24 * 3600
            elif time_range == "7d":
                return (now - pub_time).days <= 7
            elif time_range == "30d":
                return (now - pub_time).days <= 30
            else:
                return True
                
        except:
            return True
    
    def _get_default_sources(self) -> Dict[str, Dict[str, Any]]:
        """获取默认新闻源配置"""
        return {
            "sina_finance": {
                "type": "rss",
                "url": "https://feed.sina.com.cn/api/roll/get?pageid=153&lid=1686&k=&num=50&page=1",
                "category": "财经",
                "encoding": "utf-8"
            },
            "eastmoney": {
                "type": "scrape",
                "url": "https://finance.eastmoney.com/news/",
                "base_url": "https://finance.eastmoney.com",
                "selectors": {
                    "title": ".news-item h3 a",
                    "link": ".news-item h3 a",
                    "time": ".news-item .time"
                },
                "category": "财经"
            },
            "cnstock": {
                "type": "scrape",
                "url": "https://news.cnstock.com/",
                "base_url": "https://news.cnstock.com",
                "selectors": {
                    "title": ".tit a",
                    "link": ".tit a"
                },
                "category": "证券"
            }
        }
    
    async def start_monitoring(self):
        """启动新闻监控"""
        self.running = True
        self.logger.info("Starting news monitoring...")
        
        while self.running:
            try:
                # 获取最新新闻
                result = await self._fetch_latest_news({})
                
                if "news" in result and result["news"]:
                    # 发送重要新闻到其他Agent
                    important_news = [n for n in result["news"][:5]]  # 前5条
                    
                    await self.send_message(
                        receiver="AnalystAgent",
                        message_type="news_update",
                        content={"news": important_news},
                        priority=2
                    )
                
                await asyncio.sleep(self.update_interval)
                
            except Exception as e:
                self.logger.error(f"Error in news monitoring loop: {e}")
                await asyncio.sleep(60)  # 错误时等待更长时间
    
    async def stop_monitoring(self):
        """停止新闻监控"""
        self.running = False
        self.logger.info("Stopping news monitoring...")
    
    async def cleanup(self) -> bool:
        """清理资源"""
        try:
            await self.stop_monitoring()
            self.news_cache.clear()
            self.status = "stopped"
            return True
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
            return False