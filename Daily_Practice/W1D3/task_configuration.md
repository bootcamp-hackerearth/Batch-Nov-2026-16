### Task: Create Application Configuration (`config.py`)

**Completed the following:**

- Created `config.py` to manage application configuration settings.
- Added all seven settings as specified in TDD Section 19:
  - `DATABASE_URL`
  - `CRITICAL_CONTAINMENT_HOURS`
  - `MAJOR_CONTAINMENT_HOURS`
  - `CORRECTIVE_DUE_DAYS`
  - `PREVENTIVE_DUE_DAYS`
  - `EFFECTIVENESS_DAYS`
  - `REPEAT_WINDOW_DAYS`
- Set the default values according to TDD Section 19.
- Used `python-dotenv` to load environment variables from the `.env` file.
- Created `.env` to store environment-specific configuration and database connection details.
- Created `.env.example` as a template for environment variables.
- Updated `.gitignore` to prevent `.env`, Python cache files, and virtual environment files from being committed to Git.

