# FoodLoop

**Plan smart. Waste less. Share more.**

FoodLoop is a full-stack web platform designed to reduce food waste across the food service lifecycle—from kitchen planning to surplus redistribution. It combines two integrated modules:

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
17. [Contributing](#contributing)
18. [License](#license)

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
    A[Register] --> B[Email OTP]
    B --> C["Upload documents<br/>(license / NGO registration / ID)"]
    C --> D[Pending]
    D --> E{Admin review}
    E -->|Approved| F[Active]
    E -->|Rejected| G[Notified]
    F --> H[Role-based dashboard]
    H --> I[Primary workflow]
```

### Donation Flow (Surplus Food Connector)

```mermaid
flowchart TD
    A[Donor posts surplus food] --> B{Safety window valid?}
    B -->|No| X[Listing rejected]
    B -->|Yes| C["Nearby verified receivers notified<br/>3 km -> 5 km -> 10 km"]
    C --> D{Claimed before deadline?}
    D -->|No| E[Expired, donor notified]
    D -->|Yes| F[Receiver claims full or partial portions]
    F --> G[Exact pickup address revealed]
    G --> H[Volunteer or receiver picks up]
    H --> I[Donor and receiver confirm delivery]
    I --> J[Completed, impact metrics updated]
```

The donor may cancel a listing prior to pickup; the assigned receiver is notified and the status transitions to **Cancelled**.

### Planner Flow (MealMind)

```mermaid
flowchart TD
    A["Configure menu items and ingredients<br/>(one-time setup)"] --> B[Log stock with expiry dates and daily sales]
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
| 1 | **Menu and recipe setup** | The business adds its dishes (e.g., "Dal Rice plate") and, for each dish, lists the ingredients and quantity used per portion (e.g., 80 g dal, 100 g rice). This mapping drives everything else in MealMind. |
| 2 | **Kitchen inventory** | Each ingredient in stock is recorded with quantity, unit, purchase date, and expiry date. Stock decreases as ingredients are used and increases when new items are bought. An "expiring soon" list (e.g., items expiring in 2 days) is always visible. |
| 3 | **Daily sales logging** | At the end of each day or shift, the owner enters the portions sold per dish. This builds the sales history used by the planner. |
| 4 | **Prep quantity suggestion** | Before the day starts, the app suggests how many portions of each dish to prepare. **MVP:** average of the same weekday over recent weeks (e.g., last 4 Mondays sold 40, 45, 38, and 42 plates, so the suggestion is about 41). **Phase 2:** ML forecast that also considers festivals, weather, and holidays. |
| 5 | **Automatic purchase list** | Using the prep suggestion and the ingredient mapping, the app computes the ingredients needed. Formula: `purchase list = ingredients required - ingredients already in stock`. The result is a ready shopping list so the kitchen does not over-buy. |
| 6 | **Expiry alerts and "Use it or donate it"** | When an ingredient nears expiry, the owner is alerted and can either use it in the next day's prep or donate it with one tap. The donation is created automatically with the item's details pre-filled. |
| 7 | **End-of-day check** | At closing, the app asks "How much food is left?" Untouched, safely stored food converts to a donation listing in one tap and enters the Surplus Food Connector for matching with nearby NGOs. |
| 8 | **Food waste log** | Anything discarded is recorded with item, quantity, and reason (`expired`, `over-cooked`, `spilled`, `returned`). Over time this shows where the kitchen wastes the most. |

*Phase 2 additions:* caterer event planner (enter guest count, ingredient quantities scale automatically), nutrition summary for dishes, and ML demand forecasting to replace simple averages.

### How MealMind Connects to the Donation Side

MealMind prevents waste and the Connector rescues what still remains. The link is the field `donations.source_inventory_item_id`.

| Trigger in MealMind | What happens |
|---|---|
| **Ingredient nearing expiry** | "Use it or donate it" prompt, then a donation if chosen |
| **Leftover food at closing** | End-of-day check, then a donation listing |

### Example Scenarios

- **Daily food business (with MealMind):** A dhaba sells about 40 plates of dal-rice on Mondays. The app suggests preparing 41 plates, calculates the dal and rice needed, subtracts what is already in stock, and produces a shopping list. At 10:30 PM, 8 plates are left untouched. The owner taps "Donate", and the Connector alerts nearby kitchens.
- **Daily food business (surplus):** A dhaba has 30 plates of dal and rice remaining at 10:30 PM. The owner posts the listing, a verified community kitchen 2 km away receives an alert and claims it, a volunteer completes pickup, and the dhaba's impact dashboard records 30 meals saved.
- **Large event:** A caterer posts 150 untouched plates ahead of a wedding's conclusion. Verified receivers within 10 km are alerted simultaneously; three NGOs claim 50 plates each, and volunteers coordinate pickup from the venue.

### Business Rules

| Area | Policy |
|---|---|
| **Food safety** | Only untouched food in clean, covered containers is permitted. Food served onto individual plates or open guest buffet trays is prohibited. |
| **Time limits** | Each food category enforces a maximum hours-since-cooked threshold (e.g., ~4 hours for cooked rice and curry), configurable by admins. |
| **Alcohol** | Strictly prohibited. Bars may donate food items only. |
| **Matching** | Alerts reach verified receivers within 3 km first, expanding to 5 km after 15 minutes without a claim, and then 10 km. Event donations alert all receivers within 10 km immediately. |
| **Claims** | Listings track total and remaining portions. Donors can enable split claims (enabled by default for events). Database row locks prevent double-claiming the same portions. |
| **Privacy** | Receivers see only an approximate area until a claim is confirmed. |
| **Prep suggestion** | MVP uses rolling weekday sales averages from recent weeks; Phase 2 introduces ML forecasting factoring in festivals, weather, and holidays. |
| **Purchase list** | Required ingredients (from prep suggestion and recipe mapping) minus current stock; never negative. |
| **Waste logging** | Every discarded item is recorded with quantity and a reason: `expired`, `over-cooked`, `spilled`, or `returned`. |

## Users and Roles

| Role | Responsibilities |
|---|---|
| **Food business** (restaurant, bar, dhaba, cafe, bakery, hotel, cloud kitchen, stall) | Manages kitchen stock and prep via MealMind; posts daily surplus food. |
| **Event donor** (wedding host, caterer, banquet hall, party organizer) | Posts one-time, high-volume surplus food from events. |
| **Receiver** (NGO, shelter, orphanage, child-care home, community kitchen) | Receives alerts and claims full or partial food listings. |
| **Volunteer** | Coordinates pickup and delivery between donors and receivers. |
| **Admin** | Reviews verification documents, approves accounts, configures safety limits, and resolves complaints. |

> [!NOTE]
> A single user account can hold multiple roles (for example, a hotel operating as both a daily food business and an event donor).

## Features

<table>
<tr>
<td width="50%" valign="top">

**Account & Access**
- Registration with email OTP verification
- Login, password recovery, and role-based access control
- Multi-role user support
- Admin verification workflow for donors, receivers, and volunteers

**MealMind**
- Menu and recipe configuration with per-dish ingredient mapping (quantity per portion)
- Kitchen inventory tracking with quantity, unit, purchase date, and expiry date
- "Expiring soon" list and expiry alerts
- Daily sales logging and history
- Prep quantity suggestions from same-weekday averages over recent weeks
- Automated purchase list generation (required minus in-stock)
- "Use it or donate it" expiry recommendations with one-tap donation
- End-of-day leftover check with one-tap donation conversion
- Food waste log (item, quantity, reason: `expired`, `over-cooked`, `spilled`, `returned`)
- Minimal-tap data entry to keep daily logging easy
- *Phase 2:* ML demand forecasting (festivals, weather, holidays), caterer event planner (ingredient scaling by guest count), and nutrition summary

</td>
<td width="50%" valign="top">

**Surplus Food Connector**
- Surplus food posting (category, veg/non-veg, portion count, cooked timestamp, pickup deadline, location, photo)
- Event donation mode (large-volume, split-claim enabled)
- Automated distance-based matching with expanding search radius
- Full and partial claim management, pickup assignment, and multi-volunteer coordination
- Status tracking: `Posted` -> `Claimed` -> `Picked Up` -> `Completed` / `Expired` / `Cancelled`
- Automated food safety window validation and expiry enforcement
- Ratings, feedback, and complaint reporting
- Impact dashboard (meals saved, kg rescued)

**Platform & Operations**
- Notifications (email and in-app in MVP; SMS and push in Phase 2)
- Interactive map views and geospatial matching
- Administrative audit logs and reporting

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

## Pages

| Group | Views |
|---|---|
| **Account** | Registration, OTP verification, Login, Forgot password, Role profile, Document upload, Pending approval, Profile & settings, Notifications |
| **Food business (MealMind)** | Dashboard, Menu & recipes, Kitchen inventory, Sales entry, Prep suggestion, Purchase list, Expiry alerts, End-of-day check, Waste log |
| **Donor (Connector)** | Post food form, Event donation, My donations, Impact report |
| **Receiver (NGO / Shelter)** | Dashboard, Nearby food list, Claim details, My claims, Capacity settings |
| **Volunteer** | Dashboard, Assigned pickup tasks, Pickup & delivery confirmation |
| **Admin** | Dashboard, User approvals, User directory, Food category & safety limit settings, Complaints, Reports |
| **Shared** | Donation status tracker, Feedback & ratings, Help & contact |

## System Architecture

```
Client layer:  React web app (mobile-first) | Admin console
                          |  HTTPS (REST APIs, JSON)
                       Nginx (reverse proxy)
                          |
              Application server (FastAPI)
   Auth | MealMind (Inventory, Planner) | Connector (Donation, Matching, Impact) | ML module
        |                      |
   PostgreSQL (+ PostGIS)   Redis (cache + broker)
                               |
                     Celery workers + Celery beat
              (matching waves, expiry timers, alerts)
                          |
   External: OpenStreetMap, Email (SMTP), Object storage (S3 / Cloudinary)
   Phase 2:  SMS (Twilio), Push (Firebase)
```

The ML forecasting module is packaged within the FastAPI application and can be extracted into an independent service if scaling requires it.

### API Overview

| Domain | Representative Endpoints |
|---|---|
| **Auth** | `POST /auth/register`, `/auth/verify-otp`, `/auth/login`, `/auth/forgot-password` |
| **Admin** | `GET /admin/pending`, `POST /admin/approve/{id}`, `/admin/reject/{id}` |
| **MealMind** | `GET/POST /inventory`, `GET /inventory/expiring`, `GET/POST /menu`, `POST /sales`, `GET /prep-suggestion`, `GET /purchase-list`, `POST /end-of-day` |
| **Connector** | `POST /donations`, `GET /donations/nearby`, `POST /donations/{id}/claim`, `POST /donations/{id}/cancel` |
| **Pickups** | `GET /pickups/mine`, `POST /pickups/{id}/pickup`, `/deliver`, `/confirm` |
| **Impact & System** | `GET /impact/me`, `GET /impact/platform`, `POST /ratings`, `POST /complaints`, `GET /notifications` |

### MealMind Endpoints in Detail

| Endpoint | Purpose |
|---|---|
| `GET/POST /inventory` | View or add stock |
| `GET /inventory/expiring` | Items close to expiry |
| `GET/POST /menu` | View or add dishes |
| `POST /sales` | Log daily sales |
| `GET /prep-suggestion` | Get today's prep quantities |
| `GET /purchase-list` | Get the shopping list |
| `POST /end-of-day` | Submit leftovers and create donations |

## Database Design

**Engine:** PostgreSQL with the PostGIS extension for geospatial queries (e.g., locating verified receivers within 3 km, 5 km, and 10 km).

| Module | Tables |
|---|---|
| **Users** | `users`, `user_roles`, `organizations`, `volunteer_profiles`, `documents`, `otp_codes` |
| **MealMind** | `menu_items`, `ingredients`, `menu_item_ingredients`, `inventory_items`, `sales_history`, `prep_plans`, `purchase_lists`, `purchase_list_items`, `waste_logs` |
| **Donation** | `donations`, `donation_items`, `events`, `claims`, `pickups`, `ratings` |
| **System** | `notifications`, `device_tokens`, `complaints`, `impact_metrics`, `audit_logs`, `food_categories` |

### MealMind Data Usage

| Table | Stores |
|---|---|
| `menu_items` | Dishes |
| `ingredients` | Master ingredient list |
| `menu_item_ingredients` | Which ingredients a dish uses, and how much per portion |
| `inventory_items` | Current stock with quantity, unit, purchase date, and expiry date |
| `sales_history` | Portions sold per dish per day |
| `prep_plans` | Daily prep suggestions |
| `purchase_lists`, `purchase_list_items` | Generated shopping lists |
| `waste_logs` | What was thrown away, quantity, and why |

**Key Relationships**
- One organization owns multiple users, inventory items, menu items, and donations.
- One donation contains multiple donation items and supports multiple claims (for split portions), with each claim generating a pickup record.
- Expiring inventory items or end-of-day leftovers link directly to donations via `donations.source_inventory_item_id`.
- Event donations reference an `events` record storing event type, guest count, and scheduled end time.
- A menu item maps to many ingredients through `menu_item_ingredients`, which drives prep plans and purchase lists.

**Design Choices**
- UUID primary and foreign keys for referential integrity
- Enum or check-constrained status fields
- Geospatial coordinates stored as `GEOGRAPHY(Point, 4326)` with GiST indexes
- B-tree indexes on `expiry_date`, `status`, and `safe_until`
- Pessimistic row locks (`SELECT ... FOR UPDATE`) on claims to guarantee claimed portions never exceed remaining portions
- All timestamps persisted in UTC
- Soft deletion via `is_active` flags to preserve audit history

<details>
<summary><b>Example table: users</b></summary>

| Column | Type |
|---|---|
| `id` | `UUID` (primary key) |
| `name` | `VARCHAR` |
| `email` | `VARCHAR` (unique) |
| `phone` | `VARCHAR` (unique) |
| `password_hash` | `VARCHAR` |
| `is_verified` | `BOOLEAN` |
| `status` | `pending` / `active` / `rejected` |
| `consent_at` | `TIMESTAMP` |
| `created_at` | `TIMESTAMP` |

</details>

<details>
<summary><b>Example table: organizations</b></summary>

| Column | Type |
|---|---|
| `id` | `UUID` (primary key) |
| `name` | `VARCHAR` |
| `type` | `restaurant` / `bar` / `dhaba` / `cafe` / `bakery` / `hotel` / `cloud_kitchen` / `stall` / `caterer` / `event_host` / `ngo` / `shelter` / `orphanage` / `community_kitchen` |
| `license_no` | `VARCHAR` |
| `location` | `GEOGRAPHY(Point)` |
| `area`, `pincode` | `VARCHAR` |
| `status` | `pending` / `active` / `rejected` |

</details>

<details>
<summary><b>Example table: donations</b></summary>

| Column | Type |
|---|---|
| `id` | `UUID` (primary key) |
| `donor_org_id` | `UUID` |
| `event_id` | `UUID` (nullable) |
| `source_inventory_item_id` | `UUID` (nullable) |
| `food_type`, `is_veg` | `VARCHAR`, `BOOLEAN` |
| `total_portions`, `remaining_portions` | `INTEGER` |
| `cooked_at`, `safe_until`, `pickup_deadline` | `TIMESTAMP` |
| `allow_split` | `BOOLEAN` |
| `status` | `posted` / `claimed` / `picked_up` / `completed` / `expired` / `cancelled` |

</details>

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React, Tailwind CSS |
| **Backend** | Python, FastAPI, SQLAlchemy, Alembic |
| **Database & Cache** | PostgreSQL + PostGIS, Redis |
| **Background Jobs** | Celery, Celery Beat |
| **Mapping** | OpenStreetMap, Leaflet |
| **Notifications** | SMTP & in-app (MVP); Firebase Cloud Messaging & Twilio (Phase 2) |
| **ML (Phase 2)** | Pandas, scikit-learn |
| **Visualization** | Plotly or Recharts |
| **Design** | Figma |
| **Testing** | Pytest, Postman, Locust |
| **Infrastructure** | Docker, Nginx, AWS EC2 / Render |
| **CI/CD** | GitHub Actions |

## Project Structure

```
Food-Loop/
├── backend/
│   └── app/
│       ├── auth/            # Authentication, OTP, role management
│       ├── mealmind/        # Inventory, menu, prep planner, purchase lists, waste log
│       ├── connector/       # Donations, matching, claims, pickups, impact
│       └── ml/              # Demand & surplus prediction (Phase 2)
├── frontend/                # React client application
├── database/                # Schema definitions, migrations, seed data
├── docs/                    # SRS, architecture diagrams, user documentation
├── docker-compose.yml
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ with PostGIS
- Redis
- Docker (optional)

### 1. Clone the repository

```bash
git clone https://github.com/bhumikagowda944/Food-Loop.git
cd Food-Loop
```

### 2. Set up the database

```bash
createdb foodloop
psql -d foodloop -c "CREATE EXTENSION IF NOT EXISTS postgis;"
psql -d foodloop -f database/schema.sql
```

### 3. Run the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env         # Configure environment variables
uvicorn app.main:app --reload
```

Interactive API documentation is available at `http://localhost:8000/docs`.

### 4. Run background workers

```bash
celery -A app.worker worker --loglevel=info
celery -A app.worker beat --loglevel=info
```

### 5. Run the frontend

```bash
cd frontend
npm install
npm start
```

### 6. Run with Docker

```bash
docker-compose up --build
```

Services started: `nginx`, `backend`, `celery-worker`, `celery-beat`, `postgres`, `redis`, and `frontend`.

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `JWT_SECRET` | Signing key for authentication tokens |
| `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` | Outbound email configuration |
| `STORAGE_URL`, `STORAGE_KEY` | S3 or Cloudinary credentials for documents and photos |
| `TWILIO_SID`, `TWILIO_TOKEN` | SMS credentials (Phase 2) |
| `FIREBASE_KEY` | Push notification credentials (Phase 2) |

> [!WARNING]
> Never commit secrets or `.env` files to version control. Always use `.env.example` as a template and ensure `.env` is listed in `.gitignore`.

## Team and Responsibilities

| Role | Members | Scope |
|---|---|---|
| **Project Lead & Business Analyst** | 1 | Requirements, stakeholder interviews, user stories, sprint coordination |
| **UI/UX & Frontend** | 2 | Figma wireframes, React components, responsive UI |
| **Backend & APIs** | 2 | FastAPI services, authentication, MealMind and Connector APIs |
| **Database & DevOps** | 1 | Schema design, migrations, Docker, deployment, CI/CD pipelines |
| **Matching, Maps & Notifications** | 1 | Geospatial receiver matching, alert waves, expiry scheduling |
| **Data & ML** | 1 | Recipe/sales datasets, demand forecasting, analytics |
| **QA, Documentation & Presentation** | 2 | Test suites, defect tracking, technical docs, final demo |

## Roadmap

| Week | Deliverables |
|---|---|
| **1** | Stakeholder interviews (3 restaurants/dhabas, 3 caterers/event hosts, 3 NGOs, 3 volunteers), scope definition, database schema, wireframes, repository setup |
| **2** | Authentication, role-based access, admin approval workflow, database migrations, core APIs |
| **3** | Connector: donation posting, safety window validation, claim flow, expiry background jobs |
| **4** | Connector: PostGIS radius matching, notifications, event mode and split claims |
| **5** | MealMind: menu and recipe setup, kitchen inventory, expiry alerts, automated purchase lists |
| **6** | MealMind: sales logging, prep recommendations, end-of-day check, waste log, donation bridge, impact dashboard |
| **7** | Integration testing, security audit, pilot trials with partner kitchens and NGOs |
| **8** | Defect resolution, production deployment, documentation, final presentation |

### MVP Scope

Role-based registration with admin verification -> donation posting with safety checks -> proximity matching and alerts -> full/partial claims -> pickup tracking and auto-expiry -> menu and recipe setup, kitchen inventory with expiry alerts and one-tap donation -> sales logging and weekday-average prep suggestions -> automated purchase list -> end-of-day check -> waste log -> core impact dashboard.

### Phase 2

SMS and push notifications, ML-driven demand and surplus forecasting (festivals, weather, holidays), caterer event scaling planner (guest-count ingredient scaling), nutritional breakdown, Progressive Web App (PWA) support, and volunteer route optimization.

## Testing

- **Unit tests:** Safety window validation, matching radius expansion, partial claim math, purchase list calculation (required minus in-stock), prep recommendations (same-weekday averages), expiry list logic
- **API tests:** Automated Pytest suites and Postman collections
- **Concurrency tests:** Race-condition verification when multiple receivers claim final portions simultaneously
- **Integration tests:** End-to-end flows from end-of-day inventory checks through donation completion and auto-expiry; waste log entries for unusable leftovers
- **Usability testing:** Moderated walkthroughs with 5 representative users per role
- **Security tests:** Authentication enforcement, role isolation, SQL injection checks, OTP rate limiting
- **Load tests:** 100 concurrent simulated users via Locust

```bash
cd backend
pytest
```

## Risks and Safety

| Risk | Mitigation |
|---|---|
| **Food safety and liability** | Strict cooked-time thresholds, untouched-food policy, verified organizations only, explicit terms and disclaimers |
| **Cold-start supply/demand** | Pre-onboard 3–5 restaurants, 1 caterer, and 3 NGOs alongside realistic seed data |
| **Large event pickup bottlenecks** | Split-claim support, multi-volunteer assignment, immediate 10 km broadcast |
| **Low daily kitchen logging** | MealMind only works if owners log sales and stock. Keep entry to a few taps and tie the end-of-day check straight to one-tap donation. |
| **Scope creep** | Deliver core MVP workflows first; defer ML forecasting and secondary channels to Phase 2 |
| **Integration conflicts** | Lock API contracts early and run weekly integration demos |
| **Address privacy** | Mask exact donor street addresses until a claim is confirmed |
| **Fraudulent accounts** | Mandatory document upload, admin review, mutual ratings, complaints, and audit logs |

### Privacy and Regulatory Compliance

- **Data consent:** Capture explicit registration consent (`consent_at`), minimize collected personal data, and support account deletion requests in alignment with India's Digital Personal Data Protection (DPDP) Act, 2023.
- **Food recovery compliance:** Align workflows with FSSAI food recovery and redistribution guidelines, reviewed with legal counsel or partner NGOs prior to public launch.
- **Terms of Use:** Publish clear terms defining donor accountability for food handling and storage.

> [!IMPORTANT]
> **Disclaimer:** FoodLoop facilitates coordination between food donors and receivers and cannot verify food quality or safety through software. Donors remain solely responsible for the safety of posted food, and receivers should inspect all items upon pickup.

## Contributing

Contributions follow a structured branch-and-review workflow to keep module development isolated and conflict-free:

1. Sync with `main` and create a feature or module branch:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/<short-description>
   ```
2. Work within your assigned module directory (`backend/app/<module>`, `frontend/`, `database/`, or `docs/`) to minimize merge conflicts.
3. Verify changes locally (run `pytest` for backend updates and ensure no `.env` files, credentials, or temporary artifacts are staged).
4. Commit changes using clear, imperative commit messages (e.g., `Add split-claim row locking to donations endpoint`).
5. Push your branch and open a Pull Request against `main` with a summary of changes and testing performed.
6. Obtain at least **one peer review approval** before merging. Direct pushes to `main` are restricted.

## License

This project is licensed under the **MIT License**. See the `LICENSE` file in the repository root for full terms (to be included prior to public release).
