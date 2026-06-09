import type { DeviceAction } from '../types';

interface Props {
  actions: DeviceAction[];
}

const ACTION_ICONS: Record<string, string> = {
  broadcast: '📢',
  camera_focus: '📷',
  door_unlock: '🔓',
  door_lock: '🔒',
  alarm: '🚨',
  sms: '📱',
  drone_dispatch: '🛸',
};

const ACTION_LABELS: Record<string, string> = {
  broadcast: '广播通知',
  camera_focus: '摄像头聚焦',
  door_unlock: '门禁解锁',
  door_lock: '门禁锁定',
  alarm: '告警',
  sms: '短信通知',
  drone_dispatch: '无人机调度',
};

export default function DeviceActionsPanel({ actions }: Props) {
  return (
    <div className="device-actions-panel">
      <h3>设备联动</h3>
      {actions.length === 0 ? (
        <div className="empty-state">暂无设备动作</div>
      ) : (
        <div className="action-list">
          {actions.map((action) => (
            <div key={action.action_id} className={`action-item ${action.status}`}>
              <span className="action-icon">{ACTION_ICONS[action.action_type] || '⚡'}</span>
              <div className="action-info">
                <div className="action-type">
                  {ACTION_LABELS[action.action_type] || action.action_type}
                </div>
                <div className="action-target">{action.target_device}</div>
                {action.params && (
                  <div className="action-params">
                    {JSON.stringify(action.params).substring(0, 80)}
                  </div>
                )}
              </div>
              <span className={`action-status ${action.status}`}>
                {action.status === 'completed' ? '✅' : '⏳'}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}