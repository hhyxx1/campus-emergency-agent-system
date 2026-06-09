"""系统核心数据模型 — 所有 Agent 和 MCP 工具共享的结构化契约"""
from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ---------- 意图层 ----------

class EventType(str, Enum):
    FIRE = "fire"
    EXAM = "exam"
    CONGESTION = "congestion"
    LINK_FAILURE = "link_failure"
    DEVICE_OFFLINE = "device_offline"
    INTRUSION = "intrusion"
    OTHER = "other"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Location(BaseModel):
    building: str
    floor: Optional[int] = None
    area: Optional[str] = None


class Intent(BaseModel):
    """意图解析 Agent 输出的结构化意图"""
    event_type: EventType
    risk_level: RiskLevel
    location: Location
    description: str
    affected_devices: list[str] = Field(default_factory=list)
    required_actions: list[str] = Field(default_factory=list)
    priority_targets: list[str] = Field(default_factory=list)
    raw_input: str


# ---------- 任务层 ----------

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskNode(BaseModel):
    """应急规划 Agent 输出的单个任务节点"""
    task_id: str
    name: str
    description: str
    assigned_agent: str
    depends_on: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    input_params: dict = Field(default_factory=dict)
    output_result: Optional[dict] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TaskDAG(BaseModel):
    """应急规划 Agent 输出的任务 DAG"""
    scenario_id: str
    intent: Intent
    nodes: list[TaskNode]
    created_at: datetime = Field(default_factory=datetime.now)


# ---------- 策略层 ----------

class QoSPolicy(BaseModel):
    """QoS 策略"""
    policy_id: str
    target_device: str
    target_interface: Optional[str] = None
    priority: int = Field(ge=0, le=7)
    bandwidth_limit_mbps: Optional[int] = None
    guaranteed_bandwidth_mbps: Optional[int] = None
    dscp_mark: Optional[int] = None
    description: str


class ACLPolicy(BaseModel):
    """ACL 策略"""
    policy_id: str
    target_device: str
    action: str  # permit / deny
    source_ip: Optional[str] = None
    dest_ip: Optional[str] = None
    protocol: Optional[str] = None
    port: Optional[int] = None
    description: str


class RoutePolicy(BaseModel):
    """路由策略"""
    policy_id: str
    source_device: str
    dest_device: str
    primary_path: list[str]
    backup_path: Optional[list[str]] = None
    metric: int = 1
    description: str


class PolicyBundle(BaseModel):
    """网络策略 Agent 输出的策略集合"""
    bundle_id: str
    scenario_id: str
    qos_policies: list[QoSPolicy] = Field(default_factory=list)
    acl_policies: list[ACLPolicy] = Field(default_factory=list)
    route_policies: list[RoutePolicy] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.now)


class PolicyDiff(BaseModel):
    """策略变更对比"""
    before: PolicyBundle
    after: PolicyBundle
    added_qos: list[QoSPolicy] = Field(default_factory=list)
    removed_qos: list[QoSPolicy] = Field(default_factory=list)
    added_acl: list[ACLPolicy] = Field(default_factory=list)
    removed_acl: list[ACLPolicy] = Field(default_factory=list)
    added_routes: list[RoutePolicy] = Field(default_factory=list)
    removed_routes: list[RoutePolicy] = Field(default_factory=list)


# ---------- 设备联动层 ----------

class DeviceActionType(str, Enum):
    BROADCAST = "broadcast"
    CAMERA_FOCUS = "camera_focus"
    DOOR_UNLOCK = "door_unlock"
    DOOR_LOCK = "door_lock"
    ALARM = "alarm"
    SMS = "sms"
    DRONE_DISPATCH = "drone_dispatch"


class DeviceAction(BaseModel):
    """设备联动 Agent 输出的设备动作"""
    action_id: str
    action_type: DeviceActionType
    target_device: str
    params: dict = Field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    executed_at: Optional[datetime] = None


# ---------- 遥测层 ----------

class TelemetrySnapshot(BaseModel):
    """遥测验证 Agent 读取的遥测快照"""
    timestamp: datetime = Field(default_factory=datetime.now)
    link_metrics: list[dict] = Field(default_factory=list)
    device_status: dict[str, str] = Field(default_factory=dict)
    overall_health: str = "normal"


class VerificationResult(BaseModel):
    """遥测验证 Agent 输出的验证结论"""
    scenario_id: str
    intent_achieved: bool
    sla_metrics: dict[str, dict] = Field(default_factory=dict)
    anomalies: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    verified_at: datetime = Field(default_factory=datetime.now)


# ---------- 智能体互联网层 ----------

class AgentCapability(BaseModel):
    """Agent 能力描述"""
    name: str
    description: str
    input_schema: str
    output_schema: str


class AgentRegistration(BaseModel):
    """Agent 注册信息"""
    agent_id: str
    agent_name: str
    role: str
    capabilities: list[AgentCapability]
    endpoint: str
    trust_level: int = Field(ge=0, le=5, default=3)
    is_available: bool = True
    registered_at: datetime = Field(default_factory=datetime.now)


class A2AMessage(BaseModel):
    """A2A 消息协议"""
    message_id: str
    from_agent: str
    to_agent: str
    message_type: str  # task_request / task_accept / result / error / status_sync
    payload: dict = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class AgentMessage(BaseModel):
    """Agent 间通信消息"""
    id: str
    from_agent: str
    to_agent: str
    content: dict
    timestamp: datetime = Field(default_factory=datetime.now)


# ---------- 场景/系统层 ----------

class EmergencyScenario(BaseModel):
    """应急场景"""
    scenario_id: str
    title: str
    description: str
    template_input: str
    event_type: EventType
    risk_level: RiskLevel


class SystemState(BaseModel):
    """系统状态快照（用于前端轮询/WebSocket 推送）"""
    scenario_id: Optional[str] = None
    phase: str = "idle"  # idle / parsing / planning / executing / verifying / done
    intent: Optional[Intent] = None
    task_dag: Optional[TaskDAG] = None
    policy_bundle: Optional[PolicyBundle] = None
    policy_diff: Optional[PolicyDiff] = None
    device_actions: list[DeviceAction] = Field(default_factory=list)
    telemetry: Optional[TelemetrySnapshot] = None
    verification: Optional[VerificationResult] = None
    agent_messages: list[A2AMessage] = Field(default_factory=list)
    report: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.now)