# Flask database migrations

Run these commands from `Batch-Nov-2026-16` with the project virtual environment active.
Flask-Migrate is already initialized. Use `--app ncr.app` to load the application.
Both application factories read MySQL settings from the existing `ncr/.env`.
Keep `migrations/` and its revision history in Git. Keep `ncr/.env` private.

```sh
python -m pip install -r requirements.txt
flask --app ncr.app db heads
flask --app ncr.app db current
flask --app ncr.app:create_test_app db current
```

The default target is `DB_NAME`. The test factory requires a separate
`TEST_DB_NAME` ending in `_test`. Both databases use the same revisions.

Generate the initial revision once, against an empty database. Running
`ncr.setup_db` or the acceptance suite first would create tables and hide
them from the schema comparison.

```sh
flask --app ncr.app db migrate -m "Initial database schema"
```

Review the revision in `migrations/versions` and include the audit triggers
from `ncr/audit/log.py`. Flask-Migrate cannot infer them from model metadata.
Apply the reviewed revision to the empty test database first, then the application database.

```sh
flask --app ncr.app:create_test_app db upgrade
flask --app ncr.app db upgrade
```
