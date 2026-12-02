### F-01: Non-conformance report (NCR)
As a quality engineer, I want to raise a non-conformance report (NCR).
- An NCR has source (incoming, in_process, final, customer, audit), item_id, lot_id or serial_no, quantity, description, severity (minor, major, critical), detected_by and detected_at.
- Severity critical requires an immediate notification to the quality manager (R-01).
- AC-01: Given a critical non-conformance is raised, when saved, then the quality manager is notified immediately and the lot is held.

### F-02: Containment
As a department owner, I want to record a containment action for an NCR.
- Each NCR needs a containment action within 24 hours for critical and 72 hours for major or minor.
- The action has action text, owner, done_at, and whether the affected lot is placed on hold.
- Lot hold is applied automatically for critical NCRs.

### F-03: Root cause analysis
As a quality engineer, I want to approve the root cause analysis (RCA).
- The RCA uses a 5-why chain or fishbone categories.
- Required fields: problem_statement (what, where, when, how many), cause_chain (at least 3 levels for 5-why), root_cause_category (man, machine, material, method, measurement, environment) and approved_by.
- RCA approval by the quality engineer is required before any CAPA is approved.

### F-04: CAPA
As a department owner, I want to create corrective and preventive actions.
- A corrective action removes the root cause. A preventive action removes the risk at other places.
- Each CAPA has type, action text, owner, due_date, status, implemented_at and effectiveness_check_due.
- due_date is not more than 30 days after RCA approval for corrective, and 60 days for preventive.
- effectiveness_check_due is 90 days after implementation.

### F-05: Effectiveness verification
As a department owner, I want to record the result of the effectiveness check.
- After the effectiveness check date, the owner records the result: effective or not_effective.
- The result comes with evidence (data reference or record id).
- A not_effective result reopens the NCR for a new RCA.

### F-06: Closure
As a customer or auditor, I want an NCR to close only when the correction is proven effective.
- An NCR closes only when containment is complete, RCA is approved, all CAPAs are verified effective, and the closing note is entered by the quality manager.
- AC-02: Given a CAPA is proposed for closure, when no effectiveness check is recorded, then closure is blocked.

### F-07: Repeat detection
As a quality engineer, I want repeat NCRs to be detected.
- An NCR is a repeat if another NCR for the same item_id and root_cause_category was closed or open within the previous 180 days.
- Repeats are listed on the systemic review report.

### F-08: Audit trail
As an auditor, I want every status change recorded.
- Every status change is written to transition_log with from_status, to_status, actor and time.
- The log cannot be edited.