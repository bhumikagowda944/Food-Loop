# FoodLoop

**Food Loop – Group Project**

A food donation, grocery management and food waste reduction platform built with Python and Django. It connects donors (homes, restaurants, grocery stores) with NGOs and receivers.

## The problem

Restaurants, stores and households often have surplus food while others need it. FoodLoop aims to connect them before it goes to waste.

## Planned features

- Role-based accounts for donors, NGOs, receivers and administrators
- Cooked, raw and packaged food donations with safety checks
- Grocery inventory with expiry and low-stock alerts
- Rule-based matching of donations to NGOs
- Request, approval, pickup and distribution tracking
- Dashboards, notifications and CSV/PDF reports

## How it works

1. A donor lists surplus food.
2. An NGO requests a quantity.
3. The donor approves, and that quantity is reserved.
4. The NGO collects the food and records its distribution.

## Project status

**Phase 1 of 8 is complete, plus the main grocery pages from Phase 4.** The data models, admin panel and reservation logic also work.

Grocery pages and login are also built. The public website, registration and dashboards are not.

| Available now | Planned |
|---|---|
| Custom user model with roles | Registration, login pages, role permissions |
| Donor and NGO profiles | NGO verification workflow |
| Grocery, donation and request models | Website pages and dashboards |
| Safe approve and cancel logic | Smart matching, notifications |
| Food expiry validation | Charts, CSV/PDF reports |
| Grocery pages, admin and 7 tests | Deployment guide |

## Tech stack

- Python
- Django 5.2 LTS
- SQLite (MySQL optional)
- Pillow
- Bootstrap 5 for the interface
- Chart.js planned

## Getting started

You need Python 3.10 or newer. Open a terminal in the `foodloop` folder.

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in with the account you created.

## Using the grocery pages

1. In the admin (`/admin/`), create a user with the role **Business donor** or **Individual donor**. Admin accounts cannot open grocery pages unless they have a donor role.
2. Log out, then log in at `/login/`.
3. At `/groceries/` you can search, filter, add and edit items, see expiry and low-stock alerts, and donate from stock.

Donations from stock start as **Under review**; set them to **Available** in the admin. Cancelling a listing does not yet return its stock.

The pages load Bootstrap and fonts from the internet.

## Testing

```bash
python manage.py test            # expected: Ran 7 tests ... OK
```

The tests cover over-reservation, releasing stock once, approval permission, expired food, stock donation and grocery page ownership.

### Manual checks in the admin

1. Eleven categories are already listed.
2. A packaged donation with a past expiry date is refused.
3. A cooked donation without a preparation time is refused.

## Project structure

| Folder | Contents |
|---|---|
| `config` | Settings and URLs |
| `accounts` | Users, roles, donor profiles |
| `organizations` | NGO profiles |
| `groceries` | Categories, inventory, stock history |
| `donations` | Food listings and safety validation |
| `donation_requests` | Requests, approval and cancellation |
| `pickup`, `distribution` | Collection and distribution records |
| `notifications`, `reports` | Alerts, complaints, audit log |
| `dashboard` | Reserved for pages and dashboards |

See `ARCHITECTURE.md` for database relationships, page list and team allocation.

## Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `DEBUG` | `1` for development, `0` for production | `1` |
| `SECRET_KEY` | Required when `DEBUG=0` | development key |
| `ALLOWED_HOSTS` | Comma-separated host names | `127.0.0.1,localhost` |
| `TIME_ZONE` | Local time zone | `Asia/Kolkata` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | MySQL settings; leave `DB_NAME` unset to use SQLite | unset |

For MySQL, also run:

```bash
pip install mysqlclient
```

## Contributing

1. Create a feature branch from `develop`, for example `feature/donations`.
2. Run the tests before pushing.
3. Open a pull request and get one review.
4. Never commit `.env`, the database or uploaded media.

## Important notes

- Approve and cancel requests through `donation_requests/services.py`. Editing a status in the admin does not move stock.
- The 6-hour collection limit for cooked food is a placeholder. Confirm it against current food safety guidance before real use.
