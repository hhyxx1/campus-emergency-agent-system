"""网络策略智能体 — 根据任务 DAG 和拓扑生成 QoS/ACL/路由策略"""
from __future__ import annotations
import uuid

from ..models.schemas import (
    TaskDAG, PolicyBundle, QoSPolicy, ACLPolicy, RoutePolicy, EventType,
)
from ..mcp_servers import topology_server
from ..simulation.topology import DeviceType


# QoS 优先级映射
EVENT_QOS_MAP = {
    EventType.FIRE: {"camera": 6, "broadcast": 6, "door_control": 5, "drone": 5},
    EventType.EXAM: {"server": 6, "ap": 5},
    EventType.CONGESTION: {"switch": 5},
    EventType.LINK_FAILURE: {"switch": 5},
    EventType.INTRUSION: {"camera": 7, "door_control": 7, "drone": 6, "alarm": 7},
}


async def generate_network_policies(task_dag: TaskDAG) -> PolicyBundle:
    """根据任务 DAG 和拓扑生成网络策略"""
    intent = task_dag.intent
    event_type = intent.event_type
    qos_map = EVENT_QOS_MAP.get(event_type, {})

    qos_policies = []
    acl_policies = []
    route_policies = []

    # 获取拓扑中所有设备
    all_nodes = await topology_server.call_tool("get_all_nodes")

    # 为受影响的设备生成 QoS 策略
    for node in all_nodes:
        node_type = node.get("type", "")
        device_id = node["id"]

        for device_type, priority in qos_map.items():
            if device_type in node_type:
                # 同一设备可能生成多条 QoS 策略
                qos = QoSPolicy(
                    policy_id=f"qos-{uuid.uuid4().hex[:8]}",
                    target_device=device_id,
                    priority=priority,
                    guaranteed_bandwidth_mbps=500 if priority >= 6 else 200,
                    description=f"应急 QoS 优先级 {priority} - {node['name']}",
                )
                qos_policies.append(qos)

    # 为涉事楼宇的交换机生成上行链路 QoS
    building = intent.location.building
    if building != "未知":
        building_devices = await topology_server.call_tool(
            "get_building_devices", building=building
        )
        for dev_id in building_devices:
            node = await topology_server.call_tool("get_node", node_id=dev_id)
            if node["type"] in [DeviceType.BUILDING_SWITCH, DeviceType.CORE_SWITCH]:
                qos = QoSPolicy(
                    policy_id=f"qos-{uuid.uuid4().hex[:8]}",
                    target_device=dev_id,
                    priority=6,
                    guaranteed_bandwidth_mbps=2000,
                    description=f"楼宇交换机上行 QoS 保障 - {node['name']}",
                )
                qos_policies.append(qos)

    # 生成 ACL 策略（如考试场景限制 P2P）
    if event_type == EventType.EXAM:
        dorm_devices = await topology_server.call_tool(
            "get_building_devices", building="宿舍区"
        )
        for dev_id in dorm_devices:
            node = await topology_server.call_tool("get_node", node_id=dev_id)
            if node["type"] == DeviceType.AP:
                acl = ACLPolicy(
                    policy_id=f"acl-{uuid.uuid4().hex[:8]}",
                    target_device=dev_id,
                    action="deny",
                    protocol="tcp",
                    port=6881,  # BT 常用端口
                    description=f"考试期间禁止 P2P - {node['name']}",
                )
                acl_policies.append(acl)

    # 生成路由策略（链路故障场景）
    if event_type == EventType.LINK_FAILURE:
        all_links = await topology_server.call_tool("get_all_links")
        # 找到故障链路并生成备用路由
        for link in all_links:
            if building in link.get("source", "") or building in link.get("target", ""):
                route = RoutePolicy(
                    policy_id=f"route-{uuid.uuid4().hex[:8]}",
                    source_device=link["source"],
                    dest_device=link["target"],
                    primary_path=[link["source"], link["target"]],
                    backup_path=[link["source"], "core-sw-01", link["target"]],
                    description=f"故障链路 {link['id']} 备用路由",
                )
                route_policies.append(route)

    return PolicyBundle(
        bundle_id=str(uuid.uuid4()),
        scenario_id=task_dag.scenario_id,
        qos_policies=qos_policies,
        acl_policies=acl_policies,
        route_policies=route_policies,
    )