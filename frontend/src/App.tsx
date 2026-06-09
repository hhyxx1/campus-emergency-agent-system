import { useState, useEffect, useCallback, useRef } from 'react';
import TopologyPanel from './components/TopologyPanel';
import TaskFlowPanel from './components/TaskFlowPanel';
import PolicyPanel from './components/PolicyPanel';
import TelemetryPanel from './components/TelemetryPanel';
import InputPanel from './components/InputPanel';
import AgentLogPanel from './components/AgentLogPanel';
import DeviceActionsPanel from './components/DeviceActionsPanel';
import {
  fetchTemplates, fetchTopology, fetchTelemetry, fetchPolicies,
  submitEmergency, resetSystem, createWebSocket,
} from './api';
import type {
  ScenarioTemplate, TopologyNode, TopologyLink, TelemetrySnapshot,
  TaskNode, PolicyDiff, DeviceAction, A2AMessage, QoSPolicy, ACLPolicy, RoutePolicy,
} from './types';
import './App.css';

export default function App() {
  // 模板
  const [templates, setTemplates] = useState<ScenarioTemplate[]>([]);
  // 拓扑
  const [nodes, setNodes] = useState<TopologyNode[]>([]);
  const [links, setLinks] = useState<TopologyLink[]>([]);
  // 遥测
  const [telemetry, setTelemetry] = useState<TelemetrySnapshot | null>(null);
  // 任务流
  const [phase, setPhase] = useState('idle');
  const [taskNodes, setTaskNodes] = useState<TaskNode[]>([]);
  // 策略
  const [policyDiff, setPolicyDiff] = useState<PolicyDiff | null>(null);
  const [activePolicies, setActivePolicies] = useState<{
    qos: QoSPolicy[]; acl: ACLPolicy[]; routes: RoutePolicy[];
  } | null>(null);
  // 设备联动
  const [deviceActions, setDeviceActions] = useState<DeviceAction[]>([]);
  // 验证
  const [verification, setVerification] = useState<{
    intent_achieved: boolean;
    sla_metrics: Record<string, { actual: number; threshold: number; passed: boolean }>;
    anomalies: string[];
    recommendations: string[];
  } | null>(null);
  // 报告
  const [report, setReport] = useState<string | null>(null);
  // Agent 通信
  const [agentMessages, setAgentMessages] = useState<A2AMessage[]>([]);
  // 加载状态
  const [loading, setLoading] = useState(false);
  // WebSocket
  const wsRef = useRef<WebSocket | null>(null);

  // 初始化：加载模板和拓扑
  useEffect(() => {
    fetchTemplates().then(setTemplates).catch(console.error);
    loadTopology();
    loadTelemetry();
    loadPolicies();

    // 连接 WebSocket
    const ws = createWebSocket();
    wsRef.current = ws;
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      handleWSMessage(msg);
    };
    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };

    // 定时轮询遥测
    const interval = setInterval(() => {
      loadTelemetry();
      loadPolicies();
    }, 2000);

    return () => {
      ws.close();
      clearInterval(interval);
    };
  }, []);

  const loadTopology = async () => {
    try {
      const data = await fetchTopology();
      setNodes(data.nodes);
      setLinks(data.links);
    } catch (e) {
      console.error('Failed to load topology:', e);
    }
  };

  const loadTelemetry = async () => {
    try {
      const data = await fetchTelemetry();
      setTelemetry(data);
    } catch (e) {
      // ignore
    }
  };

  const loadPolicies = async () => {
    try {
      const data = await fetchPolicies();
      setActivePolicies(data);
    } catch (e) {
      // ignore
    }
  };

  const handleWSMessage = useCallback((msg: any) => {
    if (msg.type === 'state_update') {
      const data = msg.data;
      if (data.phase) setPhase(data.phase);
      if (data.task_dag) {
        setTaskNodes(data.task_dag.nodes || []);
      }
      if (data.policy_diff) {
        setPolicyDiff(data.policy_diff);
      }
      if (data.device_actions) {
        setDeviceActions(data.device_actions);
      }
      if (data.verification) {
        setVerification(data.verification);
      }
      if (data.report) {
        setReport(data.report);
      }
      if (data.agent_messages) {
        setAgentMessages(data.agent_messages);
      }
      if (data.telemetry) {
        setTelemetry(data.telemetry);
      }
    }
  }, []);

  const handleSubmit = async (input: string) => {
    setLoading(true);
    setPhase('submitting');
    setTaskNodes([]);
    setPolicyDiff(null);
    setDeviceActions([]);
    setVerification(null);
    setReport(null);
    setAgentMessages([]);

    try {
      const res = await submitEmergency(input);
      // 从 API 响应中更新 UI 状态
      if (res.phase) setPhase(res.phase);
      if (res.task_dag?.nodes) {
        setTaskNodes(res.task_dag.nodes);
      }
      if (res.policy_diff) {
        setPolicyDiff(res.policy_diff);
      }
      if (res.device_actions) {
        setDeviceActions(res.device_actions);
      }
      if (res.verification) {
        setVerification(res.verification);
      }
      if (res.report) {
        setReport(res.report);
      }
      if (res.agent_messages) {
        setAgentMessages(res.agent_messages);
      }
    } catch (e) {
      console.error('Emergency submit failed:', e);
      setPhase('idle');
    } finally {
      setLoading(false);
      loadTopology();
      loadTelemetry();
      loadPolicies();
    }
  };

  const handleReset = async () => {
    await resetSystem();
    setPhase('idle');
    setTaskNodes([]);
    setPolicyDiff(null);
    setDeviceActions([]);
    setVerification(null);
    setReport(null);
    setAgentMessages([]);
    loadTopology();
    loadTelemetry();
    loadPolicies();
  };

  const overallHealth = telemetry?.overall_health || 'unknown';

  return (
    <div className="app">
      {/* 顶部标题栏 */}
      <header className="app-header">
        <div className="header-left">
          <h1>善治网</h1>
          <span className="subtitle">校园突发事件智能体互联网应急保障系统</span>
        </div>
        <div className="header-right">
          <div className={`health-indicator ${overallHealth}`}>
            网络状态: {overallHealth === 'normal' ? '正常' : overallHealth === 'warning' ? '警告' : '异常'}
          </div>
          <button className="reset-btn" onClick={handleReset}>
            重置系统
          </button>
        </div>
      </header>

      {/* 主内容区 — 一屏四区 + 底部 */}
      <div className="main-content">
        {/* 左侧：输入面板 */}
        <aside className="left-panel">
          <InputPanel
            templates={templates}
            onSubmit={handleSubmit}
            loading={loading}
          />
          <AgentLogPanel messages={agentMessages} />
        </aside>

        {/* 中部：拓扑图 */}
        <main className="center-panel">
          <TopologyPanel
            nodes={nodes}
            links={links}
            telemetry={telemetry}
          />
        </main>

        {/* 右侧：任务流 + 策略 */}
        <aside className="right-panel">
          <TaskFlowPanel nodes={taskNodes} phase={phase} />
          <PolicyPanel
            policyDiff={policyDiff}
            activePolicies={activePolicies}
          />
          <DeviceActionsPanel actions={deviceActions} />
        </aside>
      </div>

      {/* 底部：遥测验证 + 报告 */}
      <footer className="bottom-panel">
        <TelemetryPanel
          telemetry={telemetry}
          verification={verification}
        />
        {report && (
          <div className="report-panel">
            <h3>复盘报告</h3>
            <div className="report-content">
              <pre>{report}</pre>
            </div>
          </div>
        )}
      </footer>
    </div>
  );
}