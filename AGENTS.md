# Agent guidance

Read the [repository map](docs/repo-map.md) before broad changes. It describes the current architecture and request flows. Consult the [development guide](docs/development.md) for commands, runtime versions, and configuration notes, and check [known issues](docs/known-issues.md) before changing an affected area.

## Before coding

- Confirm the relevant route, model, form, template, and TypeScript call path in the repository map and implementation. Regular recipes and sub-recipes share the `Recipe` model; `is_sub_recipe` distinguishes them.
- Check the working tree before editing and preserve unrelated tracked or untracked changes.
- Read `mywebsite/settings.py` for environment behavior. `DJANGO_ENV` controls `.env` loading, while `ENVIRONMENT` selects database and Redis variables. Tests need a reachable Redis service because sessions use the cache backend.
- For any mutating recipe endpoint, scope object lookup by the signed-in owner and recipe type. Keep a focused regression test for authorization and changed behavior.
- Review migrations before schema changes and avoid editing old migration history as routine cleanup. `populate_categories` deletes all categories and tags; do not run it against data you intend to keep.

## Verify and report

- Run `python manage.py check` and focused Django tests for Python changes. Run `npm run build` for TypeScript changes and inspect generated `static/js/` diffs. See the development guide for setup and test limitations.
- Report the commands actually run, the number of tests collected, failures or skipped checks, and any adjacent known issue that limits confidence in the change.

## Coding conventions

- Keep each module and function focused on one responsibility. Keep HTTP handling, validation, persistence, and browser behavior separated.
- For new non-trivial Django persistence logic, use an app-local repository layer and keep views/forms from accumulating query and persistence workflows. Avoid one-method repository wrappers and do not refactor legacy code outside the task.
- Add focused unit tests for changed behavior and regression cases. Do not treat the currently sparse test suite as evidence that an area is covered.
- Write a nearby inline comment when it would help another developer understand a non-obvious choice, assumption, edge case, fallback, exception catch, state transition, or important data rule. Explain why the code works this way and what could go wrong if the detail is missed. Keep comments accurate as code changes; skip comments that only restate obvious operations.
- Follow the TypeScript and Django rules in [`.github/instructions/typescript.instructions.md`](.github/instructions/typescript.instructions.md) and [`.github/instructions/django.instructions.md`](.github/instructions/django.instructions.md) for matching files.
- Treat `src/**/*.ts` as the frontend source of truth. Regenerate `static/js/` with the documented build command rather than editing compiled output by hand.
- Preserve existing behavior unless a task explicitly calls for a behavior change. Make changes surgical, report discovered adjacent risks, and do not silently broaden scope.
- Use `requirements.txt` and `package-lock.json` as dependency-version references. Do not add or upgrade dependencies without a task need.
