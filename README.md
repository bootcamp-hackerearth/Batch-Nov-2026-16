# NCR and CAPA Management

Sprint 3 of MFG-CP-04 adds a browser interface and an item catalogue to the Flask and MySQL service. An inspector records a non-conformance report (NCR) against a catalogue item. The quality team then records containment, investigates the root cause and tracks corrective and preventive actions (CAPAs) through verification and closure.

## Run locally

Use Python 3.11 or later and MySQL 8. Run these commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For a new installation, create two empty databases with a MySQL account that can create tables, indexes, foreign keys and triggers.

```sql
CREATE DATABASE ncr_sprint3 CHARACTER SET utf8mb4;
CREATE DATABASE ncr_sprint3_test CHARACTER SET utf8mb4;
```

Create `ncr/.env` with your local connection settings. If you already have a working Sprint 3 installation, keep its existing settings. Sprint 2 has a separate migration history and should use separate databases.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=ncr_app
DB_PASSWORD=replace_with_your_local_password
DB_NAME=ncr_sprint3
TEST_DB_NAME=ncr_sprint3_test
```

Apply the migrations before seeding the demo users and items. The seed command inserts missing rows and can be run again.

```sh
python -m flask --app ncr.app db upgrade
python -m ncr.setup_db
python -m flask --app ncr.app run
```

Open [the dashboard](http://127.0.0.1:5000/static/index.html). Flask serves the pages and the API on the same port. To check the database connection, open [the item catalogue](http://127.0.0.1:5000/api/v1/items). A fresh installation returns 15 items.

## Walk through a sample report

1. Open [Create NCR](http://127.0.0.1:5000/static/create-ncr/index.html). Choose `ITM-1006` (drive shaft), incoming inspection, quantity `15`, major severity and inspector `INS001`. For the defect, enter “Shaft diameter measured 40.85 mm against a specification of 40.00 ± 0.10 mm.”
2. In [Containment](http://127.0.0.1:5000/static/containment/index.html), find the new NCR. Record that the lot was isolated, select the lot hold, assign `DO001` and record the action as `QE001`.
3. Open [Pending RCA](http://127.0.0.1:5000/static/rca/index.html?view=pending). For a 5 Whys analysis, enter at least three causes. For example, excess material remained after machining, the CNC offset was incorrect, and setup verification was missing. Choose the method category and submit as `QE001`.
4. Open [Pending Approval](http://127.0.0.1:5000/static/rca/index.html?view=approval) and approve as `QE002`. A quality engineer who reported the NCR cannot approve its analysis.
5. Add a corrective action to introduce independent offset verification. Assign `DO001` and choose a due date within 30 days of approval. When the action is complete, record implementation with a work order or inspection reference.

The demo uses user IDs supplied in requests. The API checks active accounts and roles. Selecting an ID does not authenticate a user.

## API reference

All paths are relative to `http://127.0.0.1:5000/api/v1`. Send JSON for POST requests. Replace `{ncr}` and `{capa}` with the corresponding UUIDs.

```sh
curl -i http://127.0.0.1:5000/api/v1/ncrs \
  -H 'Content-Type: application/json' \
  -d '{
    "source": "incoming",
    "item_id": "ITM-1006",
    "quantity": 15,
    "severity": "major",
    "description": "Shaft diameter exceeds the upper tolerance",
    "detected_by": "INS001"
  }'
```

A successful request returns HTTP 201 with an `ncr_id` and status `open`. Use a catalogue item and a quantity from `0.001` through `999999999.999` with at most three decimal places. Zero and negative quantities return HTTP 422.

```json
{"code": "INVALID_NCR", "error": "quantity must be greater than zero."}
```

### Workflow requests

| POST path | JSON fields | Success |
| --- | --- | --- |
| `/ncrs` | `source`, `item_id`, `quantity`, `severity`, `description`, `detected_by`, optional `lot_id` and `serial_no` | 201 · NCR ID and status |
| `/ncrs/{ncr}/containment` | `action`, `owner`, `lot_hold` (boolean), `actor_id` | 200 · contained |
| `/ncrs/{ncr}/rca` | `method`, `problem_statement`, `cause_chain` (array), `root_cause_category`, `actor_id` | 201 · investigating |
| `/ncrs/{ncr}/rca/approve` | `approver_id` | 200 · NCR status |
| `/ncrs/{ncr}/capas` | `type`, `action`, `owner`, `due_date` (YYYY-MM-DD), `actor_id` | 201 · CAPA ID |
| `/capas/{capa}/implement` | `implemented_at` (ISO timestamp), `evidence_ref`, `actor_id` | 200 · effectiveness check due date |
| `/capas/{capa}/effectiveness` | `result`, `evidence_ref`, `actor_id` | 200 · CAPA status |
| `/ncrs/{ncr}/close` | `closing_note`, `actor_id` | 200 · closed |

### Lists and reports

| GET path | Returns |
| --- | --- |
| `/items` | Item IDs, descriptions and families |
| `/ncrs` | NCRs, newest detection first |
| `/reports/ncr-count` | Total NCR count |
| `/reports/containment?view=pending` | Outstanding containment actions. Use `view=history` for completed actions. |
| `/reports/rca` | Reports, root cause analyses, users and eligible approvers |
| `/reports/repeats?days=180` | Repeated item and root cause combinations |
| `/reports/overdue` | Late containment and overdue CAPAs |
| `/notifications?actor_id=QM001` | In-app alerts for the selected user |

If your checkout includes the CAPA and effectiveness screens, both use `GET /reports/capa`. The optional audit screen uses `GET /reports/audit`, `GET /reports/audit/{ncr}` and `GET /reports/audit.csv`. Run `python -m flask --app ncr.app routes` to check which routes are available in your checkout.

## Validation and deadlines

- **Intake and containment.** Final inspection requires a lot UUID or serial number. Critical reports trigger a hold and a manager alert. Containment is due within 24 hours for critical reports and 72 hours for major or minor reports. Late containment is saved and returns HTTP 422 with `"late": true`. Avoid resubmitting it.
- **Actions.** The RCA approval date starts the 30-day corrective and 60-day preventive windows. Implementing the last outstanding action moves the NCR to `verifying`.
- **Effectiveness.** Only the assigned owner can record `effective` or `not_effective` with evidence, starting 90 days after implementation. Early checks return 409. A failed check returns the NCR to investigation and requires a revised RCA, approval and reimplementation.
- **Closure.** Only a quality manager such as `QM001` can close a verifying NCR. Each successful status change creates an audit entry.

| Closure request | HTTP response |
| --- | --- |
| Unknown NCR | 404 |
| Still open or already closed | 409 |
| After containment, caller lacks the quality manager role | 403 |
| Missing note, incomplete containment, missing RCA approval, no CAPAs or an unverified action | 422 |
| Verifying NCR with all prerequisites met | 200 |

## Tests and maintenance

The test database name must end in `_test` and differ from the application database. The acceptance suite writes test records and exercises the MySQL audit triggers.

```sh
python -m flask --app ncr.app:create_test_app db upgrade
python -m ncr.setup_db --test
python -m pytest -q ncr/tests
```

Run `python -m ncr.jobs` daily to refresh repeat flags, remind owners about due verification checks and escalate overdue actions. The Flask server does not schedule this command.

See [Database migrations](migrations/README.md) for revision checks and schema changes.
