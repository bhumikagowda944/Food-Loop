<div align="center">

# 🌿 FoodLoop

**Plan smart. Waste less. Share more.**

A platform that closes the loop on food waste, from the kitchen to the people who need a meal.

🍳 **MealMind** (prevent waste) · 🤝 **Surplus Food Connector** (rescue waste)

</div>

FoodLoop is a web platform that reduces food waste in two ways: it helps restaurants, bars, dhabas, cafes, bakeries, hotels, cloud kitchens, and caterers plan stock and cooking quantity so less food is wasted, and it connects them (and event hosts such as weddings and parties) with NGOs, shelters, and orphanages so that leftover food reaches people who need it.

---

## 📑 Table of Contents

1. [Problem Statement](#-problem-statement)
2. [Solution Overview](#-solution-overview)
3. [How It Works](#-how-it-works)
4. [Users and Roles](#-users-and-roles)
5. [Features](#-features)
6. [Pages](#-pages)
7. [System Architecture](#-system-architecture)
8. [Database Design](#-database-design)
9. [Tech Stack](#-tech-stack)
10. [Project Structure](#-project-structure)
11. [Getting Started](#-getting-started)
12. [Environment Variables](#-environment-variables)
13. [Team and Responsibilities](#-team-and-responsibilities)
14. [Roadmap](#-roadmap)
15. [Testing](#-testing)
16. [Risks and Safety](#-risks-and-safety)
17. [Contributing](#-contributing)
18. [License](#-license)

---

## 🎯 Problem Statement

Food waste happens at every step, and nobody connects the dots.

| 🔥 The problem | What it looks like |
|---|---|
| **Over-cooking** | Kitchens cook more than they sell and throw away cooked food at the end of the day. |
| **Forgotten stock** | Ingredients expire in storage because nobody tracks stock closely. |
| **Event leftovers** | Weddings and parties leave behind large amounts of untouched food. |
| **No visibility for NGOs** | NGOs, shelters, and orphanages need food but have no quick way to know when and where it is available. |
| **Disconnected systems** | Kitchen planning and food donation exist separately, so nobody connects "we have extra" with "someone needs it." |

## 💡 Solution Overview

FoodLoop combines two products in one platform.

| Part | Purpose |
|---|---|
| **🍳 MealMind** | Smart kitchen and meal planner (inventory, prep quantity, purchase list, expiry alerts) that prevents waste *before* it happens |
| **🤝 Surplus Food Connector** | Donation platform that rescues leftover food *after* it exists |

> [!TIP]
> **The bridge:** When an ingredient is close to expiry, or food is left at closing time, FoodLoop suggests "Use it or donate it." One tap converts it into a donation.

```mermaid
flowchart LR
    A["🍳 MealMind<br/>Cook the right amount<br/>Buy only what you need"] -->|"Still some left?"| C["🤝 Surplus Food Connector<br/>Post it, receiver claims it"]
    A -->|"Cannot use before expiry?"| C
    C --> D["📊 Impact<br/>Meals saved, kg rescued"]
```

## ⚙️ How It Works

### 🔐 Account flow

```mermaid
flowchart LR
    A[Register] --> B[Email OTP]
    B --> C["Upload documents<br/>(license / NGO registration / ID)"]
    C --> D[Pending]
    D --> E{Admin review}
    E -->|Approved| F[Active]
    E -->|Rejected| G[Notified]
    F --> H[Role-based home page]
    H --> I[Main action]
```

### 🤝 Donation flow (Surplus Food Connector)

```mermaid
flowchart TD
    A[Donor posts leftover food] --> B{Safety window valid?}
    B -->|No| X[Post rejected]
    B -->|Yes| C["Nearby verified receivers notified<br/>3 km, then 5 km, then 10 km"]
    C --> D{Claimed before deadline?}
    D -->|No| E[Expired, donor notified]
    D -->|Yes| F[Receiver claims all or part]
    F --> G[Exact address revealed]
    G --> H[Volunteer or receiver picks up]
    H --> I[Donor and receiver confirm]
    I --> J[Completed, impact dashboard updates]
```

The donor can also cancel before pickup. The receiver is notified and the status becomes `Cancelled`.

### 🍳 Planner flow (MealMind)

```mermaid
flowchart TD
    A["Add menu items and ingredients<br/>(one time)"] --> B[Record stock with expiry dates and daily sales]
    B --> C["Morning suggestion:<br/>How much to cook today"]
    C --> D["Purchase list =<br/>needed ingredients minus current stock"]
    D --> E["Items near expiry:<br/>Use it or donate it"]
    E --> F["End-of-day check:<br/>Any food left?"]
    F -->|"One tap"| G[Donation starts]
```

### 📖 Real-life examples

- **🍛 Example 1: The dhaba.** A dhaba owner has 30 plates of dal and rice at 10:30 PM. He posts them. A community kitchen 2 km away gets an alert and claims them. A volunteer picks them up, and the dhaba sees "30 meals saved."
- **💍 Example 2: The wedding.** A caterer posts 150 untouched plates before a wedding ends. Many receivers are alerted at once. Three NGOs each claim 50 plates, and volunteers collect them from the venue.

### 📏 Business rules

| Area | Rule |
|---|---|
| **🧼 Food safety** | Only untouched food in clean, covered containers. No food from plates or buffet trays that guests have eaten from. |
| **⏱️ Time limits** | Each food type has a maximum hours-since-cooked (for example, cooked rice and curry about 4 hours). Admin can edit these values. |
| **🚫 Alcohol** | Never allowed. Bars can donate food only. |
| **📍 Matching** | Verified receivers within 3 km first. No claim in 15 minutes widens to 5 km, then 10 km. Large event donations alert everyone within 10 km at once. |
| **🔒 Claims** | A donation has total and remaining portions. Donors can allow split claims (default on for events). A database row lock stops two receivers claiming the same portions. |
| **🕵️ Privacy** | Receivers see an approximate location until their claim is confirmed. |
| **📈 Prep suggestion** | MVP: average sales of the same weekday over recent weeks. Phase 2: ML with festivals, weather, and holidays. |

## 👥 Users and Roles

| Role | What they do |
|---|---|
| **🍽️ Food business** (restaurant, bar, dhaba, cafe, bakery, hotel, cloud kitchen, stall) | Plans kitchen stock and prep with MealMind, posts leftover food |
| **🎉 Event donor** (wedding host, caterer, banquet hall, party organizer) | Posts one-time, large leftover food |
| **🏠 Receiver** (NGO, shelter, orphanage, child-care home, community kitchen) | Gets alerts, claims food in full or in part |
| **🚴 Volunteer** | Picks up and delivers food |
| **🛡️ Admin** | Verifies donors, receivers, and volunteers; handles complaints |

> [!NOTE]
> A user can hold more than one role, for example a hotel that is both a food business and an event donor.

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🔐 Account
- Registration with email OTP verification
- Login, forgot password, role-based access
- Multiple roles per user
- Admin approval for donors, receivers, and volunteers

### 🍳 MealMind
- Menu and recipe setup with ingredients per dish
- Kitchen inventory with expiry dates and alerts
- Sales entry and history
- Prep quantity suggestion based on past days
- Purchase list (needed minus in stock)
- End-of-day leftover check that starts a donation in one tap
- "Use it or donate it" suggestions
- Waste log
- Phase 2: caterer event planner (ingredients by guest count), nutrition summary

</td>
<td width="50%" valign="top">

### 🤝 Surplus Food Connector
- Post leftover food (type, veg/non-veg, quantity, cooked time, pickup deadline, location, photo)
- Event donation mode (one-time, large quantity, split claims)
- Automatic matching with nearby verified receivers, widening radius
- Claim (full or part), pickup, and delivery tracking, with multiple volunteers for large pickups
- Status flow: Posted → Claimed → Picked up → Completed / Expired / Cancelled
- Food safety timer and automatic rejection of unsafe food
- Ratings, feedback, and complaints
- Impact dashboard (meals saved, kg rescued)

### ⚡ System
- Notifications (email and in-app in MVP; SMS and push in Phase 2)
- Maps and distance-based matching
- Admin reports

</td>
</tr>
</table>

### 🔄 Donation status lifecycle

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

## 🖥️ Pages

| Group | Pages |
|---|---|
| **🔐 Account** | Registration, OTP verification, Login, Forgot password, Role profile, Document upload, Waiting for approval, Profile and settings, Notifications |
| **🍳 Food business (MealMind)** | Dashboard, Menu and recipes, Kitchen inventory, Sales entry, Prep suggestion, Purchase list, Expiry alerts, End-of-day check, Waste log |
| **🎁 Donor (Connector)** | Post food form, Event donation, My donations, Impact report |
| **🏠 Receiver (NGO, shelter, orphanage)** | Dashboard, Nearby food list, Claim page, My claims, Capacity settings |
| **🚴 Volunteer** | Dashboard, My pickup tasks, Pickup and delivery confirmation |
| **🛡️ Admin** | Dashboard, Approve users, Users list, Food category and time limit settings, Complaints, Reports |
| **🌐 Common** | Donation status, Feedback and rating, Help and contact |

## 🏗️ System Architecture

```text
Client layer:  React web app (mobile-first) | Admin area
                          |  HTTPS (REST APIs, JSON)
                       Nginx (reverse proxy)
                          |
              Application server (FastAPI)
   Auth | MealMind (Inventory, Planner) | Connector (Donation, Matching, Impact) | ML module
        |                               |
   PostgreSQL (+ PostGIS)           Redis (cache + queue)
                                        |
                         Celery workers + Celery beat
                    (matching waves, expiry timers, alerts)
                                        |
   External: OpenStreetMap, Email (SMTP), File storage (S3 / Cloudinary)
   Phase 2:  SMS (Twilio), Push (Firebase)
```

The ML code lives as a module inside the FastAPI app. Split it into a separate service later if needed.

### 🔌 API overview

| Area | Example endpoints |
|---|---|
| **Auth** | `POST /auth/register`, `/auth/verify-otp`, `/auth/login`, `/auth/forgot-password` |
| **Admin** | `GET /admin/pending`, `POST /admin/approve/{id}`, `/admin/reject/{id}` |
| **MealMind** | `GET/POST /inventory`, `GET /inventory/expiring`, `GET/POST /menu`, `POST /sales`, `GET /prep-suggestion`, `GET /purchase-list`, `POST /end-of-day` |
| **Connector** | `POST /donations`, `GET /donations/nearby`, `POST /donations/{id}/claim`, `POST /donations/{id}/cancel` |
| **Pickups** | `GET /pickups/mine`, `POST /pickups/{id}/pickup`, `/deliver`, `/confirm` |
| **Impact and other** | `GET /impact/me`, `GET /impact/platform`, `POST /ratings`, `POST /complaints`, `GET /notifications` |

## 🗄️ Database Design

**Database:** PostgreSQL with the PostGIS extension (for "find receivers within 5 km" queries).

| Module | Tables |
|---|---|
| **👤 Users** | `users`, `user_roles`, `organizations`, `volunteer_profiles`, `documents`, `otp_codes` |
| **🍳 MealMind** | `menu_items`, `ingredients`, `menu_item_ingredients`, `inventory_items`, `sales_history`, `prep_plans`, `purchase_lists`, `purchase_list_items`, `waste_logs` |
| **🤝 Donation** | `donations`, `donation_items`, `events`, `claims`, `pickups`, `ratings` |
| **⚡ System** | `notifications`, `device_tokens`, `complaints`, `impact_metrics`, `audit_logs`, `food_categories` |

**Key relationships**
- One organization has many users, inventory items, menu items, and donations.
- One donation has many donation items and many claims (split portions); each claim creates one pickup.
- An inventory item near expiry, or an end-of-day leftover, can become a donation (`donations.source_inventory_item_id` is the bridge between both products).
- An event donation links to an `events` record (event type, guest count, end time).

**Design choices**
- UUID primary keys and foreign keys for integrity
- Status fields use enums or check constraints
- Location stored as `GEOGRAPHY(Point, 4326)` with GiST indexes
- Indexes on `expiry_date`, `status`, and `safe_until`
- Row locks on claims so claimed portions never exceed remaining portions
- All times stored in UTC
- Soft delete with an `is_active` flag to preserve history

<details>
<summary><b>📋 Example table: Users</b></summary>

| Column | Type |
|---|---|
| `id` | UUID (primary key) |
| `name` | VARCHAR |
| `email` | VARCHAR (unique) |
| `phone` | VARCHAR (unique) |
| `password_hash` | VARCHAR |
| `is_verified` | BOOLEAN |
| `status` | pending / active / rejected |
| `consent_at` | TIMESTAMP |
| `created_at` | TIMESTAMP |

</details>

<details>
<summary><b>📋 Example table: Organizations</b></summary>

| Column | Type |
|---|---|
| `id` | UUID (primary key) |
| `name` | VARCHAR |
| `type` | restaurant / bar / dhaba / cafe / bakery / hotel / cloud_kitchen / stall / caterer / event_host / ngo / shelter / orphanage / community_kitchen |
| `license_no` | VARCHAR |
| `location` | GEOGRAPHY(Point) |
| `area`, `pincode` | VARCHAR |
| `status` | pending / active / rejected |

</details>

<details>
<summary><b>📋 Example table: Donations</b></summary>

| Column | Type |
|---|---|
| `id` | UUID (primary key) |
| `donor_org_id` | UUID |
| `event_id` | UUID (nullable) |
| `source_inventory_item_id` | UUID (nullable) |
| `food_type`, `is_veg` | VARCHAR, BOOLEAN |
| `total_portions`, `remaining_portions` | INTEGER |
| `cooked_at`, `safe_until`, `pickup_deadline` | TIMESTAMP |
| `allow_split` | BOOLEAN |
| `status` | posted / claimed / picked_up / completed / expired / cancelled |

</details>

## 🧰 Tech Stack

| Purpose | Tool |
|---|---|
| **🎨 Frontend** | React, Tailwind CSS |
| **⚙️ Backend** | Python, FastAPI, SQLAlchemy, Alembic |
| **🗄️ Database** | PostgreSQL + PostGIS, Redis |
| **⏲️ Background jobs** | Celery, Celery beat |
| **🗺️ Maps** | OpenStreetMap, Leaflet |
| **🔔 Notifications** | SMTP and in-app (MVP); Firebase Cloud Messaging and Twilio (Phase 2) |
| **🤖 ML (Phase 2)** | Pandas, scikit-learn |
| **📊 Charts** | Plotly or Recharts |
| **✏️ Design** | Figma |
| **🧪 Testing** | Pytest, Postman, Locust |
| **🚀 Deployment** | Docker, Nginx, AWS EC2 / Render |
| **🔁 CI/CD** | GitHub Actions |

## 📁 Project Structure

```text
foodloop/
├── backend/
│   └── app/
│       ├── auth/       # login, OTP, roles
│       ├── mealmind/   # inventory, menu, planner, purchase list
│       ├── connector/  # donations, matching, claims, pickups, impact
│       └── ml/         # prep suggestion and surplus predictor (Phase 2)
├── frontend/           # React app
├── database/           # Schema, migrations, seed data
├── docs/               # SRS, diagrams, user manual, screenshots
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ with PostGIS
- Redis
- Docker (optional)

### 1. Clone the repository
```bash
git clone https://github.com/<your-org>/foodloop.git
cd foodloop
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
cp ../.env.example .env         # then fill in your values
uvicorn app.main:app --reload
```
API docs open at `http://localhost:8000/docs`.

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

### 6. Or run everything with Docker
```bash
docker-compose up --build
```
Containers: `nginx`, `backend`, `celery-worker`, `celery-beat`, `postgres`, `redis`, `frontend`.

## 🔑 Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `JWT_SECRET` | Secret key for signing tokens |
| `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` | Email settings |
| `STORAGE_URL`, `STORAGE_KEY` | S3 or Cloudinary for documents and photos |
| `TWILIO_SID`, `TWILIO_TOKEN` | SMS settings (Phase 2) |
| `FIREBASE_KEY` | Push notification key (Phase 2) |

> [!WARNING]
> Never commit real keys to GitHub. Use `.env` and keep it in `.gitignore`.

## 🧑‍🤝‍🧑 Team and Responsibilities

| Group | People | Responsibilities |
|---|---|---|
| **🧭 Project lead and Business Analyst** | 1 | Requirements, interviews, user stories, coordination, standups |
| **🎨 UI/UX and Frontend** | 2 | Figma designs, React screens |
| **⚙️ Backend and APIs** | 2 | FastAPI, auth, MealMind and Connector APIs |
| **🗄️ Database and DevOps** | 1 | Schema, migrations, Docker, deployment, CI/CD |
| **📍 Matching, Maps and Notifications** | 1 | Nearest-receiver logic, alerts, expiry timers |
| **📊 Data and ML** | 1 | Sales and recipe data, prep suggestion, analytics |
| **🧪 QA, Documentation and Presentation** | 2 | Test cases, bug tracking, docs, demo |

## 🗺️ Roadmap

| Weeks | Goals |
|---|---|
| 1 | Requirement gathering (interview 3 restaurants or dhabas, 3 caterers or event hosts, 3 NGOs, 3 volunteers), scope, database design, wireframes, GitHub setup |
| 2 | Auth, roles, admin approval, database setup, base APIs |
| 3 | Connector: donation post, safety timer, claim, status flow, expiry job |
| 4 | Connector: matching with PostGIS, notifications, event donations and split claims |
| 5 | MealMind: kitchen inventory, expiry alerts, purchase list |
| 6 | MealMind: sales entry, prep suggestion, end-of-day check, bridge to donation, impact dashboard |
| 7 | Integration testing, security checks, trials with real restaurants, caterers, and NGOs |
| 8 | Bug fixes, deployment, documentation, final demo |

### 🎯 MVP (minimum to ship)
Role-based login with admin approval → post donation with safety check → matching and alert → claim (full or part) → status tracking and auto-expiry → kitchen inventory with expiry alert and a "donate" button → end-of-day check → basic impact dashboard.

### 🔭 Phase 2
SMS and push notifications, ML demand forecasting and surplus prediction, caterer event planner, nutrition summary, PWA, volunteer route optimization.

## 🧪 Testing

- **Unit tests:** safety window calculation, matching waves, partial claim logic, purchase list calculation, prep suggestion
- **API tests:** Pytest and Postman collections
- **Concurrency test:** two receivers claiming the last portions at the same moment
- **Integration tests:** full flow from end-of-day check to donation to completion, including expiry
- **Usability tests:** 5 real users per role
- **Security tests:** login, role access, SQL injection, OTP abuse
- **Load test:** 100 simulated users with Locust

```bash
cd backend
pytest
```

## 🛡️ Risks and Safety

| ⚠️ Risk | ✅ Mitigation |
|---|---|
| **Food safety and liability** | Safety timers, untouched-food rule, verified users only, clear terms, disclaimers |
| **Empty platform at launch** | Onboard 3 to 5 real restaurants, 1 caterer, and 3 NGOs, and seed test data |
| **Large event pickups fail** | Split claims, multiple volunteers, alert many receivers at once |
| **Kitchens skip daily data entry** | Keep entry to a few taps and tie the end-of-day check to one-tap donation |
| **Scope too big** | Build the core first, treat ML as Phase 2 |
| **Team integration issues** | Agree on API contracts early, weekly integration demos |
| **Address privacy** | Show approximate location until a claim is confirmed |
| **Fake NGOs or donors** | Document upload, admin approval, ratings, complaints, audit logs |

### 🔏 Privacy and legal
- Collect consent at registration (stored in `consent_at`) in line with India's DPDP Act 2023, store only needed data, and let users request deletion.
- Follow FSSAI guidelines on food recovery and distribution. Confirm current rules with a legal advisor or an NGO partner before launch.
- Publish clear Terms of Use that state donor responsibility.

> [!IMPORTANT]
> **Disclaimer:** FoodLoop connects donors and receivers but cannot verify food quality through software. Donors are responsible for the safety of the food they post, and receivers should inspect food on pickup.

## 🤲 Contributing

1. Create a branch from `main`: `git checkout -b feature/your-feature`
2. Commit with clear messages
3. Push and open a pull request
4. At least one teammate must review before merging

Each group works in its own folder and branch to avoid conflicts.

## 📄 License

MIT License. See `LICENSE` for details.

<div align="center">

🌿 **Cook the right amount. If extra remains, share it.**

Built so that good food feeds people, not landfills.

</div>
