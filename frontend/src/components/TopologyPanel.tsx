import { useEffect, useRef, useState } from 'react';
import { Graph } from '@antv/g6';
import type { TopologyNode, TopologyLink, TelemetrySnapshot } from '../types';

interface Props {
  nodes: TopologyNode[];
  links: TopologyLink[];
  telemetry: TelemetrySnapshot | null;
}

const NODE_TYPE_COLORS: Record<string, string> = {
  core_switch: '#e74c3c',
  building_switch: '#3498db',
  camera: '#2ecc71',
  ap: '#9b59b6',
  server: '#f39c12',
  broadcast: '#1abc9c',
  door_control: '#e67e22',
  drone: '#34495e',
};

export default function TopologyPanel({ nodes, links, telemetry }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const graphRef = useRef<Graph | null>(null);
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);

  const linkStatusMap = new Map<string, string>();
  if (telemetry) {
    telemetry.link_metrics.forEach((m) => linkStatusMap.set(m.link_id, m.status));
  }

  useEffect(() => {
    if (!containerRef.current || nodes.length === 0) return;

    if (graphRef.current) {
      graphRef.current.destroy();
    }

    const graph = new Graph({
      container: containerRef.current,
      width: containerRef.current.clientWidth,
      height: containerRef.current.clientHeight,
      autoFit: 'view',
      animation: true,
      node: {
        type: 'circle',
        style: (d: Record<string, unknown>) => {
          const type = (d.type as string) || 'unknown';
          return {
            fill: NODE_TYPE_COLORS[type] || '#95a5a6',
            size: type === 'core_switch' || type === 'building_switch' ? 40 : 28,
            stroke: '#fff',
            lineWidth: 2,
            labelText: (d.name as string) || (d.id as string),
            labelFontSize: 10,
            labelFill: '#333',
            labelOffsetY: 18,
          };
        },
        state: {
          hover: { lineWidth: 4, stroke: '#ff6b6b' },
        },
      },
      edge: {
        type: 'line',
        style: (d: Record<string, unknown>) => {
          const linkId = (d.id as string) || '';
          const status = linkStatusMap.get(linkId) || 'up';
          return {
            stroke: status === 'down' ? '#e74c3c' : status === 'congested' ? '#f39c12' : '#bdc3c7',
            lineWidth: status === 'congested' ? 3 : 1.5,
            lineDash: status === 'down' ? [8, 4] : undefined,
            endArrow: true,
          };
        },
      },
      layout: {
        type: 'force',
        preventOverlap: true,
        linkDistance: 120,
        nodeStrength: -200,
        animate: false,
      },
      behaviors: ['drag-canvas', 'zoom-canvas', 'drag-element'],
      data: { nodes: nodes as any[], edges: links as any[] },
    });

    graph.render();
    graphRef.current = graph;

    graph.on('node:pointerenter', (evt: any) => {
      setHoveredNode(evt.target?.id || null);
    });
    graph.on('node:pointerleave', () => {
      setHoveredNode(null);
    });

    return () => {
      graph.destroy();
      graphRef.current = null;
    };
  }, [nodes, links, telemetry]);

  return (
    <div className="topology-panel" style={{ position: 'relative' }}>
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
      {hoveredNode && (
        <div className="node-tooltip">
          {hoveredNode}
        </div>
      )}
      {/* Legend */}
      <div className="topology-legend">
        {Object.entries(NODE_TYPE_COLORS).map(([type, color]) => (
          <div key={type} className="legend-item">
            <span className="legend-dot" style={{ background: color }} />
            <span>{type.replace('_', ' ')}</span>
          </div>
        ))}
      </div>
    </div>
  );
}