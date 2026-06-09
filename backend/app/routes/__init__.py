"""路由初始化"""
from .emergency import router as emergency_router
from .ws_manager import ws_manager

__all__ = ["emergency_router", "ws_manager"]