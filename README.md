# NCR and CAPA API

Sprint 2 of MFG-CP-04 tracks a non-conformance report (NCR) from detection to closure. One NCR can have several corrective and preventive actions (CAPAs). Each action has its own owner, implementation date and effectiveness check.

The service uses Flask and MySQL. The API runs at `http://127.0.0.1:5000/api/v1` by default.

## Run locally

Use Python 3.11 or later and a running MySQL 8.0.29+ server. Run the shell commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp ncr/.env.example ncr/.env
python -c "import secrets; print(secrets.token_hex(32))"
```

Paste the generated value into `SECRET_KEY` in `ncr/.env`. Set `DB_HOST`, `DB_PORT`, `DB_USER` and `DB_PASSWORD` for your MySQL account. Keep this file local. The application builds its SQLAlchemy URL from these settings.

Create two empty databases in MySQL. The names below match [the example configuration](ncr/.env.example).

```sql
CREATE DATABASE ncr_sprint2 CHARACTER SET utf8mb4;
CREATE DATABASE ncr_sprint2_test CHARACTER SET utf8mb4;
```

The configured account needs read and write access to both databases and permission to create tables, indexes, foreign keys and triggers. Keep `TEST_DB_NAME` separate from `DB_NAME`. It must end in `_test`.

```sh
python -m ncr.setup_db
python -m flask --app ncr.app db current
python -m flask --app ncr.app run
```

Setup applies the checked-in migrations and inserts missing demo users. Running it again preserves existing records. The initial revision is `61b7ef2da430`. It creates seven application tables and two triggers that reject changes to existing audit entries.

### Existing databases

The initial migration expects an empty schema. For an older installation created by `create_all()`, use a fresh Sprint 2 database for the demo. To keep an existing database, back it up and compare its tables, indexes and triggers with the [initial migration](migrations/versions/61b7ef2da430_initial_sprint2_schema.py). Only if they already match, run `python -m flask --app ncr.app db stamp 61b7ef2da430` once before setup. Stamping records a revision without changing the schema. Sprint 3 has a separate migration history.

For subsequent schema changes, review the generated revision before applying it. Include any trigger changes explicitly.

```sh
python -m flask --app ncr.app db migrate -m "Describe the schema change"
python -m flask --app ncr.app:create_test_app db upgrade
python -m flask --app ncr.app db upgrade
```

## Create a report

```sh
curl -i http://127.0.0.1:5000/api/v1/ncrs \
  -H 'Content-Type: application/json' \
  -d '{
    "source": "final",
    "item_id": "FC-120",
    "serial_no": "FC-120-017",
    "quantity": 1,
    "severity": "major",
    "description": "Crack at the mounting flange",
    "detected_by": "INS001"
  }'
```

A successful request returns HTTP 201. Use the returned `ncr_id` in subsequent requests.

```json
{"ncr_id": "c599034c-e822-4724-aea1-bc08e9bfa45e", "status": "open"}
```

Quantities range from `0.001` to `999999999.999` with at most three decimal places. Zero and negative quantities return HTTP 422.

```json
{"code": "INVALID_NCR", "error": "quantity must be greater than zero."}
```

## API reference

All paths below are relative to `/api/v1`. Send JSON for POST requests. Replace `{ncr}` and `{capa}` with the corresponding UUIDs. Dates use `YYYY-MM-DD`. Include a UTC offset or `Z` with implementation timestamps.

| Method and path | Request fields | Success |
| --- | --- | --- |
| POST `/ncrs` | `source`, `item_id`, `quantity`, `severity`, `description`, `detected_by`, optional `lot_id` and `serial_no` | 201 · NCR ID and status |
| POST `/ncrs/{ncr}/containment` | `action`, `owner`, `lot_hold` (boolean), `actor_id` | 200 · contained |
| POST `/ncrs/{ncr}/rca` | `method`, `problem_statement`, `cause_chain` (array), `root_cause_category`, `actor_id` | 201 · investigating |
| POST `/ncrs/{ncr}/rca/approve` | `approver_id` | 200 · NCR status |
| POST `/ncrs/{ncr}/capas` | `type`, `action`, `owner`, `due_date`, `actor_id` | 201 · CAPA ID |
| POST `/capas/{capa}/implement` | `implemented_at`, `evidence_ref`, `actor_id` | 200 · effectiveness check due date |
| POST `/capas/{capa}/effectiveness` | `result`, `evidence_ref`, `actor_id` | 200 · verified or in progress |
| POST `/ncrs/{ncr}/close` | `closing_note`, `actor_id` | 200 · closed |
| GET `/reports/repeats?days=180` | Optional positive day count | 200 · NCRs grouped by item and root cause category |
| GET `/reports/overdue` | None | 200 · late containment and overdue actions |
| GET `/notifications?actor_id=QM001` | Active user ID | 200 · alerts for that user |

### Workflow rules

1. **Intake.** Sources are `incoming`, `in_process`, `final`, `customer` and `audit`. Final inspection requires a lot UUID or a serial number. A critical report places the lot on hold and alerts the quality manager.
2. **Containment.** Critical reports allow 24 hours. Major and minor reports allow 72 hours. A late submission returns 422 with `{"status":"contained","late":true}`. The action is saved, so avoid submitting it twice.
3. **Root cause analysis.** Use `5why` with at least three causes or `fishbone` with at least one. Categories are `man`, `machine`, `material`, `method`, `measurement` and `environment`. Approval requires a quality engineer other than the NCR reporter.
4. **Actions.** Corrective actions are due within 30 days of RCA approval and preventive actions within 60 days. The last implementation moves the NCR to `verifying`.
5. **Effectiveness.** The owner can record `effective` or `not_effective` with evidence from the 90th day after implementation. An early check returns 409. A failed check reopens the investigation and requires a revised RCA, approval and reimplementation.

### Closing an NCR

Only a quality manager can move an NCR from `verifying` to `closed`. A rejected request leaves the NCR and its audit trail unchanged.

| Condition, in evaluation order | HTTP response |
| --- | --- |
| NCR does not exist | 404 |
| NCR is still `open` or already `closed` | 409 |
| Caller is missing, inactive or not a quality manager | 403 |
| Missing closing note, incomplete containment, missing RCA approval, no actions or an unverified action | 422 |
| All prerequisites met and NCR is verifying | 200 |

## Postman

Import [NCR-CAPA.postman_collection.json](NCR-CAPA.postman_collection.json). Set `base_url` if Flask is running on a different port. The API accepts demo user IDs in request bodies and query parameters. The collection uses `INS001` for inspection, `QE001` and `QE002` for analysis and approval, `DO001` as action owner and `QM001` for closure.

| Folder | How to run it |
| --- | --- |
| 1. New critical NCR | Run in order. The collection captures the new NCR and CAPA IDs, checks validation errors and implements the action. |
| 2. Verify a due CAPA and close its NCR | Set `ready_ncr` and `ready_capa` to a separate verifying NCR and its last unverified action. The action must belong to `DO001` and be due today or earlier. This folder closes the NCR. Clear both variables after the run. |
| 3. Reports and reminders | Read repeat groups, overdue work and the owner inbox. |

With the two `ready_*` variables empty, the runner skips folder 2 and executes 20 requests. With an eligible pair it executes all 23. The automated tests exercise the 90-day boundary using test records.

## Tests and scheduled checks

```sh
python -m ncr.setup_db --test
python -m pytest -q ncr/tests
```

The acceptance tests use real MySQL transactions and leave test records in the test database. They cover T-01 through T-08, including invalid transitions, failed verification, closure permissions and audit protection.

Run `python -m ncr.jobs` daily to refresh repeat flags, remind owners of due checks and escalate overdue actions. The command writes to the in-app inbox. Schedule it separately from the Flask server.
