# Food Loop: set up on your laptop

Do these steps in order. It takes about 30 minutes the first time, most of it the PostgreSQL install.
If a step fails, look at "If something goes wrong" at the end before asking.

## What you need

- **Python 3.12 or 3.13** (3.10 and newer work). Check: `python --version`
- **Git.** Check: `git --version`
- **PostgreSQL 18** (17 is fine).

## 1. Install PostgreSQL

**Windows:**

1. Download the installer from https://www.postgresql.org/download/windows/ (the EDB one).
2. Keep the defaults. Port stays **5432**.
3. It asks for a password for the user `postgres`. Pick one and **write it down**.
4. Untick Stack Builder at the end. You don't need it.

**Mac:** install Postgres.app from https://postgresapp.com and press Initialize.

**Linux:** `sudo apt install postgresql`

## 2. Make our database

**Windows:** open **SQL Shell (psql)** from the Start menu. Press Enter four times (server, database, port, username), then type the `postgres` password from step 1.

**Mac and Linux:** run `psql postgres` (Linux: `sudo -u postgres psql`).

Then type these two lines. Pick your own password in place of `pick-a-password`:

```sql
CREATE USER foodloop WITH PASSWORD 'pick-a-password' CREATEDB;
CREATE DATABASE foodloop OWNER foodloop;
```

`CREATEDB` lets Django make a separate test database when you run the tests. Type `\q` to leave.

## 3. Get the code and install

```bash
git clone https://github.com/bhumikagowda944/Food-Loop.git
cd Food-Loop
python -m venv venv
```

Turn the venv on. Do this every time you open a new terminal:

| Where | Command |
|---|---|
| Windows PowerShell | `venv\Scripts\Activate.ps1` |
| Windows cmd | `venv\Scripts\activate.bat` |
| Mac and Linux | `source venv/bin/activate` |

You'll see `(venv)` at the start of the line. Then:

```bash
pip install -r requirements.txt
```

## 4. Make your .env

```bash
copy .env.example .env        (Windows)
cp .env.example .env          (Mac and Linux)
```

Open `.env` and change two things:

1. `DB_PASSWORD`: the password you picked in step 2.
2. `SECRET_KEY`: make one with this, then paste it between the single quotes:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

**Never commit .env.** It holds your passwords, and `.gitignore` keeps it out of git.

## 5. Run it

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. You should see:

```
Food Loop is running.
Database: PostgreSQL 18.x
```

http://127.0.0.1:8000/admin/ takes the superuser you just made.

## 6. Run the tests

```bash
python manage.py test
```

It should end with `OK`. When it does, your setup is done. Put the screenshot of the page from step 5 in your daily update.

## Where things go

| Folder | Whose | What |
|---|---|---|
| `config/` | everyone, carefully | settings and the main urls.py |
| `accounts/` | Accounts squad | users, roles, organizations, login |
| `kitchen/` | Kitchen squad | ingredients, dishes, recipe lines, stock, waste |
| `planner/` | Planner squad | sales, today's prep, purchase list |
| `donations/` | Donations squad | posting food, event donations |
| `claims/` | Claims squad | receivers, claims, volunteers, pickups |
| `core/` | everyone | shared helpers: units.py (FL-030), geo.py (FL-031) |
| `templates/`, `static/` | UI | base.html and site.css (FL-019) |

## Rules for every day

- **Pull before you start:** `git pull`, then `python manage.py migrate` if anyone added a migration.
- **New or changed model:** run `python manage.py makemigrations` in your branch and commit the migration file in the same PR as the model.
- **Two people changed the same app's models:** the second one to merge runs `makemigrations` again after pulling. Never edit someone else's migration file.
- **New package:** add it to `requirements.txt` with its exact version (`==`) in the same PR.
- **Never commit:** `.env`, `venv/`, `db.sqlite3`, `__pycache__/`.
- **File names:** letters, numbers, `-` and `_` only. No `:` `?` `*` `"` `<` `>` `|`. Windows can't create those, and one such name in main stops every Windows clone.

## If something goes wrong

| You see | Do this |
|---|---|
| `SECRET_KEY is not set` | `.env` is missing or not next to `manage.py`. Step 4. |
| `password authentication failed for user "foodloop"` | `DB_PASSWORD` in `.env` is not the password from step 2. |
| `connection refused` or `could not connect to server` | PostgreSQL is not running. Windows: open Services, find `postgresql-x64-18`, press Start. |
| `database "foodloop" does not exist` | Step 2 wasn't finished. Run the two lines again. |
| `permission denied to create database` (when testing) | In psql as `postgres`: `ALTER USER foodloop CREATEDB;` |
| `running scripts is disabled on this system` (PowerShell) | Run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| `'python' is not recognized` | Use `py` instead of `python` on Windows, or reinstall Python with "Add python.exe to PATH" ticked. |
| `No module named 'django'` or `'dotenv'` | The venv is off. Turn it on (step 3), then try again. |
| `error: invalid path` and `checkout failed` when cloning | A file name in main has a character Windows can't use (`:` for example). Tell me in the group; it gets renamed on GitHub. |

Still stuck after the table? Put the full error text (not a photo) in the group with what you typed just before it.
