"""应急处理 API 路由"""
from __future__ import annotations
import asyncio
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..orchestrator import orchestrator
from ..models.schemas import SystemState, EventType, RiskLevel
from ..simulation import simulator, TOPOLOGY
from ..mcp_servers import topology_server, policy_server, telemetry_server
from ..registry import agent_registry
from .ws_manager import ws_manager

router = APIRouter(prefix="/api", tags=["emergency"])


class EmergencyRequest(BaseModel):
    user_input: str = Field(..., description="自然语言应急指令")
    scenario_id: Optional[str] = None


class EmergencyResponse(BaseModel):
    scenario_id: str
    status: str
    message: str


class ScenarioTemplate(BaseModel):
    title: str
    description: str
    input_example: str
    event_type: EventType
    risk_level: RiskLevel


# 演示模板
DEMO_TEMPLATES = [
    ScenarioTemplate(
        title="火情疏散网络保障",
        description="图书馆疑似火情，保障监控回传和广播通知",
        input_example="东区图书馆三楼疑似火情，保障监控回传和广播通知，临时降低普通下载流量优先级。",
        event_type=EventType.FIRE,
        risk_level=RiskLevel.HIGH,
    ),
    ScenarioTemplate(
        title="考试期间网络保障",
        description="线上考试期间保障考试系统，限制P2P流量",
        input_example="今天 14:00 到 17:00 保障线上考试系统，禁止宿舍区大流量 P2P 抢占出口带宽。",
        event_type=EventType.EXAM,
        risk_level=RiskLevel.MEDIUM,
    ),
    ScenarioTemplate(
        title="链路拥塞自愈",
        description="核心链路拥塞，自动切换备用路径",
        input_example="图书馆到核心交换链路拥塞，请保障关键业务流量。",
        event_type=EventType.CONGESTION,
        risk_level=RiskLevel.MEDIUM,
    ),
    ScenarioTemplate(
        title="链路故障自愈",
        description="链路中断，触发备用路由",
        input_example="教学楼到核心交换链路故障，请立即切换备用路径。",
        event_type=EventType.LINK_FAILURE,
        risk_level=RiskLevel.HIGH,
    ),
    ScenarioTemplate(
        title="入侵事件响应",
        description="可疑人员闯入，锁门禁+无人机巡检",
        input_example="行政楼发现可疑人员闯入，立即锁定所有门禁，调度无人机巡检。",
        event_type=EventType.INTRUSION,
        risk_level=RiskLevel.CRITICAL,
    ),
]


@router.get("/templates", response_model=list[ScenarioTemplate])
async def get_templates():
    """获取演示场景模板"""
    return DEMO_TEMPLATES


@router.post("/emergency")
async def handle_emergency(request: EmergencyRequest):
    """处理应急事件 — 触发完整的多智能体协同流程"""
    scenario_id = request.scenario_id or str(uuid.uuid4())

    initial_state = {
        "user_input": request.user_input,
        "scenario_id": scenario_id,
        "phase": "idle",
        "intent": None,
        "task_dag": None,
        "policy_bundle": None,
        "policy_diff": None,
        "device_actions": [],
        "verification": None,
        "report": None,
        "agent_messages": [],
        "errors": [],
        "auto_heal_count": 0,
        "max_auto_heal": 2,
    }

    await ws_manager.broadcast({
        "type": "phase_change",
        "data": {"phase": "idle", "scenario_id": scenario_id},
    })

    try:
        final_state = initial_state

        async for step_output in orchestrator.astream(initial_state):
            for node_name, state_update in step_output.items():
                final_state.update(state_update)
                await ws_manager.broadcast({
                    "type": "state_update",
                    "data": {
                        "node": node_name,
                        "phase": final_state.get("phase", "unknown"),
                        "scenario_id": scenario_id,
                        "intent": final_state.get("intent"),
                        "task_dag": final_state.get("task_dag"),
                        "policy_bundle": final_state.get("policy_bundle"),
                        "policy_diff": final_state.get("policy_diff"),
                        "device_actions": final_state.get("device_actions", []),
                        "verification": final_state.get("verification"),
                        "report": final_state.get("report"),
                        "agent_messages": final_state.get("agent_messages", []),
                        "telemetry": simulator.collect_telemetry().model_dump(),
                    },
                })
                await asyncio.sleep(0.3)

        return {
            "scenario_id": scenario_id,
            "status": "completed",
            "message": "应急处理流程已完成",
            "phase": final_state.get("phase", "done"),
            "task_dag": final_state.get("task_dag"),
            "policy_diff": final_state.get("policy_diff"),
            "device_actions": final_state.get("device_actions", []),
            "verification": final_state.get("verification"),
            "report": final_state.get("report"),
            "agent_messages": final_state.get("agent_messages", []),
        }

    except Exception as e:
        await ws_manager.broadcast({
            "type": "error",
            "data": {"scenario_id": scenario_id, "error": str(e)},
        })
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/topology")
async def get_topology():
    """获取当前网络拓扑"""
    return {
        "nodes": simulator.get_all_nodes(),
        "links": simulator.get_all_links(),
    }


@router.get("/telemetry")
async def get_telemetry():
    """获取当前遥测数据"""
    snapshot = simulator.collect_telemetry()
    return snapshot.model_dump()


@router.get("/policies")
async def get_policies():
    """获取当前生效的策略"""
    return await policy_server.call_tool("get_active_policies")


@router.post("/reset")
async def reset_system():
    """重置系统到初始状态"""
    simulator.reset()
    return {"status": "reset"}


@router.get("/agents")
async def get_agents():
    """获取所有注册的智能体"""
    agents = agent_registry.list_all()
    return [a.model_dump() for a in agents]


@router.post("/simulate/fault")
async def inject_fault(link_id: str = Query(...), fault_type: str = Query("congestion")):
    """注入故障用于测试自愈"""
    if fault_type == "failure":
        simulator.inject_link_failure(link_id)
    else:
        simulator.inject_link_congestion(link_id, 0.95)
    return {"status": "injected", "link_id": link_id, "fault_type": fault_type}


@router.post("/simulate/repair")
async def repair_fault(link_id: str = Query(...)):
    """修复链路"""
    simulator.repair_link(link_id)
    return {"status": "repaired", "link_id": link_id}