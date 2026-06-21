import os
from flask import Flask, render_template, redirect, request

# Import our production modules
from sovereign_identity.simulator import IdentitySimulator
from sovereign_identity.resolver import FuzzyResolver
from sovereign_identity.privilege_graph import PrivilegeCalculator
from sovereign_identity.risk_engine import RiskEngine

from sklearn.metrics import precision_score, recall_score, f1_score
import pandas as pd

app = Flask(__name__)

CUSTOM_INJECTIONS = []

def run_entire_engine():
    # 1. Run simulation
    sim = IdentitySimulator()
    df_identities, df_ad, df_okta, df_aws, df_tokens, df_events, group_edges, ground_truth_map = sim.generate_datasets(CUSTOM_INJECTIONS)
    
    # 2. Run Fuzzy Namespace Resolver
    resolved_df = FuzzyResolver.resolve(df_identities, df_ad, df_okta, df_aws)
    
    # 3. Privilege Graph 
    calc = PrivilegeCalculator(group_edges)
    
    # 4. Multi-Vector Risk Engine
    predictions_df = RiskEngine.run(resolved_df, calc, df_tokens, df_events)
    
    predictions_df["is_risky"] = predictions_df["person_id"].map(lambda x: ground_truth_map[x][0])
    predictions_df["anomaly_type"] = predictions_df["person_id"].map(lambda x: ground_truth_map[x][1])
    
    # Save target file for automatic grading routines
    eval_df = predictions_df[["person_id", "is_risky", "predicted_risky", "anomaly_type"]].copy()
    eval_df.to_csv("identity_risk_labels.csv", index=False)
    
    # Calculate performance metrics
    y_true = eval_df['is_risky'].astype(int)
    y_pred = eval_df['predicted_risky'].astype(int)
    
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred)
    
    orphaned = eval_df[eval_df['anomaly_type'] == 'ORPHANED_CROSS_PLATFORM']
    orphaned_det = orphaned_det = eval_df.loc[orphaned.index]['predicted_risky'].mean() if not orphaned.empty else 0
    
    summary_stats = {
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1": round(f1, 2),
        "orphaned_det": round(orphaned_det * 100, 2),
        "total_assessed": len(predictions_df),
        "total_risky": int(predictions_df["predicted_risky"].sum()),
        "offboarding_gaps": int(predictions_df[
            (predictions_df["anomaly_type"] == "ORPHANED_CROSS_PLATFORM") & 
            (predictions_df["predicted_risky"] == 1)
        ].shape[0])
    }
    
    return predictions_df.to_dict(orient="records"), summary_stats

@app.route("/")
def dashboard():
    records, stats = run_entire_engine()
    
    high_risks = [r for r in records if r["risk_score"] >= 60]
    med_risks = [r for r in records if 35 <= r["risk_score"] < 60]
    low_risks = [r for r in records if r["risk_score"] < 35]
    offboarding_gaps = [r for r in records if "Orphaned Account Session Active" in r["explainability"]]
    
    return render_template(
        "dashboard.html", 
        records=records, 
        stats=stats, 
        high_risks=high_risks, 
        med_risks=med_risks, 
        low_risks=low_risks,
        offboarding_gaps=offboarding_gaps
    )

@app.route("/inject", methods=["POST"])
def inject():
    first_name = request.form.get("first_name", "Test")
    last_name = request.form.get("last_name", "User")
    department = request.form.get("department", "Sales")
    ad_status = request.form.get("ad_status", "Active")
    okta_status = request.form.get("okta_status", "Active")
    ad_group = request.form.get("ad_group", "Domain Users")
    aws_role = request.form.get("aws_role", "ReadOnly")
    token_age = int(request.form.get("token_age", 45))
    token_unauth_write = True if request.form.get("token_unauth_write") == "Yes" else False
    
    next_id = 1000 + 500 + len(CUSTOM_INJECTIONS)
    email = f"{first_name.lower()}.{last_name.lower()}{next_id}@company.com"
    ad_username = f"{first_name[0].lower()}{last_name.lower()}{next_id}"
    aws_username = f"{first_name.lower()}.{last_name.lower()}{next_id}@aws"
    
    is_risky = 0
    anomaly_type = "NORMAL"
    
    if ad_status == "Disabled" and (okta_status == "Active"):
        is_risky = 1
        anomaly_type = "ORPHANED_CROSS_PLATFORM"
    elif ad_group in ["Domain Admins", "Engineering_Local"] and aws_role == "AdministratorAccess" and department not in ["IT Infrastructure", "Cloud SecOps"]:
        is_risky = 1
        anomaly_type = "OVER_PRIVILEGED"
    elif token_age > 365 and token_unauth_write:
        is_risky = 1
        anomaly_type = "TOKEN_ABUSE"
        
    CUSTOM_INJECTIONS.append({
        "person_id": f"EMP-{next_id}",
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "ad_username": ad_username,
        "aws_username": aws_username,
        "department": department,
        "ad_status": ad_status,
        "okta_status": okta_status,
        "aws_status": "Active" if okta_status == "Active" else "Disabled",
        "ad_group": ad_group,
        "aws_role": aws_role,
        "token_age": token_age,
        "token_has_unauth_write": token_unauth_write,
        "recent_role_changes": 4 if ad_group == "Engineering_Local" else 0,
        "concurrent_access": True if ad_group == "Engineering_Local" else False,
        "authorized_exception": False,
        "is_risky": is_risky,
        "anomaly_type": anomaly_type
    })
    
    return redirect("/")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)