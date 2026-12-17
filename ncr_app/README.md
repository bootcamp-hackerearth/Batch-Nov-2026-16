# NCR & CAPA Management System

A REST API backend application developed using **Python Flask and MySQL** to manage Non-Conformance Reports (NCR) and Corrective and Preventive Actions (CAPA).

The application helps organizations record quality issues, contain defects, identify root causes, implement corrective and preventive actions, verify their effectiveness, and close NCRs.

## Features

- **NCR Management:** Create, retrieve, update, and delete Non-Conformance Reports.
- **Containment:** Record immediate actions to prevent defects from spreading.
- **Root Cause Analysis (RCA):** Record root causes using 5 Why and Fishbone methods.
- **RCA Approval:** Allow authorized Quality Engineers to approve root cause analysis.
- **CAPA Management:** Create corrective and preventive actions with due-date validation.
- **CAPA Implementation:** Record implementation details and supporting evidence.
- **Effectiveness Verification:** Verify whether implemented actions are effective.
- **NCR Closure:** Close NCRs after satisfying the required business conditions.
- **Reports:** Generate NCR summary reports and identify recurring quality issues.
- **Status Tracking:** Maintain status transition history using a transition log.

## Technologies Used

- Python
- Flask
- MySQL
- MySQL Connector/Python
- python-dotenv
- REST API
- Postman (API Testing)

## Project Structure

```text
ncr_app/
│
├── app/
│   ├── __init__.py
│   ├── db.py
│   ├── models.py
│   └── routes/
│       ├── __init__.py
│       ├── ncr_routes.py
│       ├── action_routes.py
│       ├── capa_routes.py
│       └── report_routes.py
│
├── .env
├── .gitignore
├── README.md
├── requirements.txt
├── run.py
└── schema.sql
```

### Folder Description

- `app/__init__.py`: Initializes the Flask application and registers blueprints.
- `app/db.py`: Contains database connection and reusable database functions.
- `app/models.py`: Contains the NCR model and validation logic.
- `app/routes/`: Contains API endpoints separated by functionality.
- `schema.sql`: Contains SQL commands to create the database tables.
- `run.py`: Entry point to run the Flask application.
- `.env`: Stores database credentials and application configuration.

## Database Design

The application uses MySQL with five main tables:

| Table | Purpose |
|---|---|
| `ncr` | Stores non-conformance report details |
| `containment` | Stores immediate containment actions |
| `rca` | Stores root cause analysis and approval details |
| `capa` | Stores corrective and preventive actions |
| `transition_log` | Maintains status change history |

The database uses primary keys, foreign keys, ENUM constraints, JSON columns, and transactions to maintain data consistency.

## Application Workflow

The application follows this workflow:

1. Create an NCR when a quality issue is identified.
2. Record containment actions to prevent the issue from spreading.
3. Perform Root Cause Analysis (RCA).
4. Get RCA approval from the Quality Engineer.
5. Create corrective or preventive actions (CAPA).
6. Implement the CAPA.
7. Verify the effectiveness of the implemented action.
8. Close the NCR after all required conditions are satisfied.

### NCR Status Flow

`open → contained → investigating → capa_open → verifying → closed`

### CAPA Status Flow

`open → implemented → verified`

If a CAPA is not effective, its status becomes `closed`, and a new CAPA can be created.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd ncr_app
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL Database

Open MySQL Workbench or MySQL Shell and execute the SQL commands available in `schema.sql`.

This creates the `ncr_db` database and its five tables.

### 5. Configure Environment Variables

Create a `.env` file in the root directory:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=ncr_db

QUALITY_ENGINEER_ID=qe1
QUALITY_MANAGER_ID=qm1
```

Replace the database credentials with your own MySQL configuration.

### 6. Run the Application

```bash
python run.py
```

The Flask application runs at:

`http://127.0.0.1:5000`

## API Endpoints

Base URL: `http://127.0.0.1:5000/api/v1`

### 1. NCR Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ncrs` | Create a new NCR |
| GET | `/ncrs` | Retrieve all NCRs |
| GET | `/ncrs/{ncr_id}` | Retrieve a specific NCR |
| PUT | `/ncrs/{ncr_id}` | Update NCR description |
| DELETE | `/ncrs/{ncr_id}` | Delete an open NCR |
| POST | `/ncrs/{ncr_id}/close` | Close an NCR |

### 2. Containment and RCA

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ncrs/{ncr_id}/containment` | Add containment action |
| POST | `/ncrs/{ncr_id}/rca` | Submit root cause analysis |
| POST | `/ncrs/{ncr_id}/rca/approve` | Approve RCA |

### 3. CAPA Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ncrs/{ncr_id}/capas` | Create a CAPA |
| POST | `/ncrs/capas/{capa_id}/implement` | Implement a CAPA |
| POST | `/ncrs/capas/{capa_id}/effectiveness` | Check CAPA effectiveness |

### 4. Reports

| Method | Endpoint | Description |
|---|---|---|
| GET | `/reports/summary` | Generate NCR summary |


## API Testing

All API endpoints can be tested using **Postman**.

For POST and PUT requests:

1. Select the appropriate HTTP method.
2. Enter the API endpoint.
3. Select Body → raw → JSON.
4. Enter the required JSON request data.
5. Click Send.
6. Verify the response and HTTP status code.

The application uses appropriate HTTP status codes such as:

- `200` – Successful request
- `201` – Resource created successfully
- `403` – Forbidden
- `404` – Resource not found
- `409` – Conflict with the current resource state
- `422` – Validation error
- `500` – Internal server error

## Business Rules and Validations

- Critical NCR containment must be completed within 24 hours.
- Other NCR containment must be completed within 72 hours.
- A 5 Why analysis must contain at least three causes.
- The person who raised an NCR cannot approve its RCA.
- Corrective CAPA due dates must be within 30 days of RCA approval.
- Preventive CAPA due dates must be within 60 days of RCA approval.
- Only the Quality Manager can close an NCR.
- An NCR cannot be closed if containment is incomplete, RCA is not approved, CAPA actions are pending, or no CAPA is verified.

## Security and Data Consistency

- Database credentials are stored in environment variables.
- Parameterized SQL queries are used to prevent SQL injection.
- Database transactions use `commit()` and `rollback()` to maintain data consistency.
- Status changes are recorded in the `transition_log` table.

**Note:** This is a learning project. Role authorization is implemented using configured user IDs; a complete login and authentication system is not included.

## Author

Developed as a Flask and MySQL backend learning project to understand REST APIs, CRUD operations, database integration, SQL transactions, and business logic implementation.
