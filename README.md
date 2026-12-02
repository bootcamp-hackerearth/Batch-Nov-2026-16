# Batch-Nov-2026-16
# MFG-CP-04
# Problem Statement  ·  Non-conformance & CAPA management
- Non-conformances are logged in different places, and corrective actions are assigned by email   with no tracking. The same defects recur because root causes are not analysed and verified.

## Objectives
•	Record every non-conformance in one register with a defined lifecycle
•	Close corrective actions only after verified effectiveness

## Scope 
•	Non-conformance recording, containment and disposition
•	Root cause analysis and CAPA workflow with effectiveness checks

## Features
- F-01 NCR
- F-02 Containment
- F-03 RCA
- F-04 CAPA
- F-05 Effectiveness
- F-06 Closure  
- F-07 Repeat Detection
- F-08 Audit Trail

## Business Rules
•	Critical non-conformances escalate immediately to the quality manager
•	Repeat non-conformances within a defined period trigger a systemic review


## Project Structure
``` text
mfg-cp-04/
│
├── README.md
├── requirements.txt
├── .gitignore
|
├── ncr/
|   │
│   ├── intake/
│   │   └── ncr.py
│   │
│   ├── containment/
│   │   ├── containment.py
│   │   └── hold.py
│   │
│   ├── rca/
│   │   └── rca.py
│   │
│   ├── capa/
│   │   ├── capa.py
│   │   └── effectiveness.py
│   │
│   ├── lifecycle/
│   │   ├── transitions.py
│   │   └── closure.py
│   │
│   ├── repeats/
│   │   └── detect.py
│   │
│   └── audit/
    │     └── log.py
    │
    ├── api/
    │    └── cli.py
    │
    ├── tests/
    │
    └── data/
         └── synthetic_ncrs.csv
```

# Technology Stack
- Programming Language: Python
- Data Storage: CSV/JSON (if this is what we implement)
- Testing: pytest