import type { TaskNode } from '../types';

interface Props {
  nodes: TaskNode[];
  phase: string;
}

const STATUS_COLORS: Record<string, string> = {
  pending: '#bdc3c7',
  in_progress: '#3498db',
  completed: '#2ecc71',
  failed: '#e74c3c',
};

const STATUS_LABELS: Record<string, string> = {
  pending: '等待',
  in_progress: '执行中',
  completed: '完成',
  failed: '失败',
};

const AGENT_NAMES: Record<string, string> = {
  'intent-parser': '意图解析',
  'emergency-planner': '应急规划',
  'network-policy': '网络策略',
  'device-coordinator': '设备联动',
  'semantic-router': '语义路由',
  'telemetry-verifier': '遥测验证',
  'report-agent': '复盘报告',
};

export default function TaskFlowPanel({ nodes, phase }: Props) {
  return (
    <div className="task-flow-panel">
      <h3>任务流程</h3>
      <div className="phase-badge">当前阶段: {phase}</div>
      {nodes.length === 0 ? (
        <div className="empty-state">等待任务执行...</div>
      ) : (
        <div className="task-list">
          {nodes.map((node, idx) => (
            <div
              key={node.task_id}
              className={`task-card ${node.status}`}
            >
              <div className="task-header">
                <span className="task-idx">#{idx + 1}</span>
                <span className="task-name">{node.name}</span>
                <span
                  className="task-status"
                  style={{ color: STATUS_COLORS[node.status] }}
                >
                  {STATUS_LABELS[node.status]}
                </span>
              </div>
              <div className="task-body">
                <div className="task-desc">{node.description}</div>
                <div className="task-agent">
                  执行: {AGENT_NAMES[node.assigned_agent] || node.assigned_agent}
                </div>
                {node.depends_on.length > 0 && (
                  <div className="task-deps">
                    依赖: {node.depends_on.join(', ')}
                  </div>
                )}
              </div>
              <div
                className="task-progress-bar"
                style={{
                  background: node.status === 'completed'
                    ? '#2ecc71'
                    : node.status === 'in_progress'
                    ? '#3498db'
                    : '#bdc3c7',
                  width: node.status === 'completed' ? '100%'
                    : node.status === 'in_progress' ? '60%'
                    : '0%',
                }}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}