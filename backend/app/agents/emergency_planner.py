"""应急规划智能体 — 将 Intent 拆解为任务 DAG"""
from __future__ import annotations
import uuid
from datetime import datetime

from ..models.schemas import Intent, TaskNode, TaskDAG, TaskStatus, EventType


# 预定义任务模板
TASK_TEMPLATES = {
    EventType.FIRE: [
        {"name": "锁定事件区域", "agent": "intent-parser",
         "desc": "确认事件类型、地点和风险等级"},
        {"name": "保障监控回传", "agent": "network-policy",
         "desc": "为涉事区域摄像头生成 QoS 优先级策略"},
        {"name": "启动应急广播", "agent": "device-coordinator",
         "desc": "触发涉事楼宇广播通知疏散"},
        {"name": "解锁疏散通道", "agent": "device-coordinator",
         "desc": "解锁涉事楼宇所有门禁"},
        {"name": "调度巡检无人机", "agent": "device-coordinator",
         "desc": "派遣无人机前往事发区域"},
        {"name": "限制非关键流量", "agent": "network-policy",
         "desc": "降低普通下载和娱乐流量优先级"},
        {"name": "验证策略效果", "agent": "telemetry-verifier",
         "desc": "检查延迟、丢包、视频流码率是否达标"},
        {"name": "生成处置报告", "agent": "report-agent",
         "desc": "汇总全流程日志和指标变化"},
    ],
    EventType.EXAM: [
        {"name": "确认考试时段", "agent": "intent-parser",
         "desc": "解析考试时间范围"},
        {"name": "保障考试系统带宽", "agent": "network-policy",
         "desc": "为考试服务器和教学楼 AP 生成带宽保障策略"},
        {"name": "限制 P2P 流量", "agent": "network-policy",
         "desc": "禁止宿舍区大流量 P2P 抢占出口带宽"},
        {"name": "验证策略效果", "agent": "telemetry-verifier",
         "desc": "检查考试系统网络延迟和稳定性"},
        {"name": "考试结束后回滚", "agent": "network-policy",
         "desc": "考试结束后自动清除临时策略"},
        {"name": "生成保障报告", "agent": "report-agent",
         "desc": "输出考试期间网络质量报告"},
    ],
    EventType.CONGESTION: [
        {"name": "识别拥塞链路", "agent": "telemetry-verifier",
         "desc": "定位高负载链路"},
        {"name": "生成路由策略", "agent": "network-policy",
         "desc": "生成备用路径绕行策略"},
        {"name": "调整 QoS 权重", "agent": "network-policy",
         "desc": "重新分配关键业务带宽优先级"},
        {"name": "验证自愈效果", "agent": "telemetry-verifier",
         "desc": "检查链路负载是否恢复正常"},
        {"name": "生成自愈报告", "agent": "report-agent",
         "desc": "输出自愈过程报告"},
    ],
    EventType.LINK_FAILURE: [
        {"name": "故障隔离", "agent": "network-policy",
         "desc": "标记故障链路，触发备用路径"},
        {"name": "重算路由", "agent": "network-policy",
         "desc": "计算受影响流量的备用路径"},
        {"name": "通知受影响区域", "agent": "device-coordinator",
         "desc": "向受影响区域发送服务降级通知"},
        {"name": "验证备用路径", "agent": "telemetry-verifier",
         "desc": "检查备用路径延迟和带宽"},
        {"name": "生成故障报告", "agent": "report-agent",
         "desc": "输出故障影响和恢复报告"},
    ],
}


async def plan_tasks(intent: Intent) -> TaskDAG:
    """根据 Intent 拆解应急任务 DAG"""
    scenario_id = str(uuid.uuid4())
    templates = TASK_TEMPLATES.get(intent.event_type, TASK_TEMPLATES[EventType.FIRE])

    nodes = []
    prev_id = None
    for i, tmpl in enumerate(templates):
        task_id = f"task-{i+1:02d}"
        deps = [prev_id] if prev_id else []
        node = TaskNode(
            task_id=task_id,
            name=tmpl["name"],
            description=tmpl["desc"],
            assigned_agent=tmpl["agent"],
            depends_on=deps,
            input_params={
                "event_type": intent.event_type,
                "location": intent.location.model_dump(),
                "risk_level": intent.risk_level,
                "affected_devices": intent.affected_devices,
            },
        )
        nodes.append(node)
        prev_id = task_id

    return TaskDAG(
        scenario_id=scenario_id,
        intent=intent,
        nodes=nodes,
    )