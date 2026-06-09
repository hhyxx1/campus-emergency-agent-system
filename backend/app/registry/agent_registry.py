"""Agent Registry — 智能体注册与发现中心"""
from __future__ import annotations
from datetime import datetime
from typing import Optional

from ..models.schemas import AgentCapability, AgentRegistration


class AgentRegistry:
    """智能体注册中心，管理所有 Agent 的身份、能力和可用状态"""

    def __init__(self):
        self._agents: dict[str, AgentRegistration] = {}

    def register(self, agent_id: str, agent_name: str, role: str,
                 capabilities: list[dict], endpoint: str,
                 trust_level: int = 3) -> AgentRegistration:
        caps = [AgentCapability(**c) for c in capabilities]
        reg = AgentRegistration(
            agent_id=agent_id,
            agent_name=agent_name,
            role=role,
            capabilities=caps,
            endpoint=endpoint,
            trust_level=trust_level,
            registered_at=datetime.now(),
        )
        self._agents[agent_id] = reg
        return reg

    def get_agent(self, agent_id: str) -> Optional[AgentRegistration]:
        return self._agents.get(agent_id)

    def get_by_role(self, role: str) -> list[AgentRegistration]:
        return [a for a in self._agents.values() if a.role == role]

    def get_by_capability(self, capability_name: str) -> list[AgentRegistration]:
        return [
            a for a in self._agents.values()
            if any(c.name == capability_name for c in a.capabilities)
        ]

    def list_all(self) -> list[AgentRegistration]:
        return list(self._agents.values())

    def set_availability(self, agent_id: str, available: bool):
        if agent_id in self._agents:
            self._agents[agent_id].is_available = available

    def get_available_agents(self) -> list[AgentRegistration]:
        return [a for a in self._agents.values() if a.is_available]


# 全局单例
agent_registry = AgentRegistry()


# 初始化所有 Agent 注册
def init_registry():
    agent_registry.register(
        agent_id="intent-parser",
        agent_name="意图解析智能体",
        role="parser",
        capabilities=[
            {"name": "intent_parsing", "description": "理解自然语言应急意图，输出结构化 Intent",
             "input_schema": "自然语言文本", "output_schema": "Intent"},
        ],
        endpoint="internal://intent-parser",
        trust_level=5,
    )
    agent_registry.register(
        agent_id="emergency-planner",
        agent_name="应急规划智能体",
        role="planner",
        capabilities=[
            {"name": "task_planning", "description": "将应急意图拆解为跨部门任务 DAG",
             "input_schema": "Intent + 资源状态", "output_schema": "TaskDAG"},
        ],
        endpoint="internal://emergency-planner",
        trust_level=4,
    )
    agent_registry.register(
        agent_id="network-policy",
        agent_name="网络策略智能体",
        role="policy",
        capabilities=[
            {"name": "qos_generation", "description": "生成 QoS 优先级策略",
             "input_schema": "TaskDAG + 拓扑", "output_schema": "QoSPolicy[]"},
            {"name": "acl_generation", "description": "生成 ACL 访问控制策略",
             "input_schema": "TaskDAG + 拓扑", "output_schema": "ACLPolicy[]"},
            {"name": "route_generation", "description": "生成路由策略",
             "input_schema": "TaskDAG + 拓扑", "output_schema": "RoutePolicy[]"},
        ],
        endpoint="internal://network-policy",
        trust_level=4,
    )
    agent_registry.register(
        agent_id="device-coordinator",
        agent_name="设备联动智能体",
        role="device",
        capabilities=[
            {"name": "device_action", "description": "调用广播、门禁、摄像头、无人机等设备",
             "input_schema": "设备清单 + 动作参数", "output_schema": "DeviceAction[]"},
        ],
        endpoint="internal://device-coordinator",
        trust_level=3,
    )
    agent_registry.register(
        agent_id="semantic-router",
        agent_name="语义路由智能体",
        role="router",
        capabilities=[
            {"name": "semantic_routing", "description": "根据任务语义选择合适智能体和工具",
             "input_schema": "任务描述 + 能力注册表", "output_schema": "Agent 路由结果"},
        ],
        endpoint="internal://semantic-router",
        trust_level=5,
    )
    agent_registry.register(
        agent_id="telemetry-verifier",
        agent_name="遥测验证智能体",
        role="verifier",
        capabilities=[
            {"name": "telemetry_verification", "description": "验证意图达成，检查 SLA 指标",
             "input_schema": "遥测数据 + 目标 SLA", "output_schema": "VerificationResult"},
        ],
        endpoint="internal://telemetry-verifier",
        trust_level=4,
    )
    agent_registry.register(
        agent_id="report-agent",
        agent_name="复盘报告智能体",
        role="reporter",
        capabilities=[
            {"name": "report_generation", "description": "生成应急处理复盘报告",
             "input_schema": "全量日志 + 指标变化", "output_schema": "Markdown 报告"},
        ],
        endpoint="internal://report-agent",
        trust_level=3,
    )