"""
股票分析Agent基类
定义所有Agent的通用接口和行为
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
from pydantic import BaseModel

class AgentMessage(BaseModel):
    """Agent间通信消息格式"""
    sender: str
    receiver: str
    message_type: str
    content: Dict[str, Any]
    timestamp: datetime
    priority: int = 1  # 1-10, 10最高优先级

class AgentResult(BaseModel):
    """Agent执行结果格式"""
    agent_name: str
    task_id: str
    status: str  # success, error, pending
    data: Dict[str, Any]
    timestamp: datetime
    execution_time: float
    error_message: Optional[str] = None

class BaseAgent(ABC):
    """股票分析Agent基类"""
    
    def __init__(self, agent_name: str, config: Dict[str, Any]):
        self.agent_name = agent_name
        self.config = config
        self.logger = logging.getLogger(f"agent.{agent_name}")
        self.memory = {}  # Agent本地内存
        self.status = "initialized"
        
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """处理输入数据并返回结果"""
        pass
    
    @abstractmethod
    async def initialize(self) -> bool:
        """初始化Agent"""
        pass
    
    @abstractmethod
    async def cleanup(self) -> bool:
        """清理Agent资源"""
        pass
    
    async def send_message(self, receiver: str, message_type: str, content: Dict[str, Any], priority: int = 1):
        """向其他Agent发送消息"""
        message = AgentMessage(
            sender=self.agent_name,
            receiver=receiver,
            message_type=message_type,
            content=content,
            timestamp=datetime.now(),
            priority=priority
        )
        # 通过消息队列发送
        await self._send_to_queue(message)
    
    async def _send_to_queue(self, message: AgentMessage):
        """发送消息到队列（具体实现由子类或配置决定）"""
        # 这里应该连接到实际的消息队列系统
        self.logger.info(f"Sending message from {message.sender} to {message.receiver}")
    
    def update_memory(self, key: str, value: Any):
        """更新Agent内存"""
        self.memory[key] = value
        self.logger.debug(f"Updated memory: {key}")
    
    def get_memory(self, key: str, default: Any = None) -> Any:
        """获取Agent内存"""
        return self.memory.get(key, default)
    
    def log_performance(self, task_id: str, execution_time: float, status: str):
        """记录性能指标"""
        self.logger.info(f"Task {task_id}: {status} in {execution_time:.2f}s")
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        return {
            "agent_name": self.agent_name,
            "status": self.status,
            "memory_size": len(self.memory),
            "timestamp": datetime.now()
        }