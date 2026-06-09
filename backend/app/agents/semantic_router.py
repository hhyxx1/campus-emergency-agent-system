"""语义路由智能体 — 根据任务语义选择合适智能体和工具"""
from __future__ import annotations

from ..registry import agent_registry
from ..models.schemas import A2AMessage


async def route_task(task_description: str, required_capability: str) -> dict:
    """根据任务语义路由到合适的 Agent"""
    agents = agent_registry.get_by_capability(required_capability)
    available = [a for a in agents if a.is_available]

    if not available:
        return {"error": f"No available agent for capability: {required_capability}"}

    # 选择信任级别最高的 Agent
    selected = max(available, key=lambda a: a.trust_level)

    return {
        "selected_agent": selected.agent_id,
        "agent_name": selected.agent_name,
        "endpoint": selected.endpoint,
        "trust_level": selected.trust_level,
    }


async def create_a2a_message(from_agent: str, to_agent: str,
                              message_type: str, payload: dict) -> A2AMessage:
    """创建 A2A 消息"""
    import uuid
    return A2AMessage(
        message_id=str(uuid.uuid4()),
        from_agent=from_agent,
        to_agent=to_agent,
        message_type=message_type,
        payload=payload,
    )