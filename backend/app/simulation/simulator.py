"""网络仿真引擎 — 纯 Python 实现，支持策略执行、遥测生成、故障注入"""
from __future__ import annotations
import copy
import random
import time
import uuid
from datetime import datetime
from typing import Optional

from .topology import TOPOLOGY, DeviceStatus, LinkStatus
from ..models.schemas import (
    QoSPolicy, ACLPolicy, RoutePolicy, PolicyBundle,
    PolicyDiff, TelemetrySnapshot,
)


class NetworkSimulator:
    """校园网络仿真器"""

    def __init__(self):
        # 深拷贝拓扑，避免修改原始定义
        self.nodes = {k: dict(v) for k, v in TOPOLOGY["nodes"].items()}
        self.links: list[dict] = copy.deepcopy(TOPOLOGY["links"])
        self._link_index: dict[str, dict] = {l["id"]: l for l in self.links}
        # 当前生效的策略
        self.active_qos: dict[str, QoSPolicy] = {}
        self.active_acl: dict[str, ACLPolicy] = {}
        self.active_routes: dict[str, RoutePolicy] = {}
        # 策略快照（用于 diff）
        self._policy_snapshot: Optional[PolicyBundle] = None
        # 流量模拟
        self._traffic_loads: dict[str, float] = {}  # link_id -> load_ratio
        # 事件日志
        self.events: list[dict] = []

    # ---- 拓扑查询 ----

    def get_all_nodes(self) -> list[dict]:
        return list(self.nodes.values())

    def get_all_links(self) -> list[dict]:
        return self.links

    def get_node(self, node_id: str) -> Optional[dict]:
        return self.nodes.get(node_id)

    def get_link(self, link_id: str) -> Optional[dict]:
        return self._link_index.get(link_id)

    def find_links_by_device(self, device_id: str) -> list[dict]:
        return [l for l in self.links if l["source"] == device_id or l["target"] == device_id]

    def get_building_devices(self, building: str) -> list[str]:
        return [nid for nid, n in self.nodes.items() if n["location"] == building]

    def get_neighbors(self, device_id: str) -> list[str]:
        neighbors = []
        for l in self.links:
            if l["source"] == device_id:
                neighbors.append(l["target"])
            elif l["target"] == device_id:
                neighbors.append(l["source"])
        return neighbors

    # ---- 策略执行 ----

    def take_policy_snapshot(self):
        self._policy_snapshot = PolicyBundle(
            bundle_id=str(uuid.uuid4()),
            scenario_id="snapshot",
            qos_policies=list(self.active_qos.values()),
            acl_policies=list(self.active_acl.values()),
            route_policies=list(self.active_routes.values()),
        )

    def apply_policy_bundle(self, bundle: PolicyBundle) -> PolicyDiff:
        """应用策略集合并返回 diff"""
        before = self._policy_snapshot or PolicyBundle(
            bundle_id="before", scenario_id=bundle.scenario_id,
        )

        added_qos, removed_qos = [], []
        added_acl, removed_acl = [], []
        added_routes, removed_routes = [], []

        # 应用 QoS
        for qos in bundle.qos_policies:
            if qos.policy_id not in self.active_qos:
                added_qos.append(qos)
            self.active_qos[qos.policy_id] = qos
            self._log_event("qos_applied", {
                "policy_id": qos.policy_id, "device": qos.target_device,
                "priority": qos.priority, "bw_limit": qos.bandwidth_limit_mbps,
            })

        # 应用 ACL
        for acl in bundle.acl_policies:
            if acl.policy_id not in self.active_acl:
                added_acl.append(acl)
            self.active_acl[acl.policy_id] = acl
            self._log_event("acl_applied", {
                "policy_id": acl.policy_id, "device": acl.target_device,
                "action": acl.action,
            })

        # 应用路由
        for route in bundle.route_policies:
            if route.policy_id not in self.active_routes:
                added_routes.append(route)
            self.active_routes[route.policy_id] = route
            self._log_event("route_applied", {
                "policy_id": route.policy_id, "path": route.primary_path,
            })

        after = PolicyBundle(
            bundle_id=str(uuid.uuid4()),
            scenario_id=bundle.scenario_id,
            qos_policies=list(self.active_qos.values()),
            acl_policies=list(self.active_acl.values()),
            route_policies=list(self.active_routes.values()),
            generated_at=datetime.now(),
        )

        self._policy_snapshot = after

        return PolicyDiff(
            before=before, after=after,
            added_qos=added_qos, removed_qos=removed_qos,
            added_acl=added_acl, removed_acl=removed_acl,
            added_routes=added_routes, removed_routes=removed_routes,
        )

    def clear_policies(self):
        self.active_qos.clear()
        self.active_acl.clear()
        self.active_routes.clear()
        self._policy_snapshot = None
        self._log_event("policies_cleared", {})

    # ---- 故障注入 ----

    def inject_link_failure(self, link_id: str):
        link = self._link_index.get(link_id)
        if link:
            link["status"] = LinkStatus.DOWN
            self._log_event("link_failure", {"link_id": link_id,
                            "source": link["source"], "target": link["target"]})

    def inject_link_congestion(self, link_id: str, load_ratio: float = 0.95):
        link = self._link_index.get(link_id)
        if link:
            link["status"] = LinkStatus.CONGESTED
            self._traffic_loads[link_id] = load_ratio
            self._log_event("link_congestion", {
                "link_id": link_id, "load_ratio": load_ratio,
            })

    def inject_device_offline(self, device_id: str):
        if device_id in self.nodes:
            self.nodes[device_id]["status"] = DeviceStatus.OFFLINE
            self._log_event("device_offline", {"device_id": device_id})

    def repair_link(self, link_id: str):
        link = self._link_index.get(link_id)
        if link:
            link["status"] = LinkStatus.UP
            self._traffic_loads.pop(link_id, None)
            self._log_event("link_repaired", {"link_id": link_id})

    def repair_device(self, device_id: str):
        if device_id in self.nodes:
            self.nodes[device_id]["status"] = DeviceStatus.ONLINE
            self._log_event("device_repaired", {"device_id": device_id})

    # ---- 遥测生成 ----

    def collect_telemetry(self) -> TelemetrySnapshot:
        """收集当前全网遥测数据"""
        link_metrics = []
        for link in self.links:
            # 基础指标
            base_latency = link["latency_ms"]
            base_bandwidth = link["bandwidth_mbps"]

            # 根据 QoS 策略和链路状态调整
            latency = base_latency
            packet_loss = 0.0
            throughput = base_bandwidth * 0.3  # 默认 30% 利用率

            if link["status"] == LinkStatus.DOWN:
                latency = -1
                packet_loss = 100.0
                throughput = 0
            elif link["status"] == LinkStatus.CONGESTED:
                load = self._traffic_loads.get(link["id"], 0.9)
                latency = base_latency * (1 + load * 5)
                packet_loss = load * 5.0
                throughput = base_bandwidth * load * 0.7

            # 模拟 QoS 优先级效果
            qos_bonus = 1.0
            for qos in self.active_qos.values():
                if qos.target_device == link["source"] or qos.target_device == link["target"]:
                    qos_bonus = max(0.3, 1.0 - qos.priority * 0.1)
                    latency *= qos_bonus
                    packet_loss *= qos_bonus

            # 添加随机抖动
            latency += random.uniform(-0.1, 0.3)
            packet_loss = max(0, packet_loss + random.uniform(-0.2, 0.2))

            link_metrics.append({
                "link_id": link["id"],
                "source": link["source"],
                "target": link["target"],
                "status": link["status"],
                "latency_ms": round(latency, 2),
                "packet_loss_pct": round(packet_loss, 2),
                "throughput_mbps": round(throughput, 2),
                "bandwidth_mbps": link["bandwidth_mbps"],
                "utilization_pct": round(throughput / link["bandwidth_mbps"] * 100, 1) if link["bandwidth_mbps"] > 0 else 0,
            })

        device_status = {}
        for nid, node in self.nodes.items():
            device_status[nid] = node.get("status", DeviceStatus.ONLINE)

        # 整体健康判断
        offline_count = sum(1 for s in device_status.values() if s == DeviceStatus.OFFLINE)
        down_links = sum(1 for l in link_metrics if l["status"] == LinkStatus.DOWN)
        congested_links = sum(1 for l in link_metrics if l["status"] == LinkStatus.CONGESTED)

        if offline_count > 0 or down_links > 0:
            overall = "degraded"
        elif congested_links > 2:
            overall = "warning"
        else:
            overall = "normal"

        return TelemetrySnapshot(
            timestamp=datetime.now(),
            link_metrics=link_metrics,
            device_status=device_status,
            overall_health=overall,
        )

    # ---- 内部方法 ----

    def _log_event(self, event_type: str, data: dict):
        self.events.append({
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "data": data,
        })

    def reset(self):
        """重置仿真器到初始状态"""
        self.nodes = {k: dict(v) for k, v in TOPOLOGY["nodes"].items()}
        self.links = copy.deepcopy(TOPOLOGY["links"])
        self._link_index = {l["id"]: l for l in self.links}
        self.active_qos.clear()
        self.active_acl.clear()
        self.active_routes.clear()
        self._policy_snapshot = None
        self._traffic_loads.clear()
        self.events.clear()


# 全局单例
simulator = NetworkSimulator()