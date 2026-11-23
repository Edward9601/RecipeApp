# Development and validation

## Version sources

- Python 3.14 is the project's target runtime. [`.python-version`](../.python-version) selects it for Render, and CI is configured to use Python 3.14 in [`.github/workflows/django.yml`](../.github/workflows/django.yml).
- Python package versions are pinned in [`requirements.txt`](../requirements.txt); Django is 6.1.3.
- TypeScript is declared as `^5.8.3` in [`package.json`](../package.json) and locked to 5.8.3 in [`package-lock.json`](../package-lock.json). The project does not pin a Node version.

Use the manifests as the source of truth rather than copying version numbers into application code.
For a repeatable checklist and lessons from the Python 3.14/Django 6 upgrade, see the [Python and Django upgrade guide](upgrading-python-django.md).

## Typical local commands

Configure database and Redis variables for the selected settings branch before starting Django. This project uses `python3.14` in the supported environment; if your shell only exposes `python3`, use `python3.14` explicitly for the venv and Django commands. The commands below assume PostgreSQL and Redis are available and `SECRET_KEY`, `DATABASE_URL`, and `REDIS_URL` are set (or loaded from `.env`):

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npm run build
python manage.py migrate
python manage.py runserver
```

Run the backend tests with a reachable Redis service and the matching URL:

```bash
python manage.py test
```

When the environment does not provide a `python` shim, use the explicit interpreter command instead:

```bash
python3.14 manage.py test
```

Build the browser code with `npm run build`; `npm run watch` runs the TypeScript compiler in watch mode. The build writes to `static/js/`, which is currently tracked. Make source edits in `src/` and review any generated output changes.

## Settings and environment variables

Read [`mywebsite/settings.py`](../mywebsite/settings.py) before changing deployment or local setup:

- `DJANGO_ENV=production` and `DJANGO_ENV=test` disable `.env` loading; other values load it. `DJANGO_ENV=test` also selects local file storage, so CI checks and migrations cannot use S3. `DJANGO_ENV` does not select the database or cache branch.
- `ENVIRONMENT=development` (the default) expects `DATABASE_URL` for PostgreSQL and reads `REDIS_URL` for cache and sessions. The database URL is parsed with `sslmode=require`.
- `ENVIRONMENT=test` and other non-development values use the individual `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` fields and read `LOCAL_REDIS_URL`.
- If `DATABASE_URL` is absent in the development branch, the current unconditional `DEBUG=True` makes settings fall back to the checked-in local SQLite path. This is a fallback, not a substitute for testing PostgreSQL behavior.
- `SECRET_KEY` is required. `DJANGO_SECRET_KEY` is not read by settings. The default cache backend and cache-backed sessions require a working Redis URL; merely passing `manage.py check` does not exercise them.
- Outside `DJANGO_ENV=test`, `manage.py test`, and GitHub Actions, default media storage is S3. Set the `AWS_*` variables before testing image uploads. Test mode uses local `test_media/` storage.

These settings still have important production gaps documented in [known issues](known-issues.md). Passing CI does not prove that the Render configuration or production storage is correct.

## GitHub Actions tests

The [Django workflow](../.github/workflows/django.yml) runs on an Ubuntu Linux runner for pushes and pull requests to `main` and `develop`. Its PostgreSQL and Redis service containers are isolated to the CI job, so tests need no production database or Redis credentials in GitHub Secrets. The job sets `DJANGO_ENV=test` to skip `.env` loading and S3 storage, `ENVIRONMENT=test` with disposable `DB_*` values for PostgreSQL, and `LOCAL_REDIS_URL=redis://127.0.0.1:6379/0` for cache-backed sessions. It also supplies a disposable `SECRET_KEY`.

The workflow runs `manage.py check`, applies migrations to the disposable PostgreSQL service, then runs `manage.py test --noinput`. Django creates a separate test database for its tests. Do not point CI tests at the app's production Redis or PostgreSQL instance. If a future integration test truly needs an external service, put only that service's credentials in GitHub Actions repository secrets and scope the test job appropriately; ordinary pull requests from forks do not receive those secrets.

## Data safety

Do not run [`populate_categories`](../recipes/management/commands/populate_categories.py) as a harmless repeatable seed command: its current implementation deletes all categories and tags before recreating preset values. Review the data impact and take an appropriate backup before running it against any database with user data.

## Test limitations

`python manage.py test` is the backend test entry point. As of this scan it discovers two authorization tests in `recipes/tests/test_views.py`; the other test modules are empty or commented out. With no Redis URL, both tests error during `force_login()` before their assertions run. Start Redis and set the URL chosen by `ENVIRONMENT` before treating a test result as a behavior check. There is no frontend test runner or `npm test` command, and `tsconfig.json` excludes `*.spec.ts`. Add tests that are executable and included in the relevant runner; do not count an uncollected spec file as validation.
