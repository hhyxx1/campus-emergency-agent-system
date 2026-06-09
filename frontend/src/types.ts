// TypeScript types matching backend schemas
export type EventType = 'fire' | 'exam' | 'congestion' | 'link_failure' | 'device_offline' | 'intrusion' | 'other';
export type RiskLevel = 'low' | 'medium' | 'high' | 'critical';
export type TaskStatus = 'pending' | 'in_progress' | 'completed' | 'failed';

export interface Location {
  building: string;
  floor?: number;
  area?: string;
}

export interface Intent {
  event_type: EventType;
  risk_level: RiskLevel;
  location: Location;
  description: string;
  affected_devices: string[];
  required_actions: string[];
  priority_targets: string[];
  raw_input: string;
}

export interface TaskNode {
  task_id: string;
  name: string;
  description: string;
  assigned_agent: string;
  depends_on: string[];
  status: TaskStatus;
  input_params: Record<string, unknown>;
  output_result?: Record<string, unknown>;
}

export interface TaskDAG {
  scenario_id: string;
  intent: Intent;
  nodes: TaskNode[];
}

export interface QoSPolicy {
  policy_id: string;
  target_device: string;
  target_interface?: string;
  priority: number;
  bandwidth_limit_mbps?: number;
  guaranteed_bandwidth_mbps?: number;
  description: string;
}

export interface ACLPolicy {
  policy_id: string;
  target_device: string;
  action: string;
  source_ip?: string;
  dest_ip?: string;
  protocol?: string;
  port?: number;
  description: string;
}

export interface RoutePolicy {
  policy_id: string;
  source_device: string;
  dest_device: string;
  primary_path: string[];
  backup_path?: string[];
  description: string;
}

export interface PolicyBundle {
  bundle_id: string;
  scenario_id: string;
  qos_policies: QoSPolicy[];
  acl_policies: ACLPolicy[];
  route_policies: RoutePolicy[];
}

export interface PolicyDiff {
  before: PolicyBundle;
  after: PolicyBundle;
  added_qos: QoSPolicy[];
  added_acl: ACLPolicy[];
  added_routes: RoutePolicy[];
}

export interface DeviceAction {
  action_id: string;
  action_type: string;
  target_device: string;
  params: Record<string, unknown>;
  status: TaskStatus;
}

export interface LinkMetric {
  link_id: string;
  source: string;
  target: string;
  status: string;
  latency_ms: number;
  packet_loss_pct: number;
  throughput_mbps: number;
  bandwidth_mbps: number;
  utilization_pct: number;
}

export interface TelemetrySnapshot {
  link_metrics: LinkMetric[];
  device_status: Record<string, string>;
  overall_health: string;
}

export interface VerificationResult {
  scenario_id: string;
  intent_achieved: boolean;
  sla_metrics: Record<string, { actual: number; threshold: number; passed: boolean }>;
  anomalies: string[];
  recommendations: string[];
}

export interface A2AMessage {
  message_id: string;
  from_agent: string;
  to_agent: string;
  message_type: string;
  payload: Record<string, unknown>;
  timestamp: string;
}

export interface TopologyNode {
  id: string;
  name: string;
  type: string;
  location: string;
  x: number;
  y: number;
}

export interface TopologyLink {
  id: string;
  source: string;
  target: string;
  bandwidth_mbps: number;
  latency_ms: number;
  status: string;
}

export interface ScenarioTemplate {
  title: string;
  description: string;
  input_example: string;
  event_type: EventType;
  risk_level: RiskLevel;
}

export interface WSMessage {
  type: 'phase_change' | 'state_update' | 'error';
  data: Record<string, unknown>;
}