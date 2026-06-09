"""意图解析智能体 — 将自然语言应急指令转为结构化 Intent"""
from __future__ import annotations
import json
import uuid
from datetime import datetime

from ..models.schemas import Intent, EventType, RiskLevel, Location
from ..mcp_servers import topology_server


# 场景模板库 — 用于 Few-shot 匹配
SCENARIO_TEMPLATES = [
    {
        "keywords": ["火情", "火灾", "着火", "烟雾", "起火"],
        "event_type": EventType.FIRE,
        "risk_level": RiskLevel.HIGH,
        "required_actions": ["camera_monitor", "broadcast_evacuate", "door_unlock", "qos_priority"],
        "priority_targets": ["camera", "broadcast", "door_control"],
    },
    {
        "keywords": ["考试", "线上考试", "机考", "在线考试"],
        "event_type": EventType.EXAM,
        "risk_level": RiskLevel.MEDIUM,
        "required_actions": ["bandwidth_guarantee", "p2p_block", "qos_priority"],
        "priority_targets": ["server", "ap"],
    },
    {
        "keywords": ["拥塞", "拥堵", "卡顿", "带宽不足", "流量过大"],
        "event_type": EventType.CONGESTION,
        "risk_level": RiskLevel.MEDIUM,
        "required_actions": ["load_balance", "reroute", "qos_adjust"],
        "priority_targets": ["switch"],
    },
    {
        "keywords": ["链路故障", "断网", "断线", "光纤", "链路中断"],
        "event_type": EventType.LINK_FAILURE,
        "risk_level": RiskLevel.HIGH,
        "required_actions": ["backup_path", "fault_isolation", "repair"],
        "priority_targets": ["switch", "router"],
    },
    {
        "keywords": ["入侵", "非法闯入", "可疑人员", "安全威胁"],
        "event_type": EventType.INTRUSION,
        "risk_level": RiskLevel.CRITICAL,
        "required_actions": ["camera_track", "door_lock", "alarm", "drone_dispatch"],
        "priority_targets": ["camera", "door_control", "drone"],
    },
]

# 楼宇名称映射
BUILDING_ALIASES = {
    "图书馆": "图书馆", "图书": "图书馆", "lib": "图书馆",
    "教学楼": "教学楼", "教学": "教学楼", "教室": "教学楼",
    "宿舍": "宿舍区", "宿舍区": "宿舍区", "寝室": "宿舍区",
    "行政楼": "行政楼", "行政": "行政楼", "办公楼": "行政楼",
    "食堂": "食堂", "餐厅": "食堂", "饭堂": "食堂",
}


async def parse_intent(user_input: str) -> Intent:
    """解析用户自然语言指令，输出结构化 Intent"""
    input_lower = user_input.lower()

    # 1. 匹配场景模板
    matched_template = None
    for tmpl in SCENARIO_TEMPLATES:
        for kw in tmpl["keywords"]:
            if kw in user_input:
                matched_template = tmpl
                break
        if matched_template:
            break

    if not matched_template:
        matched_template = SCENARIO_TEMPLATES[0]  # 默认火情

    # 2. 提取地点
    location = Location(building="未知")
    for alias, building in BUILDING_ALIASES.items():
        if alias in user_input:
            location.building = building
            break

    # 提取楼层信息
    import re
    floor_match = re.search(r'(\d+)\s*[楼Ff]', user_input)
    if floor_match:
        location.floor = int(floor_match.group(1))

    # 提取区域
    area_keywords = ["东区", "西区", "南区", "北区", "入口", "出口", "大厅", "机房"]
    for area in area_keywords:
        if area in user_input:
            location.area = area
            break

    # 3. 查找受影响设备
    affected_devices = []
    if location.building != "未知":
        try:
            affected_devices = await topology_server.call_tool(
                "get_building_devices", building=location.building
            )
        except Exception:
            pass

    # 4. 确定风险等级
    risk_level = matched_template["risk_level"]
    if "紧急" in user_input or "立刻" in user_input or "立即" in user_input:
        risk_level = RiskLevel.CRITICAL

    # 5. 构建 Intent
    intent = Intent(
        event_type=matched_template["event_type"],
        risk_level=risk_level,
        location=location,
        description=user_input,
        affected_devices=affected_devices,
        required_actions=matched_template["required_actions"],
        priority_targets=matched_template["priority_targets"],
        raw_input=user_input,
    )

    return intent