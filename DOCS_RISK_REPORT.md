# SovereignIdentity: Risk Assessment Report
**Target System Baseline**: 2026 Enterprise Identity Snapshot

This audit report highlights critical security gaps detected across our directories, identity providers, and cloud IAM infrastructures.

---

### Detected Threat Incident 1: Cross-Platform Offboarding Gap
- **Affected User**: Michael Martin (IT Infrastructure)
- **Assigned ID**: `EMP-1000`
- **Computed Risk Score**: `70/100` (High)
- **Threat Vector**: AD status is marked as `Disabled` (terminated), but active SSO sessions (`Active` in Okta) and active Cloud profiles (`Active` in AWS) remain unrevoked.
- **Actionable Playbook**: Revoke Okta SSO sessions and disable AWS IAM user keys for Michael Martin.

### Detected Threat Incident 2: Extreme Admin Privilege Sprawl
- **Affected User**: David Brown (Sales)
- **Assigned ID**: `EMP-1003`
- **Computed Risk Score**: `95/100` (High)
- **Threat Vector**:
  - **Fuzzy Mapping**: Normalized AD name `dbrown1003` matches AWS username `david.brown1003@aws`.
  - **Graph-Based Privilege Resolution**: The user belongs to the AD group `Engineering_Local`, which transitively inherits Domain Admin rights through nested group pathing (`Engineering_Local` -> `DevOps_Admin` -> `Domain Admins`).
  - **Excessive Rights**: The user also possesses `AdministratorAccess` in AWS despite being in a non-technical department (Sales).
- **Actionable Playbook**: Audit David Brown's privilege scope; strip excessive AWS roles and remove `dbrown1003` from parent group 'DevOps_Admin'.

### Detected Threat Incident 3: API Token Misuse & Rotation Gap
- **Affected User**: Elizabeth Thomas (Marketing)
- **Assigned ID**: `EMP-1007`
- **Computed Risk Score**: `40/100` (Medium)
- **Threat Vector**: Long-lived, unrotated API token (410 days old) was detected executing write commands on ReadOnly endpoints.
- **Actionable Playbook**: Revoke and rotate API Token ID `tok-1007` immediately.

### Detected Threat Incident 4: Checked Normal State (Approved Exception)
- **Affected User**: Joseph Williams (Cloud SecOps)
- **Assigned ID**: `EMP-1014`
- **Computed Risk Score**: `12/100` (Low / Safe)
- **Threat Vector**: The user possesses high administrative privileges, but has an active record in the compliance registry (`authorized_exception = True`).
- **Actionable Playbook**: Risk score reduced by baseline filtering. No operational action required.