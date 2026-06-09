"""校园网络拓扑定义"""
from __future__ import annotations
from enum import Enum
from typing import Optional


class DeviceType(str, Enum):
    CORE_SWITCH = "core_switch"
    BUILDING_SWITCH = "building_switch"
    CAMERA = "camera"
    AP = "ap"
    SERVER = "server"
    BROADCAST = "broadcast"
    DOOR_CONTROL = "door_control"
    DRONE = "drone"


class DeviceStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


class LinkStatus(str, Enum):
    UP = "up"
    DOWN = "down"
    CONGESTED = "congested"


# 校园拓扑定义
TOPOLOGY = {
    "nodes": {
        # 核心层
        "core-sw-01": {
            "id": "core-sw-01",
            "name": "核心交换机",
            "type": DeviceType.CORE_SWITCH,
            "location": "网络中心",
            "x": 500, "y": 300,
        },
        # 汇聚层 — 各楼宇交换机
        "bld-lib-sw": {
            "id": "bld-lib-sw",
            "name": "图书馆交换机",
            "type": DeviceType.BUILDING_SWITCH,
            "location": "图书馆",
            "x": 300, "y": 150,
        },
        "bld-teach-sw": {
            "id": "bld-teach-sw",
            "name": "教学楼交换机",
            "type": DeviceType.BUILDING_SWITCH,
            "location": "教学楼",
            "x": 700, "y": 150,
        },
        "bld-dorm-sw": {
            "id": "bld-dorm-sw",
            "name": "宿舍区交换机",
            "type": DeviceType.BUILDING_SWITCH,
            "location": "宿舍区",
            "x": 800, "y": 450,
        },
        "bld-admin-sw": {
            "id": "bld-admin-sw",
            "name": "行政楼交换机",
            "type": DeviceType.BUILDING_SWITCH,
            "location": "行政楼",
            "x": 200, "y": 450,
        },
        "bld-canteen-sw": {
            "id": "bld-canteen-sw",
            "name": "食堂交换机",
            "type": DeviceType.BUILDING_SWITCH,
            "location": "食堂",
            "x": 500, "y": 500,
        },
        # 接入层 — 图书馆设备
        "cam-lib-01": {
            "id": "cam-lib-01", "name": "图书馆摄像头-1F",
            "type": DeviceType.CAMERA, "location": "图书馆1F", "x": 230, "y": 80,
        },
        "cam-lib-02": {
            "id": "cam-lib-02", "name": "图书馆摄像头-3F",
            "type": DeviceType.CAMERA, "location": "图书馆3F", "x": 300, "y": 60,
        },
        "cam-lib-03": {
            "id": "cam-lib-03", "name": "图书馆摄像头-出口",
            "type": DeviceType.CAMERA, "location": "图书馆出口", "x": 370, "y": 100,
        },
        "broadcast-lib": {
            "id": "broadcast-lib", "name": "图书馆广播",
            "type": DeviceType.BROADCAST, "location": "图书馆", "x": 270, "y": 120,
        },
        "door-lib": {
            "id": "door-lib", "name": "图书馆门禁",
            "type": DeviceType.DOOR_CONTROL, "location": "图书馆", "x": 350, "y": 90,
        },
        # 接入层 — 教学楼设备
        "cam-teach-01": {
            "id": "cam-teach-01", "name": "教学楼摄像头-东",
            "type": DeviceType.CAMERA, "location": "教学楼东", "x": 650, "y": 80,
        },
        "cam-teach-02": {
            "id": "cam-teach-02", "name": "教学楼摄像头-西",
            "type": DeviceType.CAMERA, "location": "教学楼西", "x": 750, "y": 80,
        },
        "ap-teach": {
            "id": "ap-teach", "name": "教学楼AP",
            "type": DeviceType.AP, "location": "教学楼", "x": 700, "y": 100,
        },
        "server-exam": {
            "id": "server-exam", "name": "考试服务器",
            "type": DeviceType.SERVER, "location": "教学楼机房", "x": 720, "y": 60,
        },
        "broadcast-teach": {
            "id": "broadcast-teach", "name": "教学楼广播",
            "type": DeviceType.BROADCAST, "location": "教学楼", "x": 680, "y": 130,
        },
        # 接入层 — 宿舍区设备
        "ap-dorm-01": {
            "id": "ap-dorm-01", "name": "宿舍AP-1",
            "type": DeviceType.AP, "location": "宿舍1栋", "x": 780, "y": 400,
        },
        "ap-dorm-02": {
            "id": "ap-dorm-02", "name": "宿舍AP-2",
            "type": DeviceType.AP, "location": "宿舍2栋", "x": 830, "y": 420,
        },
        # 接入层 — 行政楼设备
        "cam-admin-01": {
            "id": "cam-admin-01", "name": "行政楼摄像头",
            "type": DeviceType.CAMERA, "location": "行政楼入口", "x": 170, "y": 420,
        },
        "server-admin": {
            "id": "server-admin", "name": "管理服务器",
            "type": DeviceType.SERVER, "location": "行政楼机房", "x": 200, "y": 400,
        },
        # 无人机
        "drone-01": {
            "id": "drone-01", "name": "巡检无人机-1号",
            "type": DeviceType.DRONE, "location": "充电坪", "x": 100, "y": 300,
        },
    },
    "links": [
        # 核心 ↔ 各楼宇 (主链路)
        {"id": "link-core-lib", "source": "core-sw-01", "target": "bld-lib-sw",
         "bandwidth_mbps": 10000, "latency_ms": 1.0, "status": LinkStatus.UP},
        {"id": "link-core-teach", "source": "core-sw-01", "target": "bld-teach-sw",
         "bandwidth_mbps": 10000, "latency_ms": 0.8, "status": LinkStatus.UP},
        {"id": "link-core-dorm", "source": "core-sw-01", "target": "bld-dorm-sw",
         "bandwidth_mbps": 10000, "latency_ms": 1.2, "status": LinkStatus.UP},
        {"id": "link-core-admin", "source": "core-sw-01", "target": "bld-admin-sw",
         "bandwidth_mbps": 10000, "latency_ms": 0.5, "status": LinkStatus.UP},
        {"id": "link-core-canteen", "source": "core-sw-01", "target": "bld-canteen-sw",
         "bandwidth_mbps": 5000, "latency_ms": 1.5, "status": LinkStatus.UP},
        # 备用链路
        {"id": "link-lib-teach-backup", "source": "bld-lib-sw", "target": "bld-teach-sw",
         "bandwidth_mbps": 2000, "latency_ms": 2.0, "status": LinkStatus.UP},
        {"id": "link-dorm-admin-backup", "source": "bld-dorm-sw", "target": "bld-admin-sw",
         "bandwidth_mbps": 2000, "latency_ms": 1.8, "status": LinkStatus.UP},
        # 接入链路
        {"id": "link-lib-cam01", "source": "bld-lib-sw", "target": "cam-lib-01",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-lib-cam02", "source": "bld-lib-sw", "target": "cam-lib-02",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-lib-cam03", "source": "bld-lib-sw", "target": "cam-lib-03",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-lib-broadcast", "source": "bld-lib-sw", "target": "broadcast-lib",
         "bandwidth_mbps": 500, "latency_ms": 0.2, "status": LinkStatus.UP},
        {"id": "link-lib-door", "source": "bld-lib-sw", "target": "door-lib",
         "bandwidth_mbps": 200, "latency_ms": 0.2, "status": LinkStatus.UP},
        {"id": "link-teach-cam01", "source": "bld-teach-sw", "target": "cam-teach-01",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-teach-cam02", "source": "bld-teach-sw", "target": "cam-teach-02",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-teach-ap", "source": "bld-teach-sw", "target": "ap-teach",
         "bandwidth_mbps": 2000, "latency_ms": 0.5, "status": LinkStatus.UP},
        {"id": "link-teach-server", "source": "bld-teach-sw", "target": "server-exam",
         "bandwidth_mbps": 5000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-teach-broadcast", "source": "bld-teach-sw", "target": "broadcast-teach",
         "bandwidth_mbps": 500, "latency_ms": 0.2, "status": LinkStatus.UP},
        {"id": "link-dorm-ap01", "source": "bld-dorm-sw", "target": "ap-dorm-01",
         "bandwidth_mbps": 2000, "latency_ms": 0.5, "status": LinkStatus.UP},
        {"id": "link-dorm-ap02", "source": "bld-dorm-sw", "target": "ap-dorm-02",
         "bandwidth_mbps": 2000, "latency_ms": 0.5, "status": LinkStatus.UP},
        {"id": "link-admin-cam", "source": "bld-admin-sw", "target": "cam-admin-01",
         "bandwidth_mbps": 1000, "latency_ms": 0.3, "status": LinkStatus.UP},
        {"id": "link-admin-server", "source": "bld-admin-sw", "target": "server-admin",
         "bandwidth_mbps": 5000, "latency_ms": 0.3, "status": LinkStatus.UP},
    ],
}

# 设备所属楼宇映射
DEVICE_BUILDING_MAP: dict[str, str] = {}
for node_id, node in TOPOLOGY["nodes"].items():
    DEVICE_BUILDING_MAP[node_id] = node["location"]