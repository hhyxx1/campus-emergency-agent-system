"""策略 MCP Server — 网络策略下发和执行"""
from .base import MCPServer, MCPTool
from ..simulation import simulator
from ..models.schemas import PolicyBundle, PolicyDiff


policy_server = MCPServer(
    name="policy-server",
    description="网络策略下发服务，支持 QoS、ACL、路由策略的部署和回滚",
)


def _apply_policy(policy_bundle: dict, **kwargs) -> dict:
    """下发策略集"""
    bundle = PolicyBundle(**policy_bundle)
    diff = simulator.apply_policy_bundle(bundle)
    return diff.model_dump(mode="json")


def _clear_policies(**kwargs) -> dict:
    """清除所有策略"""
    simulator.clear_policies()
    return {"status": "cleared"}


def _get_active_policies(**kwargs) -> dict:
    """获取当前生效的策略"""
    return {
        "qos": [p.model_dump() for p in simulator.active_qos.values()],
        "acl": [p.model_dump() for p in simulator.active_acl.values()],
        "routes": [p.model_dump() for p in simulator.active_routes.values()],
    }


def _inject_link_failure(link_id: str, **kwargs) -> dict:
    simulator.inject_link_failure(link_id)
    return {"status": "injected", "link_id": link_id}


def _inject_congestion(link_id: str, load_ratio: float = 0.95, **kwargs) -> dict:
    simulator.inject_link_congestion(link_id, load_ratio)
    return {"status": "injected", "link_id": link_id, "load_ratio": load_ratio}


def _repair_link(link_id: str, **kwargs) -> dict:
    simulator.repair_link(link_id)
    return {"status": "repaired", "link_id": link_id}


policy_server.register_tool(MCPTool(
    name="apply_policy",
    description="下发网络策略集（QoS/ACL/路由）",
    parameters={"type": "object", "properties": {"policy_bundle": {"type": "object"}}, "required": ["policy_bundle"]},
    handler=_apply_policy,
))
policy_server.register_tool(MCPTool(
    name="clear_policies",
    description="清除所有生效的网络策略",
    parameters={"type": "object", "properties": {}, "required": []},
    handler=_clear_policies,
))
policy_server.register_tool(MCPTool(
    name="get_active_policies",
    description="获取当前所有生效的网络策略",
    parameters={"type": "object", "properties": {}, "required": []},
    handler=_get_active_policies,
))
policy_server.register_tool(MCPTool(
    name="inject_link_failure",
    description="注入链路故障",
    parameters={"type": "object", "properties": {"link_id": {"type": "string"}}, "required": ["link_id"]},
    handler=_inject_link_failure,
))
policy_server.register_tool(MCPTool(
    name="inject_congestion",
    description="注入链路拥塞",
    parameters={
        "type": "object",
        "properties": {"link_id": {"type": "string"}, "load_ratio": {"type": "number"}},
        "required": ["link_id"],
    },
    handler=_inject_congestion,
))
policy_server.register_tool(MCPTool(
    name="repair_link",
    description="修复链路",
    parameters={"type": "object", "properties": {"link_id": {"type": "string"}}, "required": ["link_id"]},
    handler=_repair_link,
))