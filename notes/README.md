POD NO: 16<br>
POD MEMBER: ASHWIN V KUMAR

# MFG-CP-04 | Non-conformance & CAPA management

The project is to design a Non-conformance & CAPA management system within Quality Management.

## Why this project
Non-conformances are logged in different places and corrective actions are assigned by email with no tracking. Root causes are not analysed or verified, so the same defects keep coming back. This system gives one register and one clear workflow.

## Key features
- Log non-conformance reports (NCR)
- Record containment actions
- Analyse root causes using a standard template
- Create, assign and track CAPA actions
- Verify the fix worked before closing
- Detect repeat defects
- Keep a full audit trail of who did what and when

## Lifecycle

1. **Open**: NCR is raised
2. **Contained**: immediate action is done, lot is on hold
3. **Investigating**: root cause analysis is done and approved
4. **CAPA open**: corrective and preventive actions are assigned
5. **Verifying**: actions are implemented, effectiveness is checked
6. **Closed**: all CAPAs verified effective, closing note entered

## Technology Stack

- **Language:** Python
- **Version Control:** Git & GitHub
- **Database:** SQLite (local storage)