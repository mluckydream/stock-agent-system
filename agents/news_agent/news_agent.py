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
        self.max_news_per_source = config.get("max_news_per_source", 50)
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
            
            # 增加内容概况
            enhanced_news = await self._enhance_news_with_summary(filtered_news)
            
            # 更新缓存
            self.news_cache = enhanced_news[:200]  # 保留最新200条
            
            return {
                "news": enhanced_news,
                "total_count": len(enhanced_news),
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
            # elif source_type == "mock":
            #     return await self._generate_mock_news(source_name, source_config)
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
    
    async def _enhance_news_with_summary(self, news_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """增强新闻数据，添加内容概况"""
        enhanced_news = []
        
        for news in news_list:
            enhanced_item = news.copy()
            
            # 生成内容概况
            title = news.get("title", "")
            content = news.get("content", "")
            summary = news.get("summary", "")
            
            # 智能摘要生成
            full_text = f"{title} {content} {summary}"
            enhanced_item["content_summary"] = self._generate_smart_summary(full_text)
            
            # 添加关键词提取
            enhanced_item["keywords"] = self._extract_keywords(full_text)
            
            # 添加影响评分
            enhanced_item["impact_score"] = self._calculate_impact_score(enhanced_item)
            
            # 添加情绪分析
            enhanced_item["sentiment"] = self._analyze_text_sentiment(full_text)
            enhanced_item["sentiment_score"] = self._calculate_sentiment_score(full_text)
            
            # 添加相关性标签
            enhanced_item["relevance_tags"] = self._generate_relevance_tags(full_text)
            
            enhanced_news.append(enhanced_item)
        
        return enhanced_news
    
    def _generate_smart_summary(self, text: str, max_length: int = 200) -> str:
        """生成智能摘要"""
        if not text:
            return ""
        
        # 移除多余空格和换行
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 如果文本较短，直接返回
        if len(text) <= max_length:
            return text
        
        # 按句子分割
        sentences = re.split(r'[。！？.!?]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return text[:max_length] + "..."
        
        # 选择最重要的句子
        important_sentences = []
        current_length = 0
        
        # 优先选择包含关键词的句子
        for sentence in sentences:
            if current_length + len(sentence) > max_length:
                break
            
            # 检查是否包含重要关键词
            important_keywords = ["股市", "A股", "上涨", "下跌", "政策", "央行", "证监会", "涨停", "跌停"]
            if any(keyword in sentence for keyword in important_keywords):
                important_sentences.append(sentence)
                current_length += len(sentence)
            elif len(important_sentences) < 2:  # 至少保留前两句
                important_sentences.append(sentence)
                current_length += len(sentence)
        
        if not important_sentences:
            return sentences[0][:max_length] + "..."
        
        summary = "。".join(important_sentences)
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        return summary
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        if not text:
            return []
        
        # 定义股市相关关键词库
        stock_keywords = [
            "股市", "A股", "上证", "深证", "创业板", "科创板",
            "上涨", "下跌", "涨停", "跌停", "突破", "回调",
            "央行", "证监会", "银保监会", "政策", "利率",
            "GDP", "CPI", "PMI", "外资", "北向资金",
            "基金", "券商", "银行", "保险", "地产"
        ]
        
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in stock_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        
        # 限制关键词数量
        return found_keywords[:10]
    
    def _calculate_impact_score(self, news_item: Dict[str, Any]) -> int:
        """计算新闻影响力评分 (0-100)"""
        score = 0
        
        title = news_item.get("title", "")
        content = news_item.get("content", "")
        summary = news_item.get("summary", "")
        source = news_item.get("source", "")
        
        # 标题权重
        high_impact_words = ["暴涨", "暴跌", "涨停", "跌停", "突破", "崩盘", "利好", "利空"]
        for word in high_impact_words:
            if word in title:
                score += 20
        
        # 内容长度影响
        content_length = len(content + summary)
        if content_length > 500:
            score += 10
        elif content_length > 200:
            score += 5
        
        # 来源可信度
        trusted_sources = ["新华网", "人民网", "央视网", "中国证券报", "上海证券报"]
        if any(source_name in source for source_name in trusted_sources):
            score += 15
        
        # 时效性
        publish_time = news_item.get("publish_time", "")
        if publish_time:
            try:
                from dateutil.parser import parse
                pub_time = parse(publish_time)
                hours_ago = (datetime.now() - pub_time.replace(tzinfo=None)).total_seconds() / 3600
                if hours_ago < 1:
                    score += 15
                elif hours_ago < 6:
                    score += 10
                elif hours_ago < 24:
                    score += 5
            except:
                pass
        
        return min(score, 100)
    
    def _calculate_sentiment_score(self, text: str) -> float:
        """计算情绪评分 (-1.0 到 1.0)"""
        if not text:
            return 0.0
        
        positive_words = ["上涨", "增长", "利好", "回升", "突破", "强势", "乐观", "积极", "涨停", "大涨"]
        negative_words = ["下跌", "下降", "利空", "暴跌", "破位", "疲软", "悲观", "风险", "跌停", "大跌"]
        
        text_lower = text.lower()
        
        positive_count = sum(text_lower.count(word) for word in positive_words)
        negative_count = sum(text_lower.count(word) for word in negative_words)
        
        total_words = len(text.split())
        if total_words == 0:
            return 0.0
        
        # 归一化评分
        positive_ratio = positive_count / total_words
        negative_ratio = negative_count / total_words
        
        score = positive_ratio - negative_ratio
        return max(-1.0, min(1.0, score * 10))  # 放大并限制在[-1, 1]
    
    def _generate_relevance_tags(self, text: str) -> List[str]:
        """生成相关性标签"""
        tags = []
        
        # 市场标签
        if any(word in text for word in ["上证", "沪指", "深证", "创业板"]):
            tags.append("市场指数")
        
        # 政策标签
        if any(word in text for word in ["央行", "证监会", "政策", "法规"]):
            tags.append("政策监管")
        
        # 行业标签
        industry_keywords = {
            "科技": ["科技", "AI", "人工智能", "芯片", "5G"],
            "金融": ["银行", "券商", "保险", "基金"],
            "地产": ["房地产", "地产", "楼市", "房价"],
            "消费": ["消费", "零售", "电商", "白酒"],
            "医药": ["医药", "生物", "疫苗", "医疗"],
            "新能源": ["新能源", "电动车", "光伏", "风电"]
        }
        
        for industry, keywords in industry_keywords.items():
            if any(keyword in text for keyword in keywords):
                tags.append(industry)
        
        # 情绪标签
        if "涨停" in text or "大涨" in text:
            tags.append("强势上涨")
        elif "跌停" in text or "大跌" in text:
            tags.append("大幅下跌")
        
        return tags[:5]  # 限制标签数量

    # 模拟新闻生成函数已注释，仅使用真实数据源
    # async def _generate_mock_news(self, source_name: str, source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
    #     """生成模拟新闻数据 - 已禁用，仅使用真实数据"""
    #     return []
    
    # def _generate_news_content(self, title: str, category: str) -> str:
    #     """生成新闻内容 - 已禁用，仅使用真实数据"""
    #     return ""

    def _get_default_sources(self) -> Dict[str, Dict[str, Any]]:
        """获取默认新闻源配置 - 仅使用真实数据源"""
        return {
            # 真实新闻数据源
            "sina_finance": {
                "type": "api",
                "url": "https://feed.sina.com.cn/api/roll/get",
                "params": {
                    "pageid": "153",
                    "lid": "1686", 
                    "num": "50",
                    "page": "1",
                    "k": ""
                },
                "data_path": "result.data",
                "category": "财经",
                "encoding": "utf-8"
            },
            "wallstreetcn": {
                "type": "api", 
                "url": "https://api-prod.wallstreetcn.com/apiv1/content/articles",
                "params": {
                    "limit": "20",
                    "cursor": "",
                    "channel": "global-markets"
                },
                "headers": {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                },
                "data_path": "data.items",
                "category": "全球市场"
            },
            "cls_telegraph": {
                "type": "scrape",
                "url": "https://www.cls.cn/telegraph",
                "base_url": "https://www.cls.cn",
                "selectors": {
                    "title": ".telegraph-item .item-title",
                    "link": ".telegraph-item a",
                    "time": ".telegraph-item .item-time",
                    "content": ".telegraph-item .item-desc"
                },
                "category": "财联社"
            },
            "eastmoney_finance": {
                "type": "scrape", 
                "url": "https://finance.eastmoney.com/news/",
                "base_url": "https://finance.eastmoney.com",
                "selectors": {
                    "title": ".news-item h3 a, .news-list li a",
                    "link": ".news-item h3 a, .news-list li a",
                    "time": ".news-item .time, .news-list .time"
                },
                "category": "东方财富"
            },
            "cnstock_news": {
                "type": "scrape",
                "url": "https://news.cnstock.com/",
                "base_url": "https://news.cnstock.com",
                "selectors": {
                    "title": ".tit a, .news-title a",
                    "link": ".tit a, .news-title a",
                    "time": ".time, .news-time"
                },
                "category": "中国证券网"
            },
            "securities_times": {
                "type": "scrape",
                "url": "https://www.stcn.com/",
                "base_url": "https://www.stcn.com",
                "selectors": {
                    "title": ".news-item h3 a, .article-title a",
                    "link": ".news-item h3 a, .article-title a",
                    "time": ".news-time, .article-time"
                },
                "category": "证券时报"
            },
            "caixin": {
                "type": "scrape",
                "url": "https://www.caixin.com/",
                "base_url": "https://www.caixin.com",
                "selectors": {
                    "title": ".news-item h3 a, .story-title a",
                    "link": ".news-item h3 a, .story-title a", 
                    "time": ".story-time, .news-time"
                },
                "category": "财新网"
            },
            "jrj_finance": {
                "type": "scrape",
                "url": "http://finance.jrj.com.cn/",
                "base_url": "http://finance.jrj.com.cn",
                "selectors": {
                    "title": ".news-list h3 a, .article-title a",
                    "link": ".news-list h3 a, .article-title a",
                    "time": ".article-time, .news-time"
                },
                "category": "金融界"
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