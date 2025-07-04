"""
更新编排器以支持新闻监控和提醒Agent
"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from core.orchestrator import AgentOrchestrator

# 在原有编排器类中添加新的Agent支持
def update_orchestrator():
    """更新编排器以包含所有Agent"""
    
    # 读取原有文件
    orchestrator_file = Path(__file__).parent / "core" / "orchestrator.py"
    
    with open(orchestrator_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 添加新闻Agent和提醒Agent的导入
    imports_to_add = """from agents.news_agent.news_agent import NewsAgent
from agents.alert_agent.alert_agent import AlertAgent"""
    
    # 在现有导入后添加新的导入
    if "from agents.news_agent.news_agent import NewsAgent" not in content:
        import_section = content.find("from agents.viz_agent.viz_agent import VizAgent")
        if import_section != -1:
            insert_pos = content.find('\n', import_section) + 1
            content = content[:insert_pos] + imports_to_add + '\n' + content[insert_pos:]
    
    # 添加Agent初始化代码
    init_code = """            
            # 新闻监控Agent
            if "news_agent" in agent_configs:
                self.agents["NewsAgent"] = NewsAgent(agent_configs["news_agent"])
                await self.agents["NewsAgent"].initialize()
            
            # 提醒Agent
            if "alert_agent" in agent_configs:
                self.agents["AlertAgent"] = AlertAgent(agent_configs["alert_agent"])
                await self.agents["AlertAgent"].initialize()"""
    
    # 在可视化Agent初始化后添加
    viz_init = content.find('await self.agents["VizAgent"].initialize()')
    if viz_init != -1 and "NewsAgent" not in content:
        insert_pos = content.find('\n', viz_init) + 1
        content = content[:insert_pos] + init_code + content[insert_pos:]
    
    # 写回文件
    with open(orchestrator_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("编排器已更新，支持新闻监控和提醒Agent")

if __name__ == "__main__":
    update_orchestrator()