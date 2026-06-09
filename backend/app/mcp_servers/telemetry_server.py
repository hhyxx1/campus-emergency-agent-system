"""遥测 MCP Server — 网络遥测数据采集和验证"""
from .base import MCPServer, MCPTool
from ..simulation import simulator
from ..models.schemas import VerificationResult


telemetry_server = MCPServer(
    name="telemetry-server",
    description="网络遥测数据采集服务，提供链路延迟、丢包、吞吐量等指标",
)


def _collect_telemetry(**kwargs) -> dict:
    """收集全网遥测快照"""
    snapshot = simulator.collect_telemetry()
    return snapshot.model_dump(mode="json")


def _get_link_metrics(link_id: str, **kwargs) -> dict:
    """获取指定链路的遥测指标"""
    snapshot = simulator.collect_telemetry()
    for m in snapshot.link_metrics:
        if m["link_id"] == link_id:
            return m
    raise ValueError(f"链路 {link_id} 不存在")


def _verify_intent_achievement(
    scenario_id: str,
    target_metrics: dict,
    **kwargs,
) -> dict:
    """验证意图是否达成"""
    snapshot = simulator.collect_telemetry()
    sla_results = {}
    anomalies = []

    # 检查关键链路延迟
    if "latency_threshold_ms" in target_metrics:
        for m in snapshot.link_metrics:
            if m["link_id"] in target_metrics.get("key_links", []):
                sla_key = f"latency_{m['link_id']}"
                actual = m["latency_ms"]
                threshold = target_metrics["latency_threshold_ms"]
                passed = actual >= 0 and actual <= threshold
                sla_results[sla_key] = {"actual": actual, "threshold": threshold, "passed": passed}
                if not passed:
                    anomalies.append(f"链路 {m['link_id']} 延迟 {actual}ms 超过阈值 {threshold}ms")

    # 检查丢包
    if "packet_loss_threshold_pct" in target_metrics:
        for m in snapshot.link_metrics:
            if m["link_id"] in target_metrics.get("key_links", []):
                sla_key = f"loss_{m['link_id']}"
                actual = m["packet_loss_pct"]
                threshold = target_metrics["packet_loss_threshold_pct"]
                passed = actual <= threshold
                sla_results[sla_key] = {"actual": actual, "threshold": threshold, "passed": passed}
                if not passed:
                    anomalies.append(f"链路 {m['link_id']} 丢包 {actual}% 超过阈值 {threshold}%")

    # 检查带宽保障
    if "bandwidth_guarantee_mbps" in target_metrics:
        for m in snapshot.link_metrics:
            if m["link_id"] in target_metrics.get("key_links", []):
                sla_key = f"bw_{m['link_id']}"
                actual = m["throughput_mbps"]
                threshold = target_metrics["bandwidth_guarantee_mbps"]
                passed = actual >= threshold
                sla_results[sla_key] = {"actual": actual, "threshold": threshold, "passed": passed}
                if not passed:
                    anomalies.append(f"链路 {m['link_id']} 吞吐 {actual}Mbps 低于保障 {threshold}Mbps")

    # 检查设备在线状态
    if "required_devices" in target_metrics:
        for dev_id in target_metrics["required_devices"]:
            status = snapshot.device_status.get(dev_id, "offline")
            sla_key = f"device_{dev_id}"
            passed = status == "online"
            sla_results[sla_key] = {"actual": status, "threshold": "online", "passed": passed}
            if not passed:
                anomalies.append(f"设备 {dev_id} 离线")

    overall_achieved = len(anomalies) == 0 and len(sla_results) > 0

    recommendations = []
    if not overall_achieved:
        for a in anomalies:
            if "延迟" in a:
                recommendations.append(f"建议为该链路启用 QoS 优先级保障")
            elif "丢包" in a:
                recommendations.append(f"建议启用备用路径绕行")
            elif "离线" in a:
                recommendations.append(f"建议检查设备供电和网络连接")

    result = VerificationResult(
        scenario_id=scenario_id,
        intent_achieved=overall_achieved,
        sla_metrics=sla_results,
        anomalies=anomalies,
        recommendations=recommendations,
    )
    return result.model_dump(mode="json")


telemetry_server.register_tool(MCPTool(
    name="collect_telemetry",
    description="收集全网遥测快照，包含所有链路和设备的性能指标",
    parameters={"type": "object", "properties": {}, "required": []},
    handler=_collect_telemetry,
))
telemetry_server.register_tool(MCPTool(
    name="get_link_metrics",
    description="获取指定链路的详细遥测指标",
    parameters={"type": "object", "properties": {"link_id": {"type": "string"}}, "required": ["link_id"]},
    handler=_get_link_metrics,
))
telemetry_server.register_tool(MCPTool(
    name="verify_intent_achievement",
    description="验证应急意图是否达成，对比实际指标与目标 SLA",
    parameters={
        "type": "object",
        "properties": {
            "scenario_id": {"type": "string"},
            "target_metrics": {"type": "object"},
        },
        "required": ["scenario_id", "target_metrics"],
    },
    handler=_verify_intent_achievement,
))