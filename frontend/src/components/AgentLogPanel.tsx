import { useEffect, useRef } from 'react';
import type { A2AMessage } from '../types';

interface Props {
  messages: A2AMessage[];
}

const AGENT_NAMES: Record<string, string> = {
  'orchestrator': '编排器',
  'intent-parser': '意图解析',
  'emergency-planner': '应急规划',
  'network-policy': '网络策略',
  'device-coordinator': '设备联动',
  'semantic-router': '语义路由',
  'telemetry-verifier': '遥测验证',
  'report-agent': '复盘报告',
};

const MSG_TYPE_ICONS: Record<string, string> = {
  task_request: '📤',
  task_accept: '✅',
  result: '📋',
  error: '❌',
  status_sync: '🔄',
};

export default function AgentLogPanel({ messages }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="agent-log-panel">
      <h3>智能体通信日志</h3>
      <div className="log-list">
        {messages.length === 0 ? (
          <div className="empty-state">等待智能体通信...</div>
        ) : (
          messages.map((msg) => (
            <div key={msg.message_id} className="log-item">
              <span className="log-icon">{MSG_TYPE_ICONS[msg.message_type] || '📨'}</span>
              <span className="log-from">{AGENT_NAMES[msg.from_agent] || msg.from_agent}</span>
              <span className="log-arrow">→</span>
              <span className="log-to">{AGENT_NAMES[msg.to_agent] || msg.to_agent}</span>
              <span className="log-type">[{msg.message_type}]</span>
              <div className="log-payload">
                {JSON.stringify(msg.payload).substring(0, 100)}
              </div>
            </div>
          ))
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}