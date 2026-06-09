"""善治网 — 校园突发事件智能体互联网应急保障系统 启动入口"""
from __future__ import annotations
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .config import settings
from .registry import init_registry
from .routes import emergency_router, ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    # 启动时初始化
    init_registry()
    print("Agent Registry 已初始化，注册 7 个智能体")
    print(f"MCP 服务器: topology-server, policy-server, telemetry-server")
    print("网络仿真器: 校园拓扑已加载 (24 个节点, 22 条链路)")
    yield
    # 关闭时清理
    print("系统关闭")


app = FastAPI(
    title="善治网 - 校园突发事件智能体互联网应急保障系统",
    description="""基于多智能体互联网的校园应急保障系统。
    
    支持:
    - 自然语言应急意图解析
    - 多智能体协同任务编排
    - 网络 QoS/ACL/路由策略生成
    - 设备联动（广播、门禁、摄像头、无人机）
    - 遥测验证与闭环自愈
    - 复盘报告生成
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 配置
cors_origins = settings.CORS_ORIGINS if settings.CORS_ORIGINS != ["*"] else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(emergency_router)

# 前端静态文件路径
FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend" / "dist"


@app.get("/", include_in_schema=False)
async def root():
    """根路径 — 返回 JSON 或前端页面"""
    return {
        "name": "善治网",
        "version": "1.0.0",
        "description": "校园突发事件智能体互联网应急保障系统",
        "endpoints": {
            "emergency": "/api/emergency",
            "topology": "/api/topology",
            "telemetry": "/api/telemetry",
            "templates": "/api/templates",
            "agents": "/api/agents",
            "ws": "/ws",
            "frontend": "/app",
        },
    }


@app.get("/app", include_in_schema=False)
@app.get("/app/{full_path:path}", include_in_schema=False)
async def serve_frontend(full_path: str = ""):
    """服务前端 SPA 页面"""
    if FRONTEND_DIR.exists():
        file_path = FRONTEND_DIR / (full_path or "index.html")
        if file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(FRONTEND_DIR / "index.html"))
    return {"message": "前端未构建，请先运行 npm run build"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 端点 — 实时推送系统状态"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # 保持连接，接收客户端心跳
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    settings.validate()
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )