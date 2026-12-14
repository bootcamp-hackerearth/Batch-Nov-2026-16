# Non-Conformance and CAPA Management System

## 1. Project Overview

The Non-Conformance and Corrective and Preventive Action (CAPA) Management System is a manufacturing quality management application developed using Python, Flask, SQLAlchemy, and MySQL.

The system helps organizations record product defects, manage containment activities, identify root causes, assign corrective and preventive actions, and verify their effectiveness before closing non-conformances.

## 2. Problem Statement

Non-conformances are recorded in different places, and corrective actions are assigned through emails without proper tracking.

As a result:

- The same defects may occur repeatedly.
- Root causes may not be properly identified.
- Corrective actions may not be completed on time.
- Effectiveness of corrective actions may not be verified.
- Audit tracking becomes difficult.

## 3. Project Objectives

The main objectives of this project are:

- Maintain a centralized register for all non-conformances.
- Record and track containment activities.
- Perform Root Cause Analysis (RCA) using 5-Why and Fishbone methods.
- Create and manage Corrective and Preventive Actions (CAPA).
- Track CAPA implementation and effectiveness verification.
- Maintain an audit trail of status transitions.
- Identify repeated non-conformances.
- Generate effectiveness reminders and overdue CAPA escalations.
- Ensure NCRs are closed only after required verification and approval.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | REST API development |
| Flask-SQLAlchemy | Database ORM |
| MySQL | Database management |
| Flask-Migrate | Database migrations |
| PyMySQL | MySQL database connection |
| Pytest | Automated testing |
| Postman | API testing |
| Git and GitHub | Version control |

## 5. Project Structure

```text
NCR_2/
│
├── intake/
│   └── ncr.py
│
├── containment/
│   ├── containment.py
│   └── hold.py
│
├── rca/
│   └── rca.py
│
├── capa/
│   ├── capa.py
│   └── effectiveness.py
│
├── lifecycle/
│   ├── transitions.py
│   └── closure.py
│
├── repeats/
│   └── detect.py
│
├── audit/
│   └── log.py
│
├── notifications/
│   ├── __init__.py
│   └── notification.py
│
├── api/
│   ├── ncr_routes.py
│   ├── containment_routes.py
│   ├── rca_routes.py
│   ├── rca_approval_routes.py
│   ├── capa_routes.py
│   ├── capa_workflow_routes.py
│   ├── closure_routes.py
│   └── repeat_routes.py
│
├── tests/
│   ├── conftest.py
│   └── test_acceptance.py
│
├── data/
│   └── NCR_CAPA_Sprint2.postman_collection.json
│
├── migrations/
│
├── app.py
├── config.py
├── extensions.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## 6. Main Functionalities

### 6.1 NCR Creation

- Create a new Non-Conformance Report.
- Validate required information.
- Support incoming, in-process, final, customer, and audit sources.
- Support minor, major, and critical severity levels.
- Require lot ID or serial number for final inspection NCRs.

### 6.2 Automatic Lot Hold and Notifications

- Automatically create a lot hold for critical NCRs.
- Generate a notification for the Quality Manager.
- Store notification and hold records in the database.

### 6.3 Containment Management

- Record immediate containment actions.
- Assign an owner.
- Calculate containment deadlines.
- Flag late containment activities.
- Update NCR status after containment.

### 6.4 Root Cause Analysis (RCA)

- Support 5-Why and Fishbone analysis methods.
- Record the problem statement and causes.
- Categorize root causes.
- Require RCA approval before CAPA creation.
- Prevent the NCR creator from approving their own RCA.

### 6.5 CAPA Management

- Create corrective and preventive actions.
- Assign owners and due dates.
- Validate permitted due-date periods.
- Track CAPA status and implementation.

### 6.6 Effectiveness Verification

- Set an effectiveness check due date 90 days after implementation.
- Record effectiveness results.
- Mark effective CAPAs as verified.
- Return ineffective CAPAs to an in-progress state.
- Generate effectiveness reminders when checks become due.

### 6.7 NCR Closure

- Require an RCA before closure.
- Require all CAPAs to be verified.
- Allow only the Quality Manager role to close an NCR.
- Validate the NCR lifecycle status before closure.

### 6.8 Repeat NCR Detection

- Identify repeated NCRs using item ID and root cause category.
- Use a configurable 180-day repeat detection window.
- Flag matching NCR records.

### 6.9 Audit Trail

- Record NCR and CAPA status transitions.
- Store previous status and new status.
- Record the responsible actor and timestamp.

### 6.10 Overdue CAPA Escalation

- Identify overdue corrective and preventive actions.
- Escalate overdue CAPAs to the Quality Manager.
- Avoid creating duplicate escalation notifications.

## 7. NCR Lifecycle

The main NCR lifecycle is:

```text
Open
  |
  v
Contained
  |
  v
Investigating
  |
  v
CAPA Open
  |
  v
Verifying
  |
  v
Closed
```

If the effectiveness verification is unsuccessful, the NCR returns to the investigation stage for further action.

## 8. Business Rules and Configurations

| Business Rule | Configuration |
|---|---|
| Critical containment deadline | 24 hours |
| Major containment deadline | 72 hours |
| Corrective action due period | 30 days |
| Preventive action due period | 60 days |
| Effectiveness verification period | 90 days |
| Repeat NCR detection window | 180 days |

## 9. Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.13
- MySQL Server
- MySQL Workbench
- Git
- Postman

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd NCR_2
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root.

Add the following configuration:

```env
SECRET_KEY=your_secret_key
DB_USER=root
DB_PASSWORD=your_mysql_password
```

Use your own MySQL credentials. Do not commit the `.env` file to GitHub.

### Step 6: Create the MySQL Database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE ncr;
```

### Step 7: Run the Application

```bash
python app.py
```

The application runs locally at:

```text
http://127.0.0.1:5000
```

## 10. API Endpoints

All endpoints use the base URL:

`http://127.0.0.1:5000/api/v1`

| No. | Method | Endpoint | Description |
|---|---|---|---|
| 1 | POST | `/ncrs` | Create a new NCR |
| 2 | POST | `/ncrs/{ncr_id}/containment` | Record containment |
| 3 | POST | `/ncrs/{ncr_id}/rca` | Create RCA |
| 4 | POST | `/ncrs/{ncr_id}/rca/approve` | Approve RCA |
| 5 | POST | `/ncrs/{ncr_id}/capa` | Create CAPA |
| 6 | POST | `/capa/{capa_id}/implement` | Mark CAPA implemented |
| 7 | POST | `/capa/{capa_id}/effectiveness` | Record effectiveness result |
| 8 | POST | `/ncrs/{ncr_id}/close` | Close NCR |
| 9 | GET | `/ncrs/repeats` | Get repeat NCR report |
| 10 | GET | `/capas/effectiveness/reminders` | Get effectiveness reminders |
| 11 | GET | `/capas/overdue/escalations` | Get overdue CAPA escalations |

## 11. API Testing with Postman

The project includes a Postman collection containing all 11 API requests.

Collection file:

`data/NCR_CAPA_Sprint2.postman_collection.json`

Import the collection into Postman.

Set the collection variables:

| Variable | Value |
|---|---|
| `base_url` | `http://127.0.0.1:5000` |
| `ncr_id` | Generated NCR ID |
| `capa_id` | Generated CAPA ID |

The NCR and CAPA IDs can be populated automatically through the collection's post-response scripts.

Execute the requests in the appropriate workflow order to test the complete NCR and CAPA process.

## 12. Automated Testing

The project uses Pytest for automated acceptance testing.

Run all tests:

```bash
python -m pytest -v
```

Run only acceptance tests:

```bash
python -m pytest tests/test_acceptance.py -v
```

The acceptance test suite covers:

- T-01: Invalid NCR lifecycle transition.
- T-02: CAPA creation without approved RCA.
- T-03: NCR closure blocked by unverified CAPA.
- T-04: Critical NCR notification and automatic lot hold.
- T-05: Repeat NCR detection.
- T-06: Effectiveness verification reminders.
- T-07: Overdue CAPA escalation.
- T-08: Audit trail and transition history.

Expected acceptance test result: **8 passed**.

## 13. Database Migrations

The project uses Flask-Migrate and Alembic to manage database schema changes.

Check the current migration:

```bash
flask --app app db current
```

After making model changes, generate a migration:

```bash
flask --app app db migrate -m "Describe schema change"
```

Apply the migration:

```bash
flask --app app db upgrade
```

## 14. Expected System Benefits

- Centralized non-conformance tracking.
- Improved visibility of quality issues.
- Faster containment of critical defects.
- Structured root cause investigation.
- Better corrective and preventive action tracking.
- Verification of corrective action effectiveness.
- Improved audit traceability.
- Reduced recurrence of manufacturing defects.

## 15. Project Status

**Sprint 2 implementation completed.**

The project includes NCR creation, containment, RCA, RCA approval, CAPA management, effectiveness verification, NCR closure validation, repeat NCR detection, audit logging, reminders, and overdue CAPA escalation.

Automated acceptance tests and Postman API testing are included.