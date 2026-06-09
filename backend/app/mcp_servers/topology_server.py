"""拓扑 MCP Server — 查询网络拓扑和设备信息"""
from .base import MCPServer, MCPTool
from ..simulation import simulator


topology_server = MCPServer(
    name="topology-server",
    description="校园网络拓扑查询服务，提供节点、链路、设备信息查询",
)


def _get_all_nodes(**kwargs) -> list[dict]:
    return simulator.get_all_nodes()


def _get_all_links(**kwargs) -> list[dict]:
    return simulator.get_all_links()


def _get_node(node_id: str, **kwargs) -> dict:
    node = simulator.get_node(node_id)
    if not node:
        raise ValueError(f"节点 {node_id} 不存在")
    return node


def _get_link(link_id: str, **kwargs) -> dict:
    link = simulator.get_link(link_id)
    if not link:
        raise ValueError(f"链路 {link_id} 不存在")
    return link


def _get_building_devices(building: str, **kwargs) -> list[str]:
    return simulator.get_building_devices(building)


def _get_neighbors(device_id: str, **kwargs) -> list[str]:
    return simulator.get_neighbors(device_id)


def _find_links_by_device(device_id: str, **kwargs) -> list[dict]:
    return simulator.find_links_by_device(device_id)


topology_server.register_tool(MCPTool(
    name="get_all_nodes",
    description="获取所有网络节点",
    parameters={"type": "object", "properties": {}, "required": []},
    handler=_get_all_nodes,
))
topology_server.register_tool(MCPTool(
    name="get_all_links",
    description="获取所有网络链路",
    parameters={"type": "object", "properties": {}, "required": []},
    handler=_get_all_links,
))
topology_server.register_tool(MCPTool(
    name="get_node",
    description="获取指定节点详情",
    parameters={"type": "object", "properties": {"node_id": {"type": "string"}}, "required": ["node_id"]},
    handler=_get_node,
))
topology_server.register_tool(MCPTool(
    name="get_link",
    description="获取指定链路详情",
    parameters={"type": "object", "properties": {"link_id": {"type": "string"}}, "required": ["link_id"]},
    handler=_get_link,
))
topology_server.register_tool(MCPTool(
    name="get_building_devices",
    description="获取指定楼宇的所有设备",
    parameters={"type": "object", "properties": {"building": {"type": "string"}}, "required": ["building"]},
    handler=_get_building_devices,
))
topology_server.register_tool(MCPTool(
    name="get_neighbors",
    description="获取指定设备的邻居节点",
    parameters={"type": "object", "properties": {"device_id": {"type": "string"}}, "required": ["device_id"]},
    handler=_get_neighbors,
))
topology_server.register_tool(MCPTool(
    name="find_links_by_device",
    description="查找与指定设备相关的所有链路",
    parameters={"type": "object", "properties": {"device_id": {"type": "string"}}, "required": ["device_id"]},
    handler=_find_links_by_device,
))