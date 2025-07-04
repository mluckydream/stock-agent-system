"""
LLM分析师Agent
使用大语言模型进行综合分析和投资建议生成
"""
import asyncio
from typing import Dict, Any, List
from datetime import datetime
import json
import logging

from ..base_agent import BaseAgent, AgentResult

try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

class AnalystAgent(BaseAgent):
    """LLM分析师Agent"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("AnalystAgent", config)
        self.llm_provider = config.get("llm_provider", "openai")  # openai, anthropic, local
        self.model_name = config.get("model_name", "gpt-4")
        self.api_key = config.get("api_key")
        self.max_tokens = config.get("max_tokens", 2000)
        self.temperature = config.get("temperature", 0.3)
        
        self.client = None
        self.analysis_templates = self._load_analysis_templates()
        
    async def initialize(self) -> bool:
        """初始化LLM客户端"""
        try:
            if self.llm_provider == "openai" and OPENAI_AVAILABLE:
                self.client = AsyncOpenAI(api_key=self.api_key)
                self.logger.info("OpenAI client initialized")
                
            elif self.llm_provider == "anthropic" and ANTHROPIC_AVAILABLE:
                self.client = anthropic.AsyncAnthropic(api_key=self.api_key)
                self.logger.info("Anthropic client initialized")
                
            else:
                self.logger.warning(f"LLM provider {self.llm_provider} not available, using mock responses")
                self.client = None
            
            self.status = "ready"
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize LLM client: {e}")
            self.status = "error"
            return False
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理分析请求"""
        start_time = datetime.now()
        task_id = input_data.get("task_id", f"analyst_{int(start_time.timestamp())}")
        
        try:
            analysis_type = input_data.get("type", "comprehensive_analysis")
            
            if analysis_type == "comprehensive_analysis":
                result_data = await self._comprehensive_analysis(input_data)
            elif analysis_type == "market_outlook":
                result_data = await self._market_outlook_analysis(input_data)
            elif analysis_type == "risk_assessment":
                result_data = await self._risk_assessment(input_data)
            elif analysis_type == "investment_advice":
                result_data = await self._investment_advice(input_data)
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
            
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
            self.logger.error(f"Error in LLM analysis: {e}")
            
            return AgentResult(
                agent_name=self.agent_name,
                task_id=task_id,
                status="error",
                data={"error": str(e)},
                timestamp=datetime.now(),
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _comprehensive_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """综合分析"""
        try:
            # 整理输入数据
            symbol = input_data.get("symbol", "未知股票")
            market_data = input_data.get("market_data", {})
            technical_analysis = input_data.get("technical_analysis", {})
            news_data = input_data.get("news_data", {})
            fundamental_data = input_data.get("fundamental_data", {})\n            \n            # 构建分析提示词\n            prompt = self._build_comprehensive_prompt(\n                symbol, market_data, technical_analysis, news_data, fundamental_data\n            )\n            \n            # 调用LLM\n            llm_response = await self._call_llm(prompt)\n            \n            # 解析响应\n            analysis_result = self._parse_llm_response(llm_response)\n            \n            return {\n                \"symbol\": symbol,\n                \"analysis_type\": \"comprehensive\",\n                \"llm_analysis\": analysis_result,\n                \"input_summary\": {\n                    \"market_data_available\": bool(market_data),\n                    \"technical_analysis_available\": bool(technical_analysis),\n                    \"news_data_available\": bool(news_data),\n                    \"fundamental_data_available\": bool(fundamental_data)\n                },\n                \"analysis_time\": datetime.now().isoformat(),\n                \"confidence_level\": self._assess_analysis_confidence(input_data)\n            }\n            \n        except Exception as e:\n            self.logger.error(f\"Error in comprehensive analysis: {e}\")\n            return {\"error\": str(e)}\n    \n    async def _market_outlook_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:\n        \"\"\"市场前景分析\"\"\"\n        try:\n            market_data = input_data.get(\"market_data\", {})\n            macro_data = input_data.get(\"macro_data\", {})\n            policy_data = input_data.get(\"policy_data\", {})\n            \n            prompt = self._build_market_outlook_prompt(market_data, macro_data, policy_data)\n            llm_response = await self._call_llm(prompt)\n            \n            return {\n                \"analysis_type\": \"market_outlook\",\n                \"outlook\": self._parse_llm_response(llm_response),\n                \"time_horizon\": input_data.get(\"time_horizon\", \"short_term\"),\n                \"analysis_time\": datetime.now().isoformat()\n            }\n            \n        except Exception as e:\n            return {\"error\": str(e)}\n    \n    async def _risk_assessment(self, input_data: Dict[str, Any]) -> Dict[str, Any]:\n        \"\"\"风险评估\"\"\"\n        try:\n            symbol = input_data.get(\"symbol\", \"未知股票\")\n            technical_data = input_data.get(\"technical_analysis\", {})\n            market_data = input_data.get(\"market_data\", {})\n            \n            prompt = self._build_risk_assessment_prompt(symbol, technical_data, market_data)\n            llm_response = await self._call_llm(prompt)\n            \n            return {\n                \"symbol\": symbol,\n                \"analysis_type\": \"risk_assessment\",\n                \"risk_analysis\": self._parse_llm_response(llm_response),\n                \"analysis_time\": datetime.now().isoformat()\n            }\n            \n        except Exception as e:\n            return {\"error\": str(e)}\n    \n    async def _investment_advice(self, input_data: Dict[str, Any]) -> Dict[str, Any]:\n        \"\"\"投资建议\"\"\"\n        try:\n            symbol = input_data.get(\"symbol\", \"未知股票\")\n            user_profile = input_data.get(\"user_profile\", {})\n            analysis_data = input_data.get(\"analysis_data\", {})\n            \n            prompt = self._build_investment_advice_prompt(symbol, user_profile, analysis_data)\n            llm_response = await self._call_llm(prompt)\n            \n            return {\n                \"symbol\": symbol,\n                \"analysis_type\": \"investment_advice\",\n                \"advice\": self._parse_llm_response(llm_response),\n                \"user_risk_profile\": user_profile.get(\"risk_tolerance\", \"moderate\"),\n                \"analysis_time\": datetime.now().isoformat()\n            }\n            \n        except Exception as e:\n            return {\"error\": str(e)}\n    \n    async def _call_llm(self, prompt: str) -> str:\n        \"\"\"调用LLM\"\"\"\n        try:\n            if not self.client:\n                # 返回模拟响应\n                return self._get_mock_response(prompt)\n            \n            if self.llm_provider == \"openai\":\n                response = await self.client.chat.completions.create(\n                    model=self.model_name,\n                    messages=[\n                        {\"role\": \"system\", \"content\": \"你是一位专业的股票分析师，具有丰富的A股市场经验。请提供客观、专业的分析建议。\"},\n                        {\"role\": \"user\", \"content\": prompt}\n                    ],\n                    max_tokens=self.max_tokens,\n                    temperature=self.temperature\n                )\n                return response.choices[0].message.content\n                \n            elif self.llm_provider == \"anthropic\":\n                response = await self.client.messages.create(\n                    model=self.model_name,\n                    max_tokens=self.max_tokens,\n                    temperature=self.temperature,\n                    messages=[\n                        {\"role\": \"user\", \"content\": prompt}\n                    ]\n                )\n                return response.content[0].text\n            \n            else:\n                return self._get_mock_response(prompt)\n                \n        except Exception as e:\n            self.logger.error(f\"Error calling LLM: {e}\")\n            return self._get_mock_response(prompt)\n    \n    def _build_comprehensive_prompt(self, symbol: str, market_data: Dict, \n                                  technical_analysis: Dict, news_data: Dict, \n                                  fundamental_data: Dict) -> str:\n        \"\"\"构建综合分析提示词\"\"\"\n        prompt = f\"\"\"请对股票 {symbol} 进行综合分析，基于以下数据：\n\n## 市场数据\n{self._format_data_for_prompt(market_data)}\n\n## 技术分析\n{self._format_data_for_prompt(technical_analysis)}\n\n## 新闻资讯\n{self._format_data_for_prompt(news_data)}\n\n## 基本面数据\n{self._format_data_for_prompt(fundamental_data)}\n\n请从以下几个方面进行分析：\n1. 技术面分析总结\n2. 基本面评估\n3. 市场情绪和新闻影响\n4. 综合投资建议\n5. 风险提示\n6. 建议持有期和目标价位\n\n请确保分析客观、专业，避免过于乐观或悲观的判断。\"\"\"\n        \n        return prompt\n    \n    def _build_market_outlook_prompt(self, market_data: Dict, macro_data: Dict, policy_data: Dict) -> str:\n        \"\"\"构建市场前景分析提示词\"\"\"\n        prompt = f\"\"\"请分析当前A股市场的整体前景：\n\n## 市场数据\n{self._format_data_for_prompt(market_data)}\n\n## 宏观经济数据\n{self._format_data_for_prompt(macro_data)}\n\n## 政策信息\n{self._format_data_for_prompt(policy_data)}\n\n请从以下角度分析：\n1. 当前市场整体趋势\n2. 主要驱动因素\n3. 潜在风险点\n4. 行业轮动机会\n5. 短期和中期展望\n\n请提供具体的投资策略建议。\"\"\"\n        \n        return prompt\n    \n    def _build_risk_assessment_prompt(self, symbol: str, technical_data: Dict, market_data: Dict) -> str:\n        \"\"\"构建风险评估提示词\"\"\"\n        prompt = f\"\"\"请对股票 {symbol} 进行风险评估：\n\n## 技术指标\n{self._format_data_for_prompt(technical_data)}\n\n## 市场环境\n{self._format_data_for_prompt(market_data)}\n\n请评估以下风险：\n1. 技术面风险\n2. 市场系统性风险\n3. 流动性风险\n4. 波动率风险\n5. 下跌风险评估\n\n请给出风险等级评分（1-10）和具体风险控制建议。\"\"\"\n        \n        return prompt\n    \n    def _build_investment_advice_prompt(self, symbol: str, user_profile: Dict, analysis_data: Dict) -> str:\n        \"\"\"构建投资建议提示词\"\"\"\n        risk_tolerance = user_profile.get(\"risk_tolerance\", \"moderate\")\n        investment_horizon = user_profile.get(\"investment_horizon\", \"medium_term\")\n        \n        prompt = f\"\"\"请为股票 {symbol} 提供个性化投资建议：\n\n## 用户画像\n- 风险承受能力：{risk_tolerance}\n- 投资时间：{investment_horizon}\n- 其他偏好：{user_profile}\n\n## 分析数据\n{self._format_data_for_prompt(analysis_data)}\n\n请提供：\n1. 是否适合该用户投资\n2. 建议投资比例\n3. 入场时机建议\n4. 止盈止损建议\n5. 持有期建议\n6. 风险提醒\n\n请根据用户的风险承受能力调整建议的激进程度。\"\"\"\n        \n        return prompt\n    \n    def _format_data_for_prompt(self, data: Dict) -> str:\n        \"\"\"格式化数据用于提示词\"\"\"\n        if not data:\n            return \"暂无数据\"\n        \n        try:\n            # 简化复杂数据结构\n            formatted_lines = []\n            for key, value in data.items():\n                if isinstance(value, dict):\n                    formatted_lines.append(f\"{key}: {json.dumps(value, ensure_ascii=False, indent=2)}\")\n                elif isinstance(value, list) and value:\n                    if len(value) > 5:  # 限制列表长度\n                        formatted_lines.append(f\"{key}: {value[:5]}... (共{len(value)}项)\")\n                    else:\n                        formatted_lines.append(f\"{key}: {value}\")\n                else:\n                    formatted_lines.append(f\"{key}: {value}\")\n            \n            return \"\\n\".join(formatted_lines)\n            \n        except Exception as e:\n            return f\"数据格式化错误: {str(e)}\"\n    \n    def _parse_llm_response(self, response: str) -> Dict[str, Any]:\n        \"\"\"解析LLM响应\"\"\"\n        try:\n            # 尝试提取结构化信息\n            lines = response.split('\\n')\n            parsed_response = {\n                \"full_analysis\": response,\n                \"summary\": \"\",\n                \"key_points\": [],\n                \"recommendation\": \"\",\n                \"risk_level\": \"medium\"\n            }\n            \n            # 简单的关键信息提取\n            for line in lines:\n                if \"建议\" in line or \"推荐\" in line:\n                    parsed_response[\"recommendation\"] = line.strip()\n                elif \"风险\" in line and (\"高\" in line or \"中\" in line or \"低\" in line):\n                    if \"高风险\" in line:\n                        parsed_response[\"risk_level\"] = \"high\"\n                    elif \"低风险\" in line:\n                        parsed_response[\"risk_level\"] = \"low\"\n                elif line.strip() and (\"1.\" in line or \"2.\" in line or \"•\" in line):\n                    parsed_response[\"key_points\"].append(line.strip())\n            \n            # 提取前100字作为摘要\n            parsed_response[\"summary\"] = response[:200] + \"...\" if len(response) > 200 else response\n            \n            return parsed_response\n            \n        except Exception as e:\n            return {\n                \"full_analysis\": response,\n                \"summary\": response[:200] + \"...\" if len(response) > 200 else response,\n                \"error\": f\"解析错误: {str(e)}\"\n            }\n    \n    def _get_mock_response(self, prompt: str) -> str:\n        \"\"\"获取模拟响应\"\"\"\n        # 简单的模拟响应逻辑\n        if \"综合分析\" in prompt or \"comprehensive\" in prompt.lower():\n            return \"\"\"## 综合分析报告\n\n### 技术面分析\n基于当前技术指标，该股票呈现震荡走势。RSI指标处于中性区间，MACD信号较为平稳。\n\n### 基本面评估\n公司基本面较为稳健，财务指标表现良好。\n\n### 投资建议\n建议：谨慎关注\n风险等级：中等\n建议持有期：3-6个月\n\n### 风险提示\n请注意市场波动风险，建议分批建仓。\"\"\"\n        \n        elif \"市场前景\" in prompt or \"outlook\" in prompt.lower():\n            return \"\"\"## 市场前景分析\n\n当前A股市场处于结构性调整阶段，整体呈现震荡格局。\n\n### 主要机会\n- 新兴行业板块表现活跃\n- 政策支持板块具有投资价值\n\n### 风险因素\n- 外部环境不确定性\n- 流动性风险需要关注\n\n### 投资策略\n建议采用稳健的投资策略，重点关注优质个股。\"\"\"\n        \n        else:\n            return \"\"\"基于当前市场环境和技术分析，建议保持谨慎乐观的投资态度。请注意风险控制，合理配置投资组合。\"\"\"\n    \n    def _assess_analysis_confidence(self, input_data: Dict[str, Any]) -> str:\n        \"\"\"评估分析置信度\"\"\"\n        try:\n            confidence_score = 0\n            \n            # 基于数据完整性评估\n            if input_data.get(\"market_data\"):\n                confidence_score += 25\n            if input_data.get(\"technical_analysis\"):\n                confidence_score += 25\n            if input_data.get(\"news_data\"):\n                confidence_score += 25\n            if input_data.get(\"fundamental_data\"):\n                confidence_score += 25\n            \n            if confidence_score >= 75:\n                return \"high\"\n            elif confidence_score >= 50:\n                return \"medium\"\n            else:\n                return \"low\"\n                \n        except:\n            return \"medium\"\n    \n    def _load_analysis_templates(self) -> Dict[str, str]:\n        \"\"\"加载分析模板\"\"\"\n        return {\n            \"comprehensive\": \"综合分析模板\",\n            \"technical\": \"技术分析模板\",\n            \"fundamental\": \"基本面分析模板\",\n            \"risk\": \"风险评估模板\"\n        }\n    \n    async def cleanup(self) -> bool:\n        \"\"\"清理资源\"\"\"\n        try:\n            if self.client:\n                # 如果有需要，在这里关闭客户端连接\n                pass\n            self.status = \"stopped\"\n            return True\n        except Exception as e:\n            self.logger.error(f\"Error during cleanup: {e}\")\n            return False"