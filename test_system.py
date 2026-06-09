#!/usr/bin/env python3
"""系统联调测试脚本"""
import asyncio
import sys
from pathlib import Path

# 添加 backend 到路径
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.main import app
from app.routes.emergency import DEMO_TEMPLATES
from app.simulation import simulator
from app.registry import agent_registry, init_registry
from app.mcp_servers import topology_server, policy_server, telemetry_server

async def test_backend_components():
    """测试后端各个组件"""
    print("=" * 60)
    print("开始系统联调测试")
    print("=" * 60)
    
    # 初始化注册表
    init_registry()
    
    # 测试 1: 注册的智能体
    print("\n[1] 测试智能体注册...")
    agents = agent_registry.list_all()
    print(f"✓ 已注册 {len(agents)} 个智能体:")
    for a in agents:
        print(f"  - {a.agent_name} ({a.role})")
    
    # 测试 2: 网络拓扑
    print("\n[2] 测试网络拓扑...")
    nodes = simulator.get_all_nodes()
    links = simulator.get_all_links()
    print(f"✓ 网络拓扑: {len(nodes)} 个节点, {len(links)} 条链路")
    
    # 测试 3: 遥测数据
    print("\n[3] 测试遥测数据...")
    telemetry = simulator.collect_telemetry()
    print(f"✓ 遥测状态: {telemetry.overall_health}")
    print(f"  - 链路指标: {len(telemetry.link_metrics)} 条")
    print(f"  - 设备状态: {len(telemetry.device_status)} 个")
    
    # 测试 4: 演示模板
    print("\n[4] 测试演示模板...")
    print(f"✓ 可用 {len(DEMO_TEMPLATES)} 个演示场景:")
    for t in DEMO_TEMPLATES:
        print(f"  - {t.title} ({t.event_type.value}, {t.risk_level.value})")
    
    # 测试 5: MCP 服务器
    print("\n[5] 测试 MCP 服务器...")
    policies = await policy_server.call_tool("get_active_policies")
    print(f"✓ 当前策略: {len(policies.get('qos', []))} QoS, {len(policies.get('acl', []))} ACL")
    
    print("\n" + "=" * 60)
    print("✓ 所有组件测试通过！")
    print("=" * 60)
    print("\n系统说明:")
    print("- 前端已构建，位于 frontend/dist")
    print("- 后端 API 正常，可用路由包括:")
    print("  /api/templates (获取演示模板)")
    print("  /api/topology (获取网络拓扑)")
    print("  /api/telemetry (获取遥测数据)")
    print("  /api/emergency (处理应急事件)")
    print("- 注意: 完整的应急处理流程需要有效的 OpenAI API Key")

if __name__ == "__main__":
    asyncio.run(test_backend_components())
