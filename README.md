# SovereignIdentity: Cross-Platform Risk Governance & Effective Privilege Engine

SovereignIdentity is a modular identity sprawl detection system designed to consolidate, resolve, and analyze security risks across Active Directory, Okta, and AWS IAM.

## Technical Frameworks & Compliance Alignment

- **NIST SP 800-53**: Aligned with **AC-2** (Account Lifecycle Management) and **AC-6** (Least Privilege enforcement through transitive graph analysis).
- **GDPR Article 32**: Continuously monitors and identifies un-revoked credentials and abandoned privileges.
- **MITRE ATT&CK**: Targets detection of **T1078** (Valid Accounts / Orphaned sessions), **T1098** (Account Manipulation / Nested escalation), and **T1550** (Use Alternate Authentication Material / API Token abuse).

---

## Repository Architecture

```text
sovereign-identity/
├── sovereign_identity/      # Core analytical algorithms package
│   ├── simulator.py         # Relational database logs generator with noise
│   ├── resolver.py          # Fuzzy matching multi-platform namespace mapper
│   ├── privilege_graph.py   # NetworkX directed graph for nested groups traversal
│   └── risk_engine.py       # Multi-vector heuristic security scoring logic
├── templates/
│   └── dashboard.html       # Isolated HTML/Bootstrap 5 frontend Dashboard
├── tests/
│   └── test_governance.py   # Unit testing suite for Privilege Graphs & Resolver
├── app.py                   # Flask server entry point (MVC pattern)
├── requirements.txt         # Package dependencies
└── run_evaluator.py         # Verification script to calculate model metrics
Setup and Installation
1. Prerequisite Environments
This platform requires Python 3.10+.
2. Dependency Resolution
Configure your local environment and resolve dependency layers:
code
Bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/sovereign-identity.git
cd sovereign-identity

# Configure virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Resolve dependencies
pip install -r requirements.txt
Execution Guide
1. Run Automated Unit Tests
Verify logic stability and resolver mappings:
code
Bash
python -m unittest tests/test_governance.py
2. Verify Evaluation Metrics (CLI)
Run the verification evaluator script:
code
Bash
python run_evaluator.py
3. Spin Up Dashboard Interface
To view and interact with the Live Threat Simulator, run the web application:
code
Bash
python app.py
Open your browser and navigate to http://127.0.0.1:5000.