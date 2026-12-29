# FoodLoop

[![CI](https://github.com/bhumikagowda944/Food-Loop/actions/workflows/ci.yml/badge.svg)](https://github.com/bhumikagowda944/Food-Loop/actions/workflows/ci.yml)

**Plan smart. Waste less. Share more.**

FoodLoop is a Django web platform designed to reduce food waste across the food service lifecycle, from kitchen planning to surplus redistribution. It combines two integrated modules:

- **MealMind** — Kitchen inventory, demand-based prep planning, purchase list generation, expiry tracking, and a waste log to prevent waste before it occurs.
- **Surplus Food Connector** — Real-time surplus food listing, proximity-based NGO matching, claim coordination, and delivery tracking for restaurants, bars, dhabas, cafes, bakeries, hotels, cloud kitchens, caterers, and event hosts.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Solution Overview](#solution-overview)
3. [How It Works](#how-it-works)
4. [Users and Roles](#users-and-roles)
5. [Features](#features)
6. [Pages](#pages)
7. [System Architecture](#system-architecture)
8. [Database Design](#database-design)
9. [Tech Stack](#tech-stack)
10. [Project Structure](#project-structure)
11. [Getting Started](#getting-started)
12. [Environment Variables](#environment-variables)
13. [Team and Responsibilities](#team-and-responsibilities)
14. [Roadmap](#roadmap)
15. [Testing](#testing)
16. [Risks and Safety](#risks-and-safety)
17. [Documentation](#documentation)
18. [Contributing](#contributing)
19. [License](#license)

---

## Problem Statement

Food waste occurs across procurement, preparation, and service due to disconnected workflows:

| Challenge | Impact |
|---|---|
| **Over-preparation** | Kitchens cook more than daily demand and discard unsold food at closing. |
| **Untracked inventory** | Ingredients expire in storage without timely stock or shelf-life visibility. |
| **Event surpluses** | Weddings, banquets, and large gatherings frequently leave behind untouched food. |
| **Limited NGO visibility** | NGOs, shelters, and orphanages lack a real-time channel to discover nearby available food. |
| **Siloed systems** | Kitchen planning and food donation operate separately, preventing seamless redistribution. |

## Solution Overview

FoodLoop unifies waste prevention and food recovery within a single platform:

| Module | Purpose |
|---|---|
| **MealMind** | Kitchen inventory, prep quantity recommendations, purchase lists, expiry alerts, and a waste log to prevent waste before it happens. |
| **Surplus Food Connector** | Donation and logistics workflow to rescue surplus food after it is prepared or nearing expiry. |

**MealMind in one line:** know what you have, know what you'll sell, cook and buy only that, and donate whatever is left.

> [!TIP]
> **The bridge:** When an ingredient approaches expiry or prepared food remains at closing time, FoodLoop prompts **"Use it or donate it."** One tap converts the surplus item directly into a donation listing.

```mermaid
flowchart LR
    A["MealMind<br/>Cook the right amount<br/>Buy only what you need"] -->|"Surplus at closing"| C["Surplus Food Connector<br/>Post listing, receiver claims"]
    A -->|"Nearing expiry"| C
    C --> D["Impact Tracking<br/>Meals saved, kg rescued"]
```

## How It Works

### Account Verification Flow

```mermaid
flowchart LR
    A[Register] --> B["Email code<br/>(6 digits)"]
    B --> C["Upload documents<br/>(license / NGO registration / ID)"]
    C --> D[Pending]
    D --> E{Admin review}
    E -->|Approved| F[Active, emailed]
    E -->|"Rejected (reason)"| G[Emailed]
    F --> H[Role-based dashboard]
    H --> I[Primary workflow]
```

Until an admin approves the account, the user sees only a status page listing what is still missing (email code, documents). Every other page sends them there.

### Donation Flow (Surplus Food Connector)

```mermaid
flowchart TD
    A[Donor posts surplus food] --> B{Safety window valid?}
    B -->|No| X[Listing refused]
    B -->|Yes| C["Nearby verified receivers alerted<br/>3 km -> 5 km -> 10 km"]
    C --> D{Claimed before deadline?}
    D -->|No| E[Expired, donor notified]
    D -->|Yes| F[Receiver claims full or partial portions]
    F --> G[Exact pickup address and handover code revealed]
    G --> H[Volunteer or receiver picks up]
    H --> I[Donor handover code entered, delivery confirmed by receiver]
    I --> J[Completed, impact metrics updated]
```

The donor may edit a listing while nobody has claimed it, and may cancel any time before pickup with a reason; claimers are notified and the status moves to **Cancelled**.

### Planner Flow (MealMind)

```mermaid
flowchart TD
    A["Configure dishes and recipes<br/>(one-time setup)"] --> B[Log stock with expiry dates and daily sales]
    B --> C["Daily prep recommendation:<br/>Suggested cooking quantity"]
    C --> D["Purchase list =<br/>required ingredients minus current stock"]
    D --> E["Expiring inventory:<br/>Use it or donate it"]
    E --> F["End-of-day check:<br/>Remaining food?"]
    F -->|"One tap"| G[Create donation listing]
    F -->|"Not usable"| H[Record in waste log]
```

### MealMind Daily Cycle

```
Morning
  Check expiring items -> use them first, or donate
  Open prep suggestion -> see how much to cook
  Check purchase list  -> buy only what is missing

During the day
  Kitchen cooks and sells

Closing time
  Enter sales for each dish
  End-of-day check -> leftover food?
     |
     |-- Safe and untouched -> one tap -> donation listing
     '-- Not usable -> record in the waste log

Over time
  Sales history grows -> prep suggestions become more accurate
  Waste log shows what to cook less of
```

### MealMind Functionalities

| # | Functionality | How it works |
|---|---|---|
| 1 | **Dishes and recipe setup** | The business adds its dishes (e.g., "Dal Rice plate") and, for each dish, lists the ingredients and quantity used per portion (e.g., 80 g dal, 100 g rice). Recipes can also be uploaded in the `dishes.csv` format; bad rows are listed and good rows saved. |
| 2 | **Kitchen inventory** | Each ingredient in stock is recorded with quantity, unit, purchase date, and expiry date (defaulting to purchase date plus the ingredient's shelf life). Using stock reduces the quantity; at 0 it becomes `used`. An "expiring soon" list (default: next 2 days) is always visible. |
| 3 | **Daily sales logging** | The owner picks a date (today by default) and enters portions sold per dish with one Save. Past dates can be edited; future dates are refused. Closed days can be marked and are skipped in averages. |
| 4 | **Prep quantity suggestion** | The suggestion is the average of the same weekday over the last 4 weeks that have sales, rounded up. A dish with no sales yet shows "no sales yet, enter your own number". Each suggestion shows its history (e.g., "last 4 Mondays: 40, 45, 38, 42"). |
| 5 | **Automatic purchase list** | Needed ingredients (chosen portions x recipe, units converted) minus available stock that does not expire before the date, never below 0. The list can cover 1 to 7 days, be ticked off to add real purchases to stock, printed, or shared as text. |
| 6 | **Expiry alerts and "Use it or donate it"** | When stock nears expiry the owner can add a note to tomorrow's prep or donate it: the post-food form opens pre-filled, the stock item is linked, and its status becomes `donated`. |
| 7 | **End-of-day check** | For each dish: prepared minus sold = left. For each one the owner chooses donate (pre-filled post-food form), waste (waste log) or keep, then saves once. |
| 8 | **Food waste log** | Anything discarded is recorded with item, quantity, unit, reason (`expired`, `over_cooked`, `spilled`, `returned`), note and date. A weekly total and a 30-day breakdown by reason and item show where the kitchen wastes the most. |

### How MealMind Connects to the Donation Side

MealMind prevents waste and the Connector rescues what still remains. A donation can link back to the stock item it came from.

| Trigger in MealMind | What happens |
|---|---|
| **Ingredient nearing expiry** | "Use it or donate it" prompt, then a donation if chosen |
| **Leftover food at closing** | End-of-day check, then a donation listing |

### Example Scenarios

- **Daily food business (with MealMind):** A dhaba sells about 40 plates of dal-rice on Mondays. The app suggests preparing 41 plates, calculates the dal and rice needed, subtracts what is already in stock, and produces a shopping list. At 10:30 PM, 8 plates are left untouched. The owner taps "Donate", and the Connector alerts nearby kitchens.
- **Daily food business (surplus):** A dhaba has 30 plates of dal and rice remaining at 10:30 PM. The owner posts the listing, a verified community kitchen 2 km away receives an alert and claims it, a volunteer completes pickup, and the dhaba's impact dashboard records 30 meals saved.
- **Large event:** A caterer posts 150 untouched plates ahead of a wedding's conclusion. Verified receivers within 10 km are alerted at once; three NGOs claim 50 plates each, and volunteers coordinate pickup from the venue.

### Business Rules

| Area | Policy |
|---|---|
| **Food safety** | Only untouched food in clean, covered containers is permitted. Served plates, open buffet trays and alcohol are never accepted. The donor ticks three confirmations (untouched, covered containers, no alcohol) when posting. |
| **Time limits** | Each food category has a maximum number of hours from cooking to pickup at room temperature, editable by admins. `safe_until` = cooked time + category hours, and a listing is refused outside the safe hours. |
| **Donation checks** | Pickup deadline is after the cooked time and not after `safe_until`. Remaining portions stay between 0 and the total. These are enforced in `clean()` and as database checks. |
| **Alcohol** | Strictly prohibited. Bars may donate food items only. |
| **Matching** | Distance is calculated from latitude and longitude. A listing reaches verified receivers within 3 km for the first 15 minutes, 5 km until 30 minutes, then 10 km. Event donations reach 10 km at once. |
| **Claims** | Claims run in one transaction with a row lock on the donation: portions up to what is left, a full claim only when split is off, within the receiver's daily capacity, and one claim per receiver per donation. |
| **Expiry** | Food past its deadline or safe time can never be claimed, even if the scheduled command has not run yet (every list and the claim itself check the time). |
| **Privacy** | Receivers see only area, pincode and distance (to 0.5 km) until a claim is confirmed. Map markers sit at an approximate spot (rounded to about 1 km). |
| **Prep suggestion** | Average of the same weekday over the last 4 weeks with sales, rounded up; closed days skipped; no sales means no suggestion. |
| **Purchase list** | Needed minus available stock, never below 0, with g/kg and ml/l converted. Converting g to ml or pcs to g is refused. |
| **Waste logging** | Every discarded item is recorded with quantity and a reason: `expired`, `over_cooked`, `spilled`, or `returned`. |
| **Impact** | Meals saved = portions delivered. Kg rescued = portions x kg per portion (a setting, default 0.4). |
| **Lockout** | 5 wrong passwords (or wrong email codes) in 15 minutes lock that email for 15 minutes; the page says until when. |

## Users and Roles

| Role | Responsibilities |
|---|---|
| **Food business** (restaurant, bar, dhaba, cafe, bakery, hotel, cloud kitchen, stall) | Manages kitchen stock and prep via MealMind; posts daily surplus food. |
| **Event donor** (wedding host, caterer, banquet hall, party organizer) | Posts one-time, high-volume surplus food from events. |
| **Receiver** (NGO, shelter, orphanage, child-care home, community kitchen) | Receives alerts and claims full or partial food listings. |
| **Volunteer** | Coordinates pickup and delivery between donors and receivers. |
| **Admin** | Reviews verification documents, approves accounts, configures safety limits, and resolves complaints. |

> [!NOTE]
> A single user account can hold multiple roles (for example, a hotel operating as both a daily food business and an event donor). Users with more than one role switch between their dashboards from the navbar.

## Features

<table>
<tr>
<td width="50%" valign="top">

**Account & Access**
- One signup page (name, email, phone, password, roles, consent); business and receiver roles also fill in their organization
- Email as login, 6-digit email code (hashed, expires in 10 minutes, 5 tries, resend after 60 seconds)
- Document upload (PDF, JPG, PNG, 5 MB max), visible only to the owner and admins
- Admin approval queue; approve or reject with a reason, both emailed
- Role-based access with a `role_required` decorator and `RoleRequiredMixin`
- Password reset with single-use, expiring links
- Profile editing, account deletion request, privacy page
- Admin user search, suspend and reactivate with a reason

**MealMind**
- Ingredient list with category, default unit and shelf life (loaded from CSV)
- Dishes and recipes per kitchen, with CSV upload
- Stock tracking with expiry colours (amber within 2 days, red when expired) and a stock history
- Daily sales entry, sales history table and 8-week chart
- Prep suggestions, ingredient needs and purchase lists (1 to 7 days), with print and share
- Cooking a prep plan takes ingredients off stock, earliest expiry first
- "Use it or donate it" and end-of-day check with one-tap donation
- Waste log, 30-day waste report and waste hints on the dashboard
- Kitchen dashboard cards: expiring soon, today's prep, purchase list, waste this week
- CSV downloads for stock, waste, sales history and purchase lists

</td>
<td width="50%" valign="top">

**Surplus Food Connector**
- Surplus food posting with item lines, category, veg/non-veg, portions, cooked time, pickup deadline, address, map pin, split option and optional photo
- Event donation mode (split on by default, 10 km at once)
- Donor list with status, portions and time left; edit, cancel and "post again"
- Distance-based matching on latitude and longitude with expanding radius
- Nearby food list and Leaflet map for receivers, with veg and category filters
- Full and partial claims, daily capacity, no-show marking
- Volunteer pickups, handover codes and a status timeline page
- Ratings between donor and receiver after completion
- Complaints with an admin queue
- Impact numbers per organization, per volunteer and for the platform

**Platform & Operations**
- Notifications: in-app bell with unread count and email, with per-type email on/off
- Three scheduled commands: `expire_stock`, `expire_donations`, `send_food_alerts`
- Audit log of approvals, rejections, suspensions, status changes and category edits
- Admin dashboard counts, reports and CSV download
- Help pages and a `/health/` check
- Times shown in Asia/Kolkata (e.g., "21 Dec 2026, 4:30 pm"), with "in 2 hours" and "15 min ago" helpers

</td>
</tr>
</table>

### Donation Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Posted
    Posted --> Claimed: Receiver claims
    Posted --> Expired: Deadline passes
    Posted --> Cancelled: Donor cancels
    Claimed --> PickedUp: Pickup confirmed
    Claimed --> Cancelled: Donor cancels
    PickedUp --> Completed: Receiver confirms
    Completed --> [*]
    Expired --> [*]
    Cancelled --> [*]
```

Any other status move is refused. A claim itself is `accepted`, `cancelled` or `no_show`, and each claim has one pickup record.

## Pages

| Group | Views |
|---|---|
| **Public** | Home (what FoodLoop does, 3 steps, impact numbers), Privacy, Help, Food safety help |
| **Account** | Signup, Email code, Login, Forgot password, Upload documents, Waiting for approval, Profile & settings, Notifications |
| **Food business (MealMind)** | Dashboard, Dishes & recipes, Stock, Expiring soon, Sales entry, Sales history, Today's prep, Purchase list, End-of-day check, Waste log, Waste report |
| **Donor** | Post food form, Event donation, My donations, Donation detail with claims, Impact report |
| **Receiver (NGO / Shelter)** | Dashboard, Nearby food (list and map), Food detail, Claim, My claims, Organization settings |
| **Volunteer** | Dashboard, Pickup tasks, Pickup confirmation, Profile |
| **Admin** | Dashboard, Approvals, Users, Food categories & safe hours, Complaints, Audit log, Reports |
| **Shared** | Status timeline, Ratings, Role switch |

Wireframes for each group are in `docs/wireframes/`.

### Key URLs

| URL | Purpose |
|---|---|
| `/` | Public home page |
| `/privacy/` | Privacy page |
| `/help/`, `/help/kitchen/`, `/help/planner/`, `/help/food-safety/` | Help pages |
| `/manage/approvals/` | Admin approval queue |
| `/admin/` | Django admin |
| `/health/` | Returns ok when the database answers |

## System Architecture

```
Browser:  Bootstrap 5 pages (360 px first) | Leaflet maps | Chart.js charts
                          |  HTTPS (server-rendered Django templates)
              Django 5.2 project "config"
   accounts | kitchen | planner | donations | claims | core
                          |
                    PostgreSQL

   External: OpenStreetMap tiles, Email (SMTP; console in dev),
             Uploads (local disk or Cloudinary, chosen at deploy)
   Scheduled commands (cron / Task Scheduler):
             expire_stock, expire_donations, send_food_alerts
```

| App | Responsibility |
|---|---|
| `accounts` | Users, roles, organizations, email codes, documents, volunteer profiles, signup, login, approvals, profile |
| `kitchen` | Ingredients, dishes, recipe lines, stock, waste log |
| `planner` | Sales entries, closed days, prep suggestion and plans, ingredient needs, purchase lists, end-of-day check |
| `donations` | Food categories, donations and items, events, status moves |
| `claims` | Radius matching, claims, pickups, volunteer tasks, alerts, ratings |
| `core` | Unit conversion, distance helpers, notifications, audit log, shared template filters |

Matching uses plain `latitude` and `longitude` columns. Receivers are first narrowed with a bounding box, then the exact distance is calculated with the Haversine formula (`core/geo.py`). Quantities are converted with `core/units.py` (g/kg and ml/l).

## Database Design

**Engine:** PostgreSQL, accessed through the Django ORM. Schema changes use Django migrations. The full model list per app, with a Mermaid ER diagram for each, is in `Schema.md`.

| Module | Models |
|---|---|
| **Accounts** | `User`, `UserRole`, `Organization`, `Document`, `VolunteerProfile`, email code |
| **MealMind** | `Ingredient`, `MenuItem`, `RecipeLine`, `StockItem`, `SalesEntry`, closed days, `PrepPlan`, `PurchaseList` with lines, `WasteLog` |
| **Donations & Claims** | `FoodCategory`, `Donation`, `DonationItem`, `Event`, `Claim`, `Pickup`, ratings, `AlertSent` |
| **System** | `Notification`, `AuditLog`, complaints |

**Key Relationships**
- One organization owns multiple users, stock items, dishes, and donations.
- A dish maps to many ingredients through `RecipeLine`, which drives prep needs and purchase lists.
- One donation contains multiple donation items and supports multiple claims (for split portions); each claim has exactly one pickup.
- A donation can link to the stock item it came from.
- Event donations reference an `Event` storing event type, guest count, and end time.

**Design Choices**
- Integer primary keys (Django default)
- `accounts.User` extends `AbstractUser`, with email as the login; `AUTH_USER_MODEL` is set before the first migration
- Location stored as `latitude` and `longitude` decimals; no spatial extension
- Status fields use Django choices; rules are checked in `clean()` and as database constraints
- Unique pairs where needed (e.g., one recipe line per dish and ingredient, one sales entry per organization, dish and date, one claim per receiver per donation)
- Row locks (`select_for_update()` inside a transaction) on claims so claimed portions never exceed remaining portions
- All timestamps stored in UTC and shown in Asia/Kolkata
- Personal data is removed on account deletion while donations remain as "deleted user"

<details>
<summary><b>Example model: User</b></summary>

| Field | Notes |
|---|---|
| `email` | Login, unique |
| `phone` | Unique |
| `password` | Hashed by Django |
| `is_email_verified` | Boolean |
| `status` | `pending` / `active` / `rejected` / `suspended` |
| `consent_at` | Timestamp of consent at signup |
| `organization` | Optional link to the user's organization |

</details>

<details>
<summary><b>Example model: Organization</b></summary>

| Field | Notes |
|---|---|
| `name` | Text |
| `type` | `restaurant` / `bar` / `dhaba` / `cafe` / `bakery` / `hotel` / `cloud_kitchen` / `stall` / `caterer` / `event_host` / `ngo` / `shelter` / `orphanage` / `community_kitchen` |
| `license_no` | Locked after approval |
| `address`, `area`, `pincode` | Pincode must be 6 digits |
| `latitude`, `longitude` | Decimals, set with the map pin picker |
| `accepts_food` | Receivers turn food acceptance on or off |
| `daily_capacity` | Portions per day |
| `status` | `pending` / `active` / `rejected` |

</details>

<details>
<summary><b>Example model: Donation</b></summary>

| Field | Notes |
|---|---|
| Donor organization, optional event, optional source stock item | Links |
| Food category, veg flag, title | What is being offered |
| `total_portions`, `remaining_portions` | Remaining stays between 0 and total |
| `cooked_at`, `safe_until`, `pickup_deadline` | Deadline after cooked time and not after `safe_until` |
| Address, area, pincode, `latitude`, `longitude` | Exact address shown only after a claim |
| `allow_split` | Split claims on or off |
| Photo | Optional, JPG or PNG, 3 MB max, resized to 1200 px wide |
| `status` | `posted` / `claimed` / `picked_up` / `completed` / `expired` / `cancelled` |

</details>

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python, Django 5.2 (LTS), Django ORM, built-in authentication, migrations |
| **Frontend** | Django templates, Bootstrap 5, JavaScript, Chart.js for charts |
| **Database** | PostgreSQL |
| **Location & Maps** | Latitude and longitude columns, Haversine distance, Leaflet with OpenStreetMap tiles |
| **Images** | Pillow (photo resizing) |
| **Notifications** | Email (SMTP; console in development) and in-app |
| **Scheduled tasks** | Django management commands run by cron or Windows Task Scheduler |
| **Code quality** | Ruff (lint and format, line length 120), pre-commit |
| **Testing** | Django test runner, coverage, Locust |
| **CI/CD** | GitHub Actions (ruff and tests on every PR and on `main`, with a PostgreSQL service) |
| **Production** | Gunicorn, WhiteNoise, a free PostgreSQL host (see `docs/deploy.md`) |
| **Design** | Figma or paper wireframes |

## Project Structure

```
Food-Loop/
├── manage.py
├── config/                  # Project: settings/ (base.py, dev.py, prod.py), urls, wsgi
├── accounts/                # Users, roles, organizations, verification, approvals
├── kitchen/                 # Ingredients, dishes, recipes, stock, waste log
├── planner/                 # Sales, prep suggestion, needs, purchase list, end-of-day
├── donations/               # Food categories, donations, events, status moves
├── claims/                  # Matching, claims, pickups, alerts, ratings
├── core/                    # units.py, geo.py, notifications, audit log, helpers
├── templates/               # base.html, includes/form.html, app templates
├── static/                  # css/site.css, JavaScript, logo, favicon
├── tests/                   # factories.py and shared test helpers
├── docs/                    # Wireframes, research, data, guides, plans
├── .github/                 # CI workflow and pull request template
├── pyproject.toml           # Ruff rules
├── .pre-commit-config.yaml
├── requirements.txt         # Pinned
├── .env.example
├── CONTRIBUTING.md
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Git

On Windows, follow `docs/setup_windows.md`.

### 1. Clone the repository

```bash
git clone https://github.com/bhumikagowda944/Food-Loop.git
cd Food-Loop
```

### 2. Create the database

```bash
createdb foodloop
```

### 3. Set up the virtual environment and install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env            # Windows: copy .env.example .env
```

Edit `.env` with your `SECRET_KEY` and database settings (see [Environment Variables](#environment-variables)).

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create an admin user

```bash
python manage.py createsuperuser
```

### 7. Load starter data (optional)

```bash
python manage.py load_ingredients     # ingredient list from docs/data/ingredients.csv
python manage.py demo_data            # demo kitchens, NGOs, volunteers, sales and donations
```

### 8. Install the pre-commit hooks

```bash
pip install -r requirements-dev.txt
pre-commit install
```

From now on every commit runs ruff first. See [CONTRIBUTING.md](CONTRIBUTING.md).

### 9. Run the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the app and `http://127.0.0.1:8000/admin/` for the Django admin. In development, emails (email codes, password resets) are printed in the console.

### Scheduled commands

Three management commands keep data current. Run them by hand, or schedule them (see `docs/jobs.md` for cron and Windows Task Scheduler):

| Command | What it does | How often |
|---|---|---|
| `expire_stock` | Marks stock past its expiry as expired and sends one notification per kitchen | Daily |
| `expire_donations` | Marks food past its deadline or safe time as expired | Every few minutes |
| `send_food_alerts` | Sends each receiver one email and one in-app alert when a listing comes inside their radius, never twice | Every 5 minutes |

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key (production refuses to start without it) |
| `DEBUG` | `True` for development only |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Production host settings |
| Database settings | PostgreSQL connection values, as listed in `.env.example` |
| Email settings | SMTP host, user and password for outbound mail |
| Cloudinary settings | Only if Cloudinary is chosen for uploads |

> [!WARNING]
> Never commit secrets or `.env` files to version control. `.env.example` is committed as a template and `.env` is listed in `.gitignore`.

## Team and Responsibilities

| Role | Members | Scope |
|---|---|---|
| **Project Lead & Business Analyst** | 1 | Requirements, stakeholder interviews, user stories, sprint coordination |
| **UI/UX & Frontend** | 2 | Wireframes, Django templates, Bootstrap 5 responsive UI, design system |
| **Backend** | 2 | Django models, views, authentication, MealMind and Connector logic |
| **Database & DevOps** | 1 | Schema, migrations, CI, deployment, backups |
| **Matching, Maps & Notifications** | 1 | Radius matching, Leaflet maps, alerts, scheduled commands |
| **Data & Reporting** | 1 | Ingredient and dish data, demo data, impact dashboard and reports |
| **QA, Documentation & Presentation** | 2 | Test suites, bug bash, technical docs, final demo |

## Roadmap

The project is delivered in 7 sprints.

| Sprint | Deliverables |
|---|---|
| **1. Foundation** | Repository rules (branches, PR template, CI, ruff, pre-commit), `config` project with the six apps, `User`, roles and `Organization`, base template and design, wireframes, interviews, user stories, ingredient and dish data, planner rules, food safety research, unit and distance helpers, test factories |
| **2. Accounts & Access** | Signup, email code, documents, approval queue, role checks, dashboards and role switch, privacy page, lockout, reset links, profile, notifications and emails |
| **3. Kitchen** | Ingredient loader, dishes and recipes, CSV upload, stock with expiry, expiry command, waste log, kitchen dashboard |
| **4. Planner** | Sales entry and history, weekday-average suggestion, prep plans, ingredient needs, purchase lists, end-of-day check, charts |
| **5. Donations** | Food categories, donation and items, events, post-food form, photos, status moves, cancel and repost, expiry command |
| **6. Claims & Pickups** | Radius matching, nearby list and map, claims with row locks, pickups and volunteer tasks, alerts, ratings, complaints, impact numbers, audit log |
| **7. Release** | Production settings, deployment, email and uploads, scheduled jobs, accessibility, load test, security check, bug bash, guides, demo and recording |

### MVP

- Role-based signup with email code, documents and admin approval
- Dishes, recipes, stock with expiry alerts and one-tap donation
- Sales logging, weekday-average prep suggestions, ingredient needs and purchase list
- End-of-day check and waste log
- Donation posting with food safety checks, photos and event mode
- Latitude/longitude radius matching with email and in-app alerts
- Full and partial claims, pickups with handover codes, status timeline
- Leaflet map of nearby food
- Ratings, complaints, audit log
- Core impact numbers and admin reports

### Later

- Caterer event planner (guest-count ingredient scaling)
- Nutritional breakdown of dishes
- Progressive Web App (PWA) support
- Volunteer route optimization

The final MVP and Later split follows `docs/user_stories.md` and is tracked in `docs/next.md`.

## Testing

- **Unit tests:** Unit conversion for every pair, Haversine distance with known values, radius steps, every donation rule, every status move, prep suggestion and purchase list examples from `docs/planner_rules.md`
- **View tests:** Every page checked logged out, as the wrong role, as another organization, and on the happy path
- **Access sweep:** One test walks every URL as a user of organization A pointed at organization B's ids and expects 403 or 404; new URLs with an id fail until listed
- **Concurrency tests:** A `TransactionTestCase` with two threads on PostgreSQL confirms only one claim wins and portions never go below 0
- **Time-based tests:** Alerts, reminders and expiry use fixed times
- **Coverage:** `kitchen`, `planner` and `claims` at 80% or more
- **Query counts:** Stock, sales, nearby food and my donations stay under 15 queries each (`assertNumQueries`)
- **Usability and accessibility:** Labels on every input, alt text, AA colour contrast, keyboard-only main flows, pages checked at 360 px wide
- **Security checks:** `manage.py check --deploy` clean, private file downloads, lockout, CSRF
- **Load tests:** 50 users on nearby food and dashboards with Locust (`docs/load_test.md`)
- **Bug bash:** Each app is used as a real user on the live site for 2 days, using the plans in `docs/test_plans/`

```bash
python manage.py test
ruff check .
ruff format --check .
```

## Risks and Safety

| Risk | Mitigation |
|---|---|
| **Food safety and liability** | Category hour limits checked against sources (`docs/research/food_safety.md`), untouched-food policy, verified organizations only, explicit terms and disclaimers |
| **Cold-start supply/demand** | Pre-onboard 3–5 restaurants, 1 caterer, and 3 NGOs alongside realistic demo data |
| **Large event pickup bottlenecks** | Split-claim support, multiple volunteers, immediate 10 km alert |
| **Low daily kitchen logging** | MealMind only works if owners log sales and stock. Keep entry to a few taps (+5/-5 buttons, "same as yesterday") and tie the end-of-day check to one-tap donation. |
| **Scope creep** | Deliver MVP workflows first; keep secondary features on the Later list |
| **Integration conflicts** | One task per PR, review by a teammate, shared test factories |
| **Address privacy** | Exact addresses, coordinates and handover codes are hidden until a claim; map markers are rounded to about 1 km |
| **Fraudulent accounts** | Mandatory document upload, admin review, ratings, complaints, and audit logs |
| **Private files** | Documents open only for the owner and admins; other users get a 404 |

### Privacy and Regulatory Compliance

- **Data consent:** Capture explicit consent at signup (`consent_at`), minimize collected personal data, and support account deletion in alignment with India's Digital Personal Data Protection (DPDP) Act, 2023. The `/privacy/` page explains what is stored, why, who sees it and how to delete the account.
- **Food recovery compliance:** Align workflows with FSSAI food recovery and redistribution guidelines, reviewed with legal counsel or partner NGOs prior to public launch.
- **Terms of Use:** Publish clear terms defining donor accountability for food handling and storage.

> [!IMPORTANT]
> **Disclaimer:** FoodLoop facilitates coordination between food donors and receivers and cannot verify food quality or safety through software. Donors remain solely responsible for the safety of posted food, and receivers should inspect all items upon pickup.

## Documentation

| Where | What |
|---|---|
| `Schema.md` | Django models per app with Mermaid ER diagrams |
| `docs/user_stories.md` | Stories per role, marked MVP or Later |
| `docs/wireframes/` | Mobile-first wireframes for accounts, claims, donations, kitchen and planner |
| `docs/design.md` | Logo, colours (AA contrast checked) and fonts |
| `docs/planner_rules.md` | Prep suggestion and purchase list rules with worked examples |
| `docs/research/` | Interview notes (kitchen, planner, events, receivers) and food safety sources |
| `docs/data/` | `ingredients.csv`, `dishes.csv`, sample menus, real sales sample |
| `docs/jobs.md` | Running the scheduled commands |
| `docs/security.md` | Deployment security checklist |
| `docs/deploy.md` | Hosting choice, production settings, email, uploads |
| `docs/backup.md` | Backup and restore steps |
| `docs/load_test.md` | Locust results |
| `docs/setup_windows.md` | Windows setup guide |
| `docs/guide/` | User guides for admin, kitchen, planner, donor, receiver and volunteer |
| `docs/code/` | Code notes per app |
| `docs/test_plans/` | Bug bash test plans |
| `docs/next.md` | Open bugs, Later items and ideas |

## Contributing

Contributions follow a branch-and-review workflow (full details in `CONTRIBUTING.md`):

1. Sync with `main` and create a branch named `FL-xxx-short-name`:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b FL-123-short-name
   ```
2. Work on one task per branch, inside your assigned app or docs folder.
3. Install the hooks once with `pre-commit install`. Ruff and ruff format run before each commit.
4. Run `python manage.py test` and `ruff check .` locally, and make sure no `.env` files or credentials are staged.
5. Start each commit message with the task ID (e.g., `FL-123 Add split-claim row locking`).
6. Open a Pull Request using the template: task ID, what changed, how to test, screenshots.
7. A teammate reviews. `main` needs a pull request with 1 approval and a passing CI run (ruff and tests). Never push to `main` or force push.

## License

This project is licensed under the **MIT License**. See the `LICENSE` file in the repository root for full terms (to be included prior to public release).
