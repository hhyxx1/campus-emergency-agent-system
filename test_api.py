#!/usr/bin/env python3
"""API 端点测试脚本"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.registry import init_registry

def test_api_endpoints():
    """测试各个 API 端点"""
    print("=" * 60)
    print("开始 API 端点测试")
    print("=" * 60)
    
    init_registry()
    client = TestClient(app)
    
    tests = [
        ("GET /api/health", lambda: client.get("/api/health"), 200),
        ("GET /api/templates", lambda: client.get("/api/templates"), 200),
        ("GET /api/topology", lambda: client.get("/api/topology"), 200),
        ("GET /api/telemetry", lambda: client.get("/api/telemetry"), 200),
        ("GET /api/policies", lambda: client.get("/api/policies"), 200),
        ("GET /api/agents", lambda: client.get("/api/agents"), 200),
        ("POST /api/reset", lambda: client.post("/api/reset"), 200),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func, expected_status in tests:
        try:
            print(f"\n[测试] {test_name}")
            response = test_func()
            status_ok = response.status_code == expected_status
            
            if status_ok:
                print(f"  ✓ 返回状态: {response.status_code}")
                if response.content:
                    try:
                        data = response.json()
                        if isinstance(data, list):
                            print(f"  ✓ 返回数据: {len(data)} 项")
                        elif isinstance(data, dict):
                            print(f"  ✓ 返回数据: {list(data.keys())}")
                    except:
                        pass
                passed += 1
            else:
                print(f"  ✗ 状态错误: 期望 {expected_status}, 实际 {response.status_code}")
                failed += 1
                
        except Exception as e:
            print(f"  ✗ 异常: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return failed == 0

if __name__ == "__main__":
    success = test_api_endpoints()
    sys.exit(0 if success else 1)
