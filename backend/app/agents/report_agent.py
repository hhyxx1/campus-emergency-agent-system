"""复盘报告智能体 — 生成应急处理全流程复盘报告"""
from __future__ import annotations
from datetime import datetime

from ..models.schemas import TaskDAG, VerificationResult, PolicyDiff, DeviceAction


async def generate_report(
    task_dag: TaskDAG,
    verification: VerificationResult,
    policy_diff: PolicyDiff,
    device_actions: list[DeviceAction],
    events: list[dict],
) -> str:
    """生成复盘报告"""
    intent = task_dag.intent

    # 计算统计
    completed_tasks = sum(1 for n in task_dag.nodes if n.status == "completed")
    total_tasks = len(task_dag.nodes)
    sla_metrics = verification.sla_metrics
    passed_count = sum(1 for v in sla_metrics.values() if v.get("passed", False))
    total_checks = len(sla_metrics)

    report = f"""# 应急处理复盘报告

## 基本信息
- **场景编号**: {task_dag.scenario_id}
- **事件类型**: {intent.event_type}
- **风险等级**: {intent.risk_level}
- **事发地点**: {intent.location.building}
- **触发时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **原始指令**: {intent.raw_input}

## 任务执行概况
- 总任务数: {total_tasks}
- 已完成: {completed_tasks}
- 完成率: {completed_tasks / total_tasks * 100:.1f}%

| 任务 | 执行 Agent | 状态 |
|------|-----------|------|
"""
    for node in task_dag.nodes:
        status_icon = "✅" if node.status == "completed" else "⏳" if node.status == "in_progress" else "❌"
        report += f"| {node.name} | {node.assigned_agent} | {status_icon} {node.status} |\n"

    report += f"""
## 策略变更
- 新增 QoS 策略: {len(policy_diff.added_qos)} 条
- 新增 ACL 策略: {len(policy_diff.added_acl)} 条
- 新增路由策略: {len(policy_diff.added_routes)} 条

## 设备联动
"""
    for action in device_actions:
        report += f"- {action.action_type}: {action.target_device} → {action.status}\n"

    report += f"""
## SLA 验证结果
- 意图达成: {'✅ 是' if verification.intent_achieved else '❌ 否'}
- 检查项通过率: {passed_count}/{total_checks}

| 指标 | 实际值 | 阈值 | 通过 |
|------|--------|------|------|
"""
    for key, metric in sla_metrics.items():
        passed = "✅" if metric.get("passed") else "❌"
        report += f"| {key} | {metric.get('actual', 'N/A')} | {metric.get('threshold', 'N/A')} | {passed} |\n"

    if verification.anomalies:
        report += "\n## 异常项\n"
        for anomaly in verification.anomalies:
            report += f"- ❌ {anomaly}\n"

    if verification.recommendations:
        report += "\n## 改进建议\n"
        for rec in verification.recommendations:
            report += f"- 💡 {rec}\n"

    report += f"""
## 事件时间线
| 时间 | 事件类型 | 详情 |
|------|----------|------|
"""
    for event in events[-20:]:  # 最近 20 条
        report += f"| {event['timestamp']} | {event['type']} | {str(event['data'])[:80]} |\n"

    report += f"""
---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*生成 Agent: 复盘报告智能体*
"""

    return report