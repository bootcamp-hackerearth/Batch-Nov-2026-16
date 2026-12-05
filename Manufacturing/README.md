
# Manufacturing Quality Management System

**Pod:** 16  
**Name:** Aravind S

## 1. Project Overview

- **Domain:** Manufacturing
- **Sub-domain:** Quality Management
- **Process Area:** Quality Assurance & Control

## 2. Problem Statement

Non-conformances are logged in different places, and corrective actions are assigned by email with no tracking. The same defects recur because root causes are not analysed and verified.

Repeat defects erode customer confidence and can trigger audit findings or customer escalations.

## 3. Objectives

- Record every non-conformance in one register with a defined lifecycle.
- Close corrective actions only after verified effectiveness.
- Identify recurring defects.
- Maintain an audit trail of status transitions.

## 4. Project Scope

The project focuses on building a Non-conformance Report (NCR) and Corrective and Preventive Action (CAPA) management workflow.

The system supports:

- Non-conformance report creation.
- Containment and disposition.
- Root Cause Analysis (RCA).
- Corrective and Preventive Actions (CAPA).
- Effectiveness verification.
- NCR closure.
- Repeat non-conformance detection.
- Audit trail management.
- Critical NCR notifications and automatic lot hold.

## 5. Technology Stack

- Python
- Pytest
- python-dotenv

## 6. Project Structure

```text
manufacturing/
│
├── ncr/
│   ├── audit.py
│   ├── capa.py
│   ├── containment.py
│   ├── intake.py
│   ├── lifecycle.py
│   ├── models.py
│   ├── notifications.py
│   ├── rca.py
│   └── repeats.py
│
├── tests/
│   ├── test_audit.py
│   ├── test_capa.py
│   ├── test_containment.py
│   ├── test_intake.py
│   ├── test_lifecycle.py
│   ├── test_notifications.py
│   ├── test_rca.py
│   └── test_repeats.py
│
├── config.py
├── .env
├── .gitignore
├── README.md
└── test_capa_effectiveness.py
```

## 7. Installation

Install the required packages:

```bash
pip install pytest python-dotenv
```

## 8. Running Tests

Run all unit tests:

```bash
python -m pytest -v
```

## 9. Test Results

All 71 tests passed successfully during Sprint 1 verification.

## 10. Current Implementation Notes

- The current implementation uses in-memory objects.
- Database connection is configured but not integrated.
- Notifications and lot holds are currently maintained in memory.
