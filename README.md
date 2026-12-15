# RecipeApp

RecipeApp is a server-rendered Django site for creating and browsing recipes. A recipe can have ingredients, ordered steps, categories, tags, images, and linked sub-recipes. Django templates render the pages; HTMX loads search results and form fragments; TypeScript handles browser interactions.

The repository links a [live site](https://recipeapp-17q5.onrender.com) and describes its Render configuration in [`render.yaml`](render.yaml). See [known issues](docs/known-issues.md) before relying on that configuration for a new deployment.

## Stack

- Python 3.14 and Django 6.1.3, as pinned by [`.python-version`](.python-version) and [`requirements.txt`](requirements.txt)
- PostgreSQL for the configured development/deployment database; SQLite is used as a fallback when `DATABASE_URL` is missing and `DEBUG` remains true
- Redis for Django cache and session storage
- Django templates, Bootstrap 5, HTMX, and TypeScript; [`package-lock.json`](package-lock.json) locks the frontend dependency
- S3 storage for uploaded media outside test runs

## Local setup

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npm run build
```

Set `SECRET_KEY` and the database/cache variables before running Django. [`mywebsite/settings.py`](mywebsite/settings.py) loads a root `.env` file unless `DJANGO_ENV` is `production` or `test`. The default `ENVIRONMENT=development` uses `DATABASE_URL` for PostgreSQL and `REDIS_URL` for Redis. For a local database configured with separate `DB_*` fields, set `ENVIRONMENT` to another value and provide `LOCAL_REDIS_URL`. Redis is needed for cached sessions and recipe list/detail requests. Uploaded files use S3 by default, so configure the `AWS_*` variables before testing uploads. Keep `.env` and credentials out of Git.

```bash
python manage.py migrate
python manage.py runserver
```

For an isolated local smoke check without `.env`, `DJANGO_ENV=production SECRET_KEY=local-only python manage.py check` uses the current SQLite fallback. That fallback is an implementation detail and does not validate the PostgreSQL or Redis paths. See the [development guide](docs/development.md) for the exact environment mapping and test commands.

## Where to work

- [Repository map](docs/repo-map.md): routes, model relationships, templates, browser source, and deployment entry points
- [Development and validation](docs/development.md): runtime setup, environment behavior, build and test commands
- [Known issues](docs/known-issues.md): verified gaps to check before changing a related area
- [Agent guidance](AGENTS.md): project conventions for coding assistants

Edit browser code in [`src/`](src/) and run `npm run build` to regenerate the tracked files in [`static/js/`](static/js/). Django tests run with `python manage.py test`; current coverage is limited and requires a working Redis configuration. The TypeScript build is the only configured frontend check.
