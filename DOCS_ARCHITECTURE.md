# SovereignIdentity: Detection Engine Architecture

## 1. Why We Avoided Unsupervised Machine Learning (e.g., Isolation Forests)
During the design phase, we evaluated using unsupervised anomaly detection models (such as Isolation Forests or local outlier factors) to identify privilege abuse. We chose **not** to rely on them because:
- **Low Governance Readability**: Unsupervised ML models act as black boxes. They output an anomaly score but cannot provide a deterministic, audit-traceable reason for the flag.
- **High Noise on Normal Operations**: In corporate financial networks, legitimate system activities (such as disaster recovery runs) can look highly anomalous, leading to alert fatigue.

## 2. Our Hybrid Approach: Transitive DAGs + Deterministic Risk Scoring
SovereignIdentity combines **Deterministic Graph Pathfinding** with **Multi-Vector Threat Scoring**:
1. **Transitive Privilege Resolution**: Using `NetworkX`, we construct a directed graph representing nested group allocations. The engine programmatically runs pathfinding algorithms (`nx.has_path`) to check if standard users transitively inherit administrative permissions.
2. **Multi-Vector Risk Correlation**: The engine joins tables on the fly and scores risks based on established attack paths (e.g., uncoordinated offboarding or API token compromises).
3. **Traceability**: Decisions are entirely transparent; every alert outputs a clear, rule-based explanation and a platform-specific remediation playbook.