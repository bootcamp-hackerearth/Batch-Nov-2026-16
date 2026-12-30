# Sprint 3 database migrations

Run commands from the repository root with the virtual environment active. The application factory uses `DB_NAME` and the test factory uses `TEST_DB_NAME` from `ncr/.env`. See the [setup instructions](../README.md#run-locally) for database configuration.

## Apply existing revisions

The initial revision is checked in. Use `db upgrade` on a new installation and after pulling schema changes. Seed users and items after the tables exist.

```sh
python -m flask --app ncr.app db heads
python -m flask --app ncr.app:create_test_app db upgrade
python -m ncr.setup_db --test
python -m flask --app ncr.app db upgrade
python -m ncr.setup_db
```

Check the installed revision on each database.

```sh
python -m flask --app ncr.app:create_test_app db current
python -m flask --app ncr.app db current
```

## Add a schema change

Start with a development database at the current head. Update the models in `ncr/models.py`, generate a revision and review the upgrade and downgrade operations.

```sh
python -m flask --app ncr.app db migrate -m "Describe the schema change"
python -m flask --app ncr.app:create_test_app db upgrade
python -m pytest -q ncr/tests
```

Flask-Migrate cannot infer MySQL trigger changes. Include those explicitly in the revision and verify the append-only audit tests. Commit the reviewed migration with the model change. Keep `ncr/.env` private.
