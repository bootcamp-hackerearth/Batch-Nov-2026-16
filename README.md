# MFG-CP-04 | Non-conformance & CAPA Management

**Pod No:** 16<br>
**Pod Member:** Ashwin V Kumar

## Problem Statement

Non-conformances are logged in different places, and corrective actions are assigned by email with no tracking. The same defects keep coming back because root causes are not analysed or verified.

## NCR Lifecycle

1. **Open:** NCR is raised
2. **Contained:** immediate action is done, lot is on hold
3. **Investigating:** root cause analysis is done and approved
4. **CAPA open:** corrective and preventive actions are assigned
5. **Verifying:** actions are implemented, effectiveness is checked
6. **Closed:** all CAPAs are verified effective, closing note is entered

## Repository Structure

```
ncr/
  intake/        ncr.py
  containment/   containment.py, hold.py
  rca/           rca.py
  capa/          capa.py, effectiveness.py
  lifecycle/     transitions.py, closure.py
  repeats/       detect.py
  audit/         log.py
  api/
  tests/
  data/          synthetic_ncrs.csv
```

## Technology Stack

- **Language:** Python
- **Version Control:** Git & GitHub
- **Database:** PostgreSQL

The project is to design a Non-conformance & CAPA management system within Quality Management.

## Testing

This project uses pytest for unit testing and pytest-cov for code coverage.

```bash
python -m pytest ncr/tests/ -v
```

### Install dependencies

```bash
pip install -r requirements.txt
```