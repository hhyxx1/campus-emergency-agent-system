"""遥测验证智能体 — 验证应急意图是否达成"""
from __future__ import annotations

from ..models.schemas import TaskDAG, VerificationResult, EventType
from ..mcp_servers import telemetry_server


async def verify_intent(task_dag: TaskDAG) -> VerificationResult:
    """验证应急意图是否达成"""
    intent = task_dag.intent
    building = intent.location.building

    # 根据事件类型定义目标 SLA
    target_metrics = {
        "key_links": [],
        "required_devices": [],
    }

    if intent.event_type == EventType.FIRE:
        target_metrics = {
            "key_links": ["link-core-lib", "link-lib-cam02", "link-lib-broadcast", "link-lib-door"],
            "latency_threshold_ms": 10.0,
            "packet_loss_threshold_pct": 1.0,
            "bandwidth_guarantee_mbps": 100,
            "required_devices": ["cam-lib-01", "cam-lib-02", "cam-lib-03",
                                "broadcast-lib", "door-lib"],
        }
    elif intent.event_type == EventType.EXAM:
        target_metrics = {
            "key_links": ["link-core-teach", "link-teach-server", "link-teach-ap"],
            "latency_threshold_ms": 5.0,
            "packet_loss_threshold_pct": 0.5,
            "bandwidth_guarantee_mbps": 500,
            "required_devices": ["server-exam", "ap-teach"],
        }
    elif intent.event_type == EventType.CONGESTION:
        target_metrics = {
            "key_links": ["link-core-lib", "link-core-teach"],
            "latency_threshold_ms": 15.0,
            "packet_loss_threshold_pct": 3.0,
            "bandwidth_guarantee_mbps": 200,
        }
    elif intent.event_type == EventType.LINK_FAILURE:
        target_metrics = {
            "key_links": ["link-core-lib", "link-lib-teach-backup"],
            "latency_threshold_ms": 20.0,
            "packet_loss_threshold_pct": 2.0,
            "bandwidth_guarantee_mbps": 500,
        }

    result = await telemetry_server.call_tool(
        "verify_intent_achievement",
        scenario_id=task_dag.scenario_id,
        target_metrics=target_metrics,
    )

    return VerificationResult(**result)