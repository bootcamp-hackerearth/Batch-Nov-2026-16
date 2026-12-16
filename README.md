# NCR and CAPA API

Flask and MySQL service for recording non-conformances, containing defects, investigating causes and verifying corrective or preventive actions. The normal NCR lifecycle is `open → contained → investigating → capa_open → verifying → closed`.

## Local setup

Use Python 3.11+ and a fresh MySQL 8.0.29+ database. Run commands from the repository root with your virtual environment active.

```sh
python -m pip install -r requirements.txt
```

Create `ncr/.env` with your MySQL credentials and database names. Git ignores this file. Use your actual password without URL encoding.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER='your_mysql_user'
DB_PASSWORD='your_mysql_password'
DB_NAME=ncr_db
TEST_DB_NAME=ncr_db_test
```

Create the database in MySQL if needed. The setup account needs permission to create tables, indexes and triggers and to read and write data.

```sql
CREATE DATABASE IF NOT EXISTS ncr_db CHARACTER SET utf8mb4;
CREATE DATABASE IF NOT EXISTS ncr_db_test CHARACTER SET utf8mb4;
```

```sh
python -m ncr.setup_db
python -m ncr.jobs
python -m flask --app ncr.app run
```

- Setup creates missing tables from the SQLAlchemy models, protects the audit log and inserts missing demo users. Application queries use parameterized MySQL cursors. **Setup does not upgrade old tables.** Use a separate empty database if you have an earlier schema. Flask-Migrate is outside this sprint change.
- The job command runs once. Schedule it daily as described below. Critical alerts are delivered directly during intake.

## Try the workflow

Import [the Postman collection](NCR-CAPA.postman_collection.json). Its `base_url` defaults to `http://127.0.0.1:5000/api/v1`. Run the first folder in order. It captures generated IDs, supplies dates and checks expected success and rejection responses. A new CAPA cannot be verified immediately.

For the second folder, set `ready_ncr` and `ready_capa` to an NCR in verification and its last unverified CAPA. The CAPA must belong to `DO001` and have reached its check date. This folder verifies the action and closes the NCR. The third folder reads reports and the owner inbox.

### Actor IDs

| ID | Role | Example use |
| --- | --- | --- |
| `INS001` | Inspector | Raise an NCR |
| `QE001`, `QE002` | Quality engineers | Record findings and approve the RCA |
| `DO001`, `DO002` | Department owners | Implement actions and verify their own assignments |
| `QM001` | Quality manager | Receive critical and overdue alerts, close an NCR |
| `AUD001` | Auditor | Demo audit user |

The API checks active users in `users`. For POST requests, include the actor in the JSON body using the field listed below. To read the owner’s inbox, use `GET /api/v1/notifications?actor_id=DO001`. Actor IDs simulate login for the demo. Anyone with an ID can supply it, so use a trusted authenticated identity before deploying outside a demo. An owner is the person assigned the work and can differ from the person entering it.

## API reference

Paths are relative to `/api/v1`. POST requests use JSON. IDs in paths are UUIDs. Send dates as `YYYY-MM-DD` and timestamps as ISO 8601. Times without offsets are interpreted as UTC.

| Method and path | JSON fields | Actor source | Success |
| --- | --- | --- | --- |
| POST `/ncrs` | `source`, `item_id`, `quantity`, `severity`, `description`, `detected_by`, optional `lot_id` and `serial_no` | `detected_by` | 201 with `ncr_id` and `status=open` |
| POST `/ncrs/{id}/containment` | `action`, `owner`, `lot_hold` (boolean), `actor_id` | `actor_id` | 200 with `status=contained` |
| POST `/ncrs/{id}/rca` | `method`, `problem_statement`, `cause_chain` (list of strings), `root_cause_category`, `actor_id` | `actor_id` | 201 with `status=investigating` |
| POST `/ncrs/{id}/rca/approve` | `approver_id` | `approver_id` | 200 with current NCR status |
| POST `/ncrs/{id}/capas` | `type`, `action`, `owner`, `due_date`, `actor_id` | `actor_id` | 201 with `capa_id` |
| POST `/capas/{id}/implement` | `implemented_at`, `evidence_ref`, `actor_id` | `actor_id` | 200 with `effectiveness_check_due` |
| POST `/capas/{id}/effectiveness` | `result`, `evidence_ref`, `actor_id` | Assigned owner's `actor_id` | 200 with CAPA status |
| POST `/ncrs/{id}/close` | `closing_note`, `actor_id` | `actor_id` | 200 with `status=closed` |
| GET `/reports/repeats?days=180` | Optional positive integer window | — | 200 with groups of `item_id`, `category`, `ncr_ids` |
| GET `/reports/overdue` | — | — | 200 with `late_containment` and `overdue_capas` |
| GET `/notifications?actor_id=DO001` | — | `actor_id` query parameter | 200 with the user's delivered alerts and reminder tasks |

### Rules and errors

Validation and workflow errors include a message and stable code, for example `{"error":"An approved RCA is required before adding a CAPA.","code":"RCA_NOT_APPROVED"}`. Unknown records return 404. Missing, inactive or unauthorized actors return 403. State conflicts return 409 and invalid business inputs return 422.

- **Intake and containment.** Sources are `incoming`, `in_process`, `final`, `customer` and `audit`. Final inspection requires a lot UUID or serial number. Critical intake records a hold and delivers an in-app alert to active quality managers in the same transaction. When the lot is unknown, the alert requests identification. A hold records the decision in this service. It has no external ERP integration. Without an active manager, critical intake returns 503 and rolls back. Critical containment is due in 24 hours, major and minor in 72 hours. Late containment is saved and returns HTTP 422 with `{"status":"contained","late":true}`. Do not resubmit it.
- **Analysis.** Use `5why` with at least three reasons or `fishbone` with at least one entry. Categories are `man`, `machine`, `material`, `method`, `measurement` and `environment`. Only a quality engineer other than the NCR reporter can approve. Missing RCA on approval returns 409. Adding a CAPA without approval returns 422.
- **Actions.** Corrective and preventive due dates must fall between approval and 30 or 60 days after approval respectively. Only open or in-progress actions can be implemented. Implementation must fall between approval and the current time. Once all actions are implemented, the NCR enters verification.
- **Verification.** The owner supplies evidence on or after the 90-day check date. Early checks return 409. An `effective` result verifies the CAPA. A `not_effective` result returns it to `in_progress`, reopens the NCR and invalidates RCA approval. Save a replacement RCA, approve it and reimplement the action. The single RCA and evidence fields retain only the current analysis and latest evidence reference.
- **Closure.** Invalid transitions return 409 before closure checks. A quality manager must supply a note. Incomplete containment, missing approval or any CAPA without effective verification blocks closure with 422. Each successful status change writes one audit entry in the same transaction. MySQL triggers reject updates and deletes of audit entries.
- **Repeat detection.** Match the item and current root cause category when an RCA is saved. Include open and closed reports detected in the window. Flag both reports and exclude analyses awaiting revision. A custom report window leaves the standard 180-day flags unchanged.

## Operations

Use a daily scheduler to run `python -m ncr.jobs` after midnight UTC. For example, replace both paths in this cron entry and use a scheduler configured for UTC.

```text
5 0 * * * cd "/absolute/path/to/Batch-Nov-2026-16" && "/absolute/path/to/.venv/bin/python" -m ncr.jobs
```

The job sends a reminder when the check is due and has no result, escalates open or in-progress CAPAs after their due date and refreshes repeat flags. Delivery means the message is available in the recipient's API inbox. No email service is required. A unique key prevents duplicate alerts on reruns. If a job fails, check the database connection and active manager, fix the issue and rerun it. Verify delivery through the inbox and compare with the overdue report.

## Tests and traceability

The acceptance suite runs against MySQL, including the generated 90-day check date and both audit triggers. The tests use the same MySQL server and credentials as the application. Set `TEST_DB_NAME` to a separate database ending in `_test`. Setup creates missing tables, triggers and demo users there. Test records stay in that database, and each run uses new IDs.

```sh
python -m pytest -q
python -m pytest ncr/tests/test_acceptance.py -q
```

| BRD requirement | Coverage |
| --- | --- |
| BR-01 · Register and contain non-conformances | T-01 invalid transition, T-04 critical notification and hold, late containment test |
| BR-02 · Approve the root cause before CAPA | T-02 CAPA before RCA, approval and failed-verification rework tests |
| BR-03 · Verify effectiveness before closure | T-03 blocked close, T-06 reminder, T-07 overdue escalation, T-08 complete lifecycle and audit |
| F-07 · Systemic review | T-05 repeat detection and report window checks |
