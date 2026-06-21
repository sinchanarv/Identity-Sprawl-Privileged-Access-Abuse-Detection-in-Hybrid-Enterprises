import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score
from app import run_entire_engine

print("[+] Triggering dynamic SovereignIdentity analysis to generate 'identity_risk_labels.csv'...")
run_entire_engine()

# Read output evaluation file
labels = pd.read_csv('identity_risk_labels.csv')
y_true = labels['is_risky'].astype(int)
y_pred = labels['predicted_risky'].astype(int)

print("\n" + "="*50)
print("              EVALUATION VERIFICATION METRICS")
print("="*50)
print(f"Precision: {precision_score(y_true, y_pred):.2%}")
print(f"Recall:    {recall_score(y_true, y_pred):.2%}")
print(f"F1 Score:  {f1_score(y_true, y_pred):.2f}")

# Cross-platform detection: did you catch orphaned accounts?
orphaned = labels[labels['anomaly_type'] == 'ORPHANED_CROSS_PLATFORM']
orph_det = labels.loc[orphaned.index]['predicted_risky'].mean() if not orphaned.empty else 0
print(f"Orphaned account detection: {orph_det:.2%}")
print("="*50)