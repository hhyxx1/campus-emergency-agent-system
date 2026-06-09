// API client - 使用绝对路径，由后端统一服务
import type { ScenarioTemplate, TopologyNode, TopologyLink, TelemetrySnapshot } from './types';

export async function fetchTemplates(): Promise<ScenarioTemplate[]> {
  const res = await fetch('/api/templates');
  return res.json();
}

export async function fetchTopology(): Promise<{ nodes: TopologyNode[]; links: TopologyLink[] }> {
  const res = await fetch('/api/topology');
  return res.json();
}

export async function fetchTelemetry(): Promise<TelemetrySnapshot> {
  const res = await fetch('/api/telemetry');
  return res.json();
}

export async function fetchPolicies() {
  const res = await fetch('/api/policies');
  return res.json();
}

export async function fetchAgents() {
  const res = await fetch('/api/agents');
  return res.json();
}

export async function submitEmergency(userInput: string) {
  const res = await fetch('/api/emergency', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ user_input: userInput }),
  });
  return res.json();
}

export async function resetSystem() {
  await fetch('/api/reset', { method: 'POST' });
}

export async function injectFault(linkId: string, faultType: string) {
  await fetch(`/api/simulate/fault?link_id=${linkId}&fault_type=${faultType}`, {
    method: 'POST',
  });
}

export function createWebSocket(): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return new WebSocket(`${protocol}//${window.location.host}/ws`);
}