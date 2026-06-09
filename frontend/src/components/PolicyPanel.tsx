import type { PolicyDiff, QoSPolicy, ACLPolicy, RoutePolicy } from '../types';

interface Props {
  policyDiff: PolicyDiff | null;
  activePolicies: { qos: QoSPolicy[]; acl: ACLPolicy[]; routes: RoutePolicy[] } | null;
}

export default function PolicyPanel({ policyDiff, activePolicies }: Props) {
  const qosList = activePolicies?.qos || [];
  const aclList = activePolicies?.acl || [];
  const routeList = activePolicies?.routes || [];

  const hasPolicies = qosList.length > 0 || aclList.length > 0 || routeList.length > 0;

  return (
    <div className="policy-panel">
      <h3>网络策略</h3>
      {!hasPolicies ? (
        <div className="empty-state">暂无生效策略</div>
      ) : (
        <div className="policy-sections">
          {qosList.length > 0 && (
            <div className="policy-section">
              <h4>QoS 策略 ({qosList.length})</h4>
              {qosList.map((p) => (
                <div key={p.policy_id} className="policy-item">
                  <div className="policy-header">
                    <span className="policy-priority">P{p.priority}</span>
                    <span className="policy-device">{p.target_device}</span>
                  </div>
                  <div className="policy-desc">{p.description}</div>
                  {p.guaranteed_bandwidth_mbps && (
                    <div className="policy-bw">保障带宽: {p.guaranteed_bandwidth_mbps} Mbps</div>
                  )}
                </div>
              ))}
            </div>
          )}

          {aclList.length > 0 && (
            <div className="policy-section">
              <h4>ACL 策略 ({aclList.length})</h4>
              {aclList.map((p) => (
                <div key={p.policy_id} className="policy-item">
                  <div className="policy-header">
                    <span className={`acl-action ${p.action}`}>{p.action.toUpperCase()}</span>
                    <span className="policy-device">{p.target_device}</span>
                  </div>
                  <div className="policy-desc">{p.description}</div>
                </div>
              ))}
            </div>
          )}

          {routeList.length > 0 && (
            <div className="policy-section">
              <h4>路由策略 ({routeList.length})</h4>
              {routeList.map((p) => (
                <div key={p.policy_id} className="policy-item">
                  <div className="policy-header">
                    <span className="route-path">{p.primary_path.join(' → ')}</span>
                  </div>
                  <div className="policy-desc">{p.description}</div>
                  {p.backup_path && (
                    <div className="policy-backup">备用: {p.backup_path.join(' → ')}</div>
                  )}
                </div>
              ))}
            </div>
          )}

          {policyDiff && (
            <div className="policy-diff-summary">
              <div className="diff-added">
                +{policyDiff.added_qos?.length || 0} QoS,
                +{policyDiff.added_acl?.length || 0} ACL,
                +{policyDiff.added_routes?.length || 0} 路由
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}