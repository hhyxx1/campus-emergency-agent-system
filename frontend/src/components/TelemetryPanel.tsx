import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import type { TelemetrySnapshot } from '../types';

interface Props {
  telemetry: TelemetrySnapshot | null;
  verification: {
    intent_achieved: boolean;
    sla_metrics: Record<string, { actual: number; threshold: number; passed: boolean }>;
    anomalies: string[];
    recommendations: string[];
  } | null;
}

export default function TelemetryPanel({ telemetry, verification }: Props) {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!chartRef.current || !telemetry) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const links = telemetry.link_metrics.slice(0, 10); // Top 10
    const option: echarts.EChartsOption = {
      title: { text: '链路性能指标', left: 'center', textStyle: { fontSize: 13 } },
      tooltip: { trigger: 'axis' },
      legend: { data: ['延迟(ms)', '丢包(%)', '利用率(%)'], bottom: 0, textStyle: { fontSize: 10 } },
      grid: { top: 40, bottom: 40, left: 50, right: 20 },
      xAxis: {
        type: 'category',
        data: links.map((l) => l.link_id.replace('link-', '')),
        axisLabel: { fontSize: 9, rotate: 30 },
      },
      yAxis: [
        { type: 'value', name: '延迟/丢包', axisLabel: { fontSize: 10 } },
        { type: 'value', name: '利用率%', axisLabel: { fontSize: 10 } },
      ],
      series: [
        {
          name: '延迟(ms)',
          type: 'bar',
          data: links.map((l) => (l.latency_ms >= 0 ? l.latency_ms : 0)),
          itemStyle: {
            color: (params: any) => {
              const val = params.value as number;
              return val > 10 ? '#e74c3c' : val > 3 ? '#f39c12' : '#2ecc71';
            },
          },
        },
        {
          name: '丢包(%)',
          type: 'bar',
          data: links.map((l) => l.packet_loss_pct),
          itemStyle: { color: '#e67e22' },
        },
        {
          name: '利用率(%)',
          type: 'line',
          yAxisIndex: 1,
          data: links.map((l) => l.utilization_pct),
          itemStyle: { color: '#3498db' },
        },
      ],
    };

    chartInstance.current.setOption(option);

    return () => {
      // Don't destroy on every update, just on unmount
    };
  }, [telemetry]);

  useEffect(() => {
    return () => {
      chartInstance.current?.dispose();
    };
  }, []);

  return (
    <div className="telemetry-panel">
      <h3>遥测验证</h3>
      <div ref={chartRef} style={{ width: '100%', height: '220px' }} />

      {verification && (
        <div className={`verification-result ${verification.intent_achieved ? 'achieved' : 'failed'}`}>
          <div className="verification-status">
            {verification.intent_achieved ? '✅ 意图达成' : '❌ 意图未达成'}
          </div>

          {Object.keys(verification.sla_metrics).length > 0 && (
            <div className="sla-table">
              <table>
                <thead>
                  <tr><th>指标</th><th>实际</th><th>阈值</th><th>状态</th></tr>
                </thead>
                <tbody>
                  {Object.entries(verification.sla_metrics).map(([key, val]) => (
                    <tr key={key} className={val.passed ? 'passed' : 'failed'}>
                      <td>{key}</td>
                      <td>{val.actual}</td>
                      <td>{val.threshold}</td>
                      <td>{val.passed ? '✅' : '❌'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {verification.anomalies.length > 0 && (
            <div className="anomalies">
              <strong>异常:</strong>
              {verification.anomalies.map((a, i) => (
                <div key={i} className="anomaly-item">⚠ {a}</div>
              ))}
            </div>
          )}

          {verification.recommendations.length > 0 && (
            <div className="recommendations">
              <strong>建议:</strong>
              {verification.recommendations.map((r, i) => (
                <div key={i} className="rec-item">💡 {r}</div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}