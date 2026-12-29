# How we work on Food Loop

Read this once before your first PR. Every rule here is checked in reviews.

## The rules

1. **Never push to main.** All work goes through a pull request (PR).
2. **One task, one branch, one PR.** The task ID comes from the Tasks sheet.
3. **Branch name:** `FL-xxx-short-name`, made from the latest main. Example: `FL-030-units-helper`.
4. **Every commit message starts with the task ID.** Example: `FL-030 add convert() and its tests`.
5. **A teammate reviews before you merge.** Your reviewer is the "Review:" name in the task's Remarks. Merge only after they approve.
6. **Never commit secrets or junk:** `.env`, `venv/`, `__pycache__/`, `media/`, `staticfiles/`. The `.gitignore` already skips them; don't force them in.

## Once per laptop: ruff and pre-commit

ruff checks the Python code (unused imports, likely bugs, line length 120) and formats it the same way for everyone. pre-commit runs ruff by itself every time you commit.

In the project folder, with your venv on:

```bash
pip install -r requirements-dev.txt
pre-commit install
```

Now `git commit` runs ruff first:

- If ruff fixed something, the commit stops. Run `git add` on the same files and commit again.
- If ruff found something it can't fix, read the message, fix that line, then `git add` and commit again.

Run it on the whole repo yourself:

```bash
ruff check .            # find problems
ruff check --fix .      # fix what ruff can
ruff format .           # format every file
pre-commit run --all-files
```

The settings are in `pyproject.toml`. Don't change them in a feature PR.

## Step by step

Start a task:

```bash
git checkout main
git pull origin main
git checkout -b FL-030-units-helper
```

Work, then save your changes:

```bash
git status                      # check what you changed
git add core/units.py core/test_units.py
git commit -m "FL-030 add convert() and its tests"
git push -u origin FL-030-units-helper
```

Open the PR on GitHub:

1. Base: `main`. Compare: your branch.
2. Title: the task ID and the task name, like `FL-030 Units helper`.
3. Fill in the template: what changed, how to test, screenshots.
4. Add your reviewer.
5. In the Tasks sheet: paste the PR link in column O and set the status to "In review".

Main moved while you worked? Bring it into your branch:

```bash
git checkout main
git pull origin main
git checkout FL-030-units-helper
git merge main
git push
```

After the review:

- Changes asked: fix them on the **same branch** and push. The PR updates by itself. Reply in the PR when done.
- Approved: merge, then delete the branch (GitHub shows a button for it).

## Where files go

| What | Folder |
|---|---|
| Research notes (interviews, food safety) | `docs/research/` |
| Wireframes | `docs/wireframes/<squad>/`, like `docs/wireframes/accounts/` |
| Data files (CSV) | `docs/data/` |
| Other documents (user stories, design) | `docs/` |
| Code | the app it belongs to: `accounts/`, `kitchen/`, `planner/`, `donations/`, `claims/`, `core/` |
| Templates and static files | `templates/` and `static/` |

Nothing new at the top of the repo unless the whole project needs it.

## Reviewing a teammate's PR

- Pull their branch and run it: `git fetch`, then `git checkout their-branch`, then `python manage.py test`.
- Check the task's "Done when" in the sheet, point by point.
- Comment on the exact line. Approve only when every point is met.
