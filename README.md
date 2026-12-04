# Batch-Nov-2026-16
# Defect Tracker CLI

## Project Overview

Defect Tracker CLI is a command-line application developed using Python to manage and track defects. It allows users to create, view, update, delete, and monitor defects through an interactive terminal interface.

The application also integrates with an external API to retrieve inspector details and assign inspectors to defects. Defect records are stored locally in JSON format.

## Features

- Add product and process defects.
- View all recorded defects.
- Update defect statuses.
- Delete defects.
- Display open defects.
- Generate status-wise summaries.
- Retrieve inspector details using an API.
- Assign inspectors to defects.
- Store and load defect records using JSON.
- Handle invalid inputs and application errors.
- Automated unit testing using pytest.

## Technologies Used

- **Python** – Core application development.
- **JSON** – Local data storage.
- **Requests** – HTTP API integration.
- **Pytest** – Unit testing.

## Project Structure

```text
defectTrackerCLI/
│
├── main.py
├── models.py
├── storage.py
├── api_client.py
├── exceptions.py
├── utils.py
├── data.json
├── requirements.txt
├── README.md
│
└── tests/
    ├── conftest.py
    └── test_defect_tracker.py
```

## Installation

1. Clone the repository:

   ```bash
   git clone <repository-url>
   ```

2. Navigate to the project directory:

   ```bash
   cd defectTrackerCLI
   ```

3. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

4. Activate the virtual environment:

   **Windows:**
   ```bash
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Run the following command from the project directory:

```bash
python main.py
```

## Running Unit Tests

Execute the following command:
```bash
pytest -v
```
This runs the automated tests and displays their results.

## Error Handling

The application uses custom exceptions to handle invalid severity levels, invalid statuses, missing defects, storage errors, and API-related errors.


## What will the final application look like?

```text
===== DEFECT TRACKER =====

1. Add defect
2. List all defects
3. Update defect status
4. Delete defect
5. Show open defects
6. Show summary
7. Show inspectors (API)
8. Assign inspector (API)
9. Submit defect report (API)
0. Exit

Choose an option:
```