"""设备联动智能体 — 调用广播、门禁、摄像头、无人机等外部设备"""
from __future__ import annotations
import uuid
from datetime import datetime

from ..models.schemas import (
    TaskDAG, DeviceAction, DeviceActionType, TaskStatus, EventType,
)
from ..mcp_servers import topology_server
from ..simulation.topology import DeviceType


async def coordinate_devices(task_dag: TaskDAG) -> list[DeviceAction]:
    """根据任务 DAG 协调设备动作"""
    intent = task_dag.intent
    actions = []

    all_nodes = await topology_server.call_tool("get_all_nodes")
    building = intent.location.building

    # 根据事件类型确定设备动作
    if intent.event_type == EventType.FIRE:
        # 广播通知
        broadcast_nodes = [n for n in all_nodes if n["type"] == DeviceType.BROADCAST
                          and n["location"] == building]
        for node in broadcast_nodes:
            actions.append(DeviceAction(
                action_id=f"act-{uuid.uuid4().hex[:8]}",
                action_type=DeviceActionType.BROADCAST,
                target_device=node["id"],
                params={"message": f"{building}发生紧急情况，请立即有序疏散！", "volume": "max"},
                status=TaskStatus.COMPLETED,
                executed_at=datetime.now(),
            ))

        # 门禁解锁
        door_nodes = [n for n in all_nodes if n["type"] == DeviceType.DOOR_CONTROL
                     and n["location"] == building]
        for node in door_nodes:
            actions.append(DeviceAction(
                action_id=f"act-{uuid.uuid4().hex[:8]}",
                action_type=DeviceActionType.DOOR_UNLOCK,
                target_device=node["id"],
                params={"unlock_all": True},
                status=TaskStatus.COMPLETED,
                executed_at=datetime.now(),
            ))

        # 摄像头聚焦
        cam_nodes = [n for n in all_nodes if n["type"] == DeviceType.CAMERA
                    and n["location"] == building]
        for node in cam_nodes:
            actions.append(DeviceAction(
                action_id=f"act-{uuid.uuid4().hex[:8]}",
                action_type=DeviceActionType.CAMERA_FOCUS,
                target_device=node["id"],
                params={"focus": building, "resolution": "high", "recording": True},
                status=TaskStatus.COMPLETED,
                executed_at=datetime.now(),
            ))

        # 无人机调度
        drone_nodes = [n for n in all_nodes if n["type"] == DeviceType.DRONE]
        for node in drone_nodes:
            actions.append(DeviceAction(
                action_id=f"act-{uuid.uuid4().hex[:8]}",
                action_type=DeviceActionType.DRONE_DISPATCH,
                target_device=node["id"],
                params={"destination": building, "mode": "patrol", "altitude": 50},
                status=TaskStatus.COMPLETED,
                executed_at=datetime.now(),
            ))

    elif intent.event_type == EventType.INTRUSION:
        # 门禁锁定
        door_nodes = [n for n in all_nodes if n["type"] == DeviceType.DOOR_CONTROL
                     and n["location"] == building]
        for node in door_nodes:
            actions.append(DeviceAction(
                action_id=f"act-{uuid.uuid4().hex[:8]}",
                action_type=DeviceActionType.DOOR_LOCK,
                target_device=node["id"],
                params={"lock_all": True, "reason": "安全事件"},
                status=TaskStatus.COMPLETED,
                executed_at=datetime.now(),
            ))

        # 告警
        actions.append(DeviceAction(
            action_id=f"act-{uuid.uuid4().hex[:8]}",
            action_type=DeviceActionType.ALARM,
            target_device="security-center",
            params={"level": "critical", "location": building},
            status=TaskStatus.COMPLETED,
            executed_at=datetime.now(),
        ))

    elif intent.event_type == EventType.EXAM:
        # 考试期间不需要设备联动，只需要网络策略
        pass

    elif intent.event_type in [EventType.CONGESTION, EventType.LINK_FAILURE]:
        # 发送通知
        pass

    return actions