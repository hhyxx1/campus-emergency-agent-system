"""MCP 工具协议定义 — 所有工具的基类"""
from __future__ import annotations
from typing import Any, Callable
from pydantic import BaseModel


class MCPTool(BaseModel):
    """MCP 工具定义"""
    name: str
    description: str
    parameters: dict  # JSON Schema
    handler: Callable = None  # type: ignore

    class Config:
        arbitrary_types_allowed = True

    async def execute(self, **kwargs) -> Any:
        if self.handler:
            return self.handler(**kwargs)
        raise NotImplementedError


class MCPServer:
    """MCP 服务器基类"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.tools: dict[str, MCPTool] = {}

    def register_tool(self, tool: MCPTool):
        self.tools[tool.name] = tool

    def list_tools(self) -> list[dict]:
        return [
            {"name": t.name, "description": t.description, "parameters": t.parameters}
            for t in self.tools.values()
        ]

    async def call_tool(self, tool_name: str, **kwargs) -> Any:
        tool = self.tools.get(tool_name)
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found in MCP server '{self.name}'")
        return await tool.execute(**kwargs)