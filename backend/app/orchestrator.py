"""LangGraph 编排器 — 多智能体协同编排引擎"""
from __future__ import annotations
from typing import TypedDict, Optional, Annotated
import operator
import uuid
from datetime import datetime

from langgraph.graph import StateGraph, END

from .agents import (
    parse_intent, plan_tasks, generate_network_policies,
    coordinate_devices, verify_intent, generate_report,
    create_a2a_message,
)
from .models.schemas import (
    Intent, TaskDAG, PolicyBundle, PolicyDiff, DeviceAction,
    VerificationResult, A2AMessage, TaskStatus, SystemState,
)
from .mcp_servers import policy_server
from .simulation import simulator


class OrchestratorState(TypedDict):
    """编排器状态"""
    user_input: str
    scenario_id: str
    phase: str
    intent: Optional[dict]
    task_dag: Optional[dict]
    policy_bundle: Optional[dict]
    policy_diff: Optional[dict]
    device_actions: list[dict]
    verification: Optional[dict]
    report: Optional[str]
    agent_messages: Annotated[list[dict], operator.add]
    errors: list[str]
    # 自愈相关
    auto_heal_count: int
    max_auto_heal: int


async def node_parse_intent(state: OrchestratorState) -> dict:
    """节点 1: 意图解析"""
    intent = await parse_intent(state["user_input"])
    msg = await create_a2a_message(
        "orchestrator", "intent-parser", "task_request",
        {"intent": intent.model_dump()},
    )
    return {
        "phase": "parsing",
        "intent": intent.model_dump(),
        "agent_messages": [msg.model_dump()],
    }


async def node_plan_tasks(state: OrchestratorState) -> dict:
    """节点 2: 应急规划"""
    intent = Intent(**state["intent"])
    task_dag = await plan_tasks(intent)
    msg = await create_a2a_message(
        "orchestrator", "emergency-planner", "task_request",
        {"task_dag_id": task_dag.scenario_id},
    )
    return {
        "phase": "planning",
        "scenario_id": task_dag.scenario_id,
        "task_dag": task_dag.model_dump(),
        "agent_messages": [msg.model_dump()],
    }


async def node_generate_policies(state: OrchestratorState) -> dict:
    """节点 3: 生成网络策略"""
    task_dag = TaskDAG(**state["task_dag"])
    # 标记已完成的任务
    for node in task_dag.nodes:
        if node.assigned_agent in ["intent-parser", "emergency-planner"]:
            node.status = TaskStatus.COMPLETED

    policy_bundle = await generate_network_policies(task_dag)
    msg = await create_a2a_message(
        "orchestrator", "network-policy", "task_request",
        {"policy_count": len(policy_bundle.qos_policies)},
    )
    return {
        "phase": "executing",
        "policy_bundle": policy_bundle.model_dump(),
        "task_dag": task_dag.model_dump(),
        "agent_messages": [msg.model_dump()],
    }


async def node_apply_policies(state: OrchestratorState) -> dict:
    """节点 4: 应用策略到仿真网络"""
    policy_bundle = PolicyBundle(**state["policy_bundle"])
    diff = await policy_server.call_tool(
        "apply_policy", policy_bundle=policy_bundle.model_dump(),
    )

    # 更新任务状态
    task_dag = TaskDAG(**state["task_dag"])
    for node in task_dag.nodes:
        if node.assigned_agent == "network-policy":
            node.status = TaskStatus.COMPLETED

    return {
        "phase": "executing",
        "policy_diff": diff,
        "task_dag": task_dag.model_dump(),
    }


async def node_coordinate_devices(state: OrchestratorState) -> dict:
    """节点 5: 设备联动"""
    task_dag = TaskDAG(**state["task_dag"])
    actions = await coordinate_devices(task_dag)

    for node in task_dag.nodes:
        if node.assigned_agent == "device-coordinator":
            node.status = TaskStatus.COMPLETED

    msg = await create_a2a_message(
        "orchestrator", "device-coordinator", "task_request",
        {"action_count": len(actions)},
    )
    return {
        "phase": "executing",
        "device_actions": [a.model_dump() for a in actions],
        "task_dag": task_dag.model_dump(),
        "agent_messages": [msg.model_dump()],
    }


async def node_verify(state: OrchestratorState) -> dict:
    """节点 6: 遥测验证"""
    task_dag = TaskDAG(**state["task_dag"])
    verification = await verify_intent(task_dag)

    for node in task_dag.nodes:
        if node.assigned_agent == "telemetry-verifier":
            node.status = TaskStatus.COMPLETED

    msg = await create_a2a_message(
        "orchestrator", "telemetry-verifier", "task_request",
        {"achieved": verification.intent_achieved},
    )
    return {
        "phase": "verifying",
        "verification": verification.model_dump(),
        "task_dag": task_dag.model_dump(),
        "agent_messages": [msg.model_dump()],
    }


async def node_generate_report(state: OrchestratorState) -> dict:
    """节点 7: 生成复盘报告"""
    task_dag = TaskDAG(**state["task_dag"])
    verification = VerificationResult(**state["verification"])
    policy_diff = PolicyDiff(**state["policy_diff"])
    device_actions = [DeviceAction(**a) for a in state.get("device_actions", [])]

    report = await generate_report(
        task_dag, verification, policy_diff, device_actions, simulator.events,
    )

    for node in task_dag.nodes:
        if node.assigned_agent == "report-agent":
            node.status = TaskStatus.COMPLETED

    return {
        "phase": "done",
        "report": report,
        "task_dag": task_dag.model_dump(),
    }


def should_auto_heal(state: OrchestratorState) -> str:
    """判断是否需要自愈"""
    verification = state.get("verification", {})
    auto_heal_count = state.get("auto_heal_count", 0)
    max_auto_heal = state.get("max_auto_heal", 2)

    if not verification.get("intent_achieved", True) and auto_heal_count < max_auto_heal:
        anomalies = verification.get("anomalies", [])
        if any("延迟" in a or "丢包" in a or "离线" in a for a in anomalies):
            return "auto_heal"
    return "done"


async def node_auto_heal(state: OrchestratorState) -> dict:
    """节点 8: 自愈 — 发现异常后重新生成策略"""
    task_dag = TaskDAG(**state["task_dag"])
    verification = VerificationResult(**state["verification"])

    # 根据异常类型触发修复
    for anomaly in verification.anomalies:
        if "延迟" in anomaly or "丢包" in anomaly:
            # 注入拥塞后的自愈：调整 QoS 优先级
            policy_bundle = await generate_network_policies(task_dag)
            # 提高优先级
            for qos in policy_bundle.qos_policies:
                qos.priority = min(7, qos.priority + 1)
                qos.guaranteed_bandwidth_mbps = int(qos.guaranteed_bandwidth_mbps * 1.5)

            diff = await policy_server.call_tool(
                "apply_policy", policy_bundle=policy_bundle.model_dump(),
            )

            return {
                "phase": "auto_healing",
                "policy_bundle": policy_bundle.model_dump(),
                "policy_diff": diff,
                "auto_heal_count": state.get("auto_heal_count", 0) + 1,
            }

    return {"auto_heal_count": state.get("auto_heal_count", 0) + 1}


def build_orchestrator() -> StateGraph:
    """构建 LangGraph 编排器"""
    workflow = StateGraph(OrchestratorState)

    # 添加节点
    workflow.add_node("parse_intent", node_parse_intent)
    workflow.add_node("plan_tasks", node_plan_tasks)
    workflow.add_node("generate_policies", node_generate_policies)
    workflow.add_node("apply_policies", node_apply_policies)
    workflow.add_node("coordinate_devices", node_coordinate_devices)
    workflow.add_node("verify", node_verify)
    workflow.add_node("auto_heal", node_auto_heal)
    workflow.add_node("generate_report", node_generate_report)

    # 设置流程
    workflow.set_entry_point("parse_intent")
    workflow.add_edge("parse_intent", "plan_tasks")
    workflow.add_edge("plan_tasks", "generate_policies")
    workflow.add_edge("generate_policies", "apply_policies")
    workflow.add_edge("apply_policies", "coordinate_devices")
    workflow.add_edge("coordinate_devices", "verify")

    # 自愈条件分支
    workflow.add_conditional_edges(
        "verify",
        should_auto_heal,
        {"auto_heal": "auto_heal", "done": "generate_report"},
    )
    workflow.add_edge("auto_heal", "verify")
    workflow.add_edge("generate_report", END)

    return workflow.compile()


# 全局编排器实例
orchestrator = build_orchestrator()