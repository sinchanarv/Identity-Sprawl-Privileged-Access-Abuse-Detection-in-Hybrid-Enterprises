import pandas as pd

class RiskEngine:
    @staticmethod
    def run(resolved_df, calc, df_tokens, df_events):
        enriched_records = []
        for _, row in resolved_df.iterrows():
            p_id = row["person_id"]
            token_row = df_tokens[df_tokens["owner_email"] == row["okta_username"]]
            event_row = df_events[df_events["person_id"] == p_id]
            
            token_age = token_row["age_days"].values[0] if not token_row.empty else 0
            unauth_write = token_row["unauthorized_write_detected"].values[0] if not token_row.empty else False
            
            role_changes = event_row["recent_role_changes"].values[0] if not event_row.empty else 0
            authorized_exception = event_row["authorized_exception"].values[0] if not event_row.empty else False
            
            eff_ad_priv = calc.get_effective_privilege(row["ad_group"])
            
            score = 0
            reasons = []
            remediation = []
            
            is_orphaned = row["ad_status"] == "Disabled" and (row["okta_status"] == "Active" or row["aws_status"] == "Active")
            if is_orphaned:
                score += 75
                reasons.append("Orphaned Account Session Active")
                remediation.append(f"Revoke all Okta and Cloud active sessions for {row['real_name']}.")
                
            is_overpriv = (eff_ad_priv == "High") and (row["aws_role"] == "AdministratorAccess")
            if is_overpriv:
                if not authorized_exception and row["department"] not in ["IT Infrastructure", "Cloud SecOps"]:
                    score += 55
                    reasons.append("Cross-Platform Extreme Admin Sprawl")
                    remediation.append(f"Strip nested AWS permission roles. Audit department access parameters.")
                    
            nested_esc = (row["ad_group"] == "Engineering_Local") and (eff_ad_priv == "High")
            if nested_esc and role_changes >= 3:
                if not authorized_exception:
                    score += 45
                    reasons.append("Sudden AD Group Privilege Nesting Escalation")
                    remediation.append(f"De-allocate user {row['ad_username']} from Engineering_Local group directory.")
                    
            is_token_abused = (token_age > 365) and unauth_write
            if is_token_abused:
                score += 40
                reasons.append("Stale Unrotated API Token performing writes")
                remediation.append(f"Revoke and rotate the compromised API token ID {token_row['token_id'].values[0]}.")
                
            if authorized_exception:
                score = min(score, 12)
                reasons = ["Authorized Operational Exception Active"]
                remediation = ["Access within baseline limits. Routine review."]
                
            predicted_risky = 1 if score >= 35 else 0
            
            enriched_records.append({
                "person_id": p_id,
                "real_name": row["real_name"],
                "department": row["department"],
                "ad_username": row["ad_username"],
                "okta_username": row["okta_username"],
                "aws_username": row["aws_username"],
                "risk_score": score,
                "predicted_risky": predicted_risky,
                "explainability": ", ".join(reasons) if reasons else "Access patterns nominal.",
                "remediation_plan": " | ".join(remediation) if remediation else "Maintain standard operational monitoring."
            })
            
        return pd.DataFrame(enriched_records)