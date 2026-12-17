# FoodLoop

**Plan smart. Waste less. Share more.**

FoodLoop is a web platform that reduces food waste in two ways: it helps households plan meals and buy only what they need, and it connects restaurants, bakeries, and homes with NGOs so that surplus food reaches people who need it.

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

- Households over-buy groceries and forget items until they expire.
- Restaurants, bakeries, and hotels end up with unsold edible food every day.
- NGOs and shelters need food but have no quick way to know when and where it is available.
- Meal planning and food donation exist as separate things, so nobody connects "I have extra" with "someone needs it."

## Solution Overview

FoodLoop combines two products in one platform.

| Part | Purpose |
|---|---|
| **MealMind** | Smart meal and grocery planner that prevents waste *before* it happens |
| **Surplus Food Connector** | Donation platform that rescues extra food *after* it exists |

**The bridge:** When a pantry item is close to expiry, FoodLoop suggests "Cook this recipe or donate it." One tap converts the item into a donation.

## How It Works

```
Register -> OTP verification -> Login -> Admin approval (donor / NGO / volunteer)
-> Role-based home page -> Main action
```

**Donation flow**

```
Donor posts surplus food
        |
System validates the food safety window
        |
Nearby verified receivers are notified (nearest first)
        |
A receiver claims the food
        |
Volunteer or receiver picks it up
        |
Donor and receiver confirm -> Completed
        |
Impact dashboard updates
(If nobody claims before the deadline -> Expired, donor notified)
```

**Planner flow**

```
User sets diet, budget, allergies -> Weekly meal plan
-> Grocery list = plan minus pantry stock
-> User buys items -> Pantry updates
-> Items nearing expiry -> "Cook it or donate it"
```

**Example:** A bakery in Koramangala has 25 unsold sandwiches at 9 PM. The owner posts them. A shelter 2 km away gets an alert and claims them. A volunteer picks them up, and the bakery sees "25 meals saved."

## Users and Roles

| Role | What they do |
|---|---|
| **Home user** | Plans meals, manages pantry and grocery list, donates extra food |
| **Donor** (restaurant, bakery, hotel, caterer) | Posts surplus food, views impact reports |
| **Receiver** (NGO, shelter, community kitchen) | Gets alerts, claims food |
| **Volunteer** | Picks up and delivers food |
| **Admin** | Verifies donors, NGOs, and volunteers; handles complaints |

## Features

**Account**
- Registration with OTP verification
- Login, forgot password, role-based access
- Admin approval for donors, NGOs, and volunteers

**Surplus Food Connector**
- Post surplus food (type, veg/non-veg, quantity, cooked time, pickup deadline, location)
- Automatic matching with nearby verified receivers
- Claim, pickup, and delivery tracking
- Status flow: Posted -> Claimed -> Picked up -> Completed / Expired
- Food safety timer
- Ratings and feedback
- Impact dashboard (meals saved, kg rescued)

**MealMind**
- Weekly meal plan based on diet, allergies, budget, and family size
- Recipe search by ingredient, diet, and time
- Auto-generated grocery list
- Pantry tracker with expiry alerts
- Nutrition summary
- "Cook it or donate it" suggestions

**System**
- Notifications (email, SMS, push)
- Maps and distance-based matching
- Admin reports

## Pages

**Account pages:** Registration, OTP verification, Login, Forgot password, Role profile, Waiting for approval, Profile and settings, Notifications

**Home user:** Dashboard, Meal plan, Recipes, Pantry, Grocery list, Donate item

**Donor:** Dashboard, Post food form, My donations, Impact report

**Receiver (NGO):** Dashboard, Nearby food list, Claim page, My claims

**Volunteer:** Dashboard, My pickup tasks, Pickup and delivery confirmation

**Admin:** Dashboard, Approve users, Users list, Complaints, Reports

**Common:** Donation status, Feedback and rating, Help and contact

## System Architecture

```
Client layer:  Web app (React) | Mobile-friendly PWA | Admin panel
                          |  HTTPS (REST APIs, JSON)
                       Nginx (reverse proxy)
                          |
              Application server (FastAPI)
   Auth | Planner | Pantry | Donation | Matching | Impact
        |                 |                  |
   PostgreSQL         Redis             ML service
   (+ PostGIS)   (cache + queue)    (Python, scikit-learn)
                          |
                   Celery workers
              (timers, expiry checks)
                          |
   External: OpenStreetMap, Email/SMS (SMTP, Twilio),
             Push (Firebase), File storage (S3 / Cloudinary)
```

## Database Design

**Database:** PostgreSQL with the PostGIS extension (for "find receivers within 5 km" queries).

| Module | Tables |
|---|---|
| Users | `users`, `user_preferences`, `organizations`, `volunteer_profiles`, `documents` |
| Planner | `food_items`, `recipes`, `recipe_ingredients`, `meal_plans`, `meal_plan_items` |
| Pantry and grocery | `pantry_items`, `grocery_lists`, `grocery_list_items` |
| Donation | `donations`, `claims`, `pickups`, `ratings` |
| System | `notifications`, `impact_metrics` |

**Key relationships**
- One user has many pantry items, meal plans, and donations.
- One recipe has many ingredients through `recipe_ingredients`.
- One donation can have claims; the first valid claim wins and creates a pickup.
- A pantry item near expiry can become a donation (the bridge between both products).

**Design choices**
- UUID primary keys and foreign keys for integrity
- Status fields use enums or check constraints
- Indexes on location, `expiry_date`, and `status`
- Soft delete with an `is_active` flag to preserve history

**Users table (example)**

| Column | Type |
|---|---|
| id | UUID (primary key) |
| name | VARCHAR |
| email | VARCHAR (unique) |
| phone | VARCHAR (unique) |
| password_hash | VARCHAR |
| role | home_user / donor / receiver / volunteer / admin |
| area, pincode | VARCHAR |
| is_verified | BOOLEAN |
| status | pending / active / rejected |
| consent_at | TIMESTAMP |
| created_at | TIMESTAMP |

## Tech Stack

| Purpose | Tool |
|---|---|
| Frontend | React, Tailwind CSS |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL + PostGIS, Redis |
| Background jobs | Celery |
| Maps | OpenStreetMap, Leaflet |
| Notifications | Firebase Cloud Messaging, SMTP, Twilio |
| ML | Pandas, scikit-learn |
| Charts | Plotly or Recharts |
| Design | Figma |
| Testing | Pytest, Postman, Locust |
| Deployment | Docker, Nginx, AWS EC2 / Render |
| CI/CD | GitHub Actions |

## Project Structure

```
foodloop/
├── backend/          # FastAPI app (auth, planner, donations, matching)
├── frontend/         # React app
├── ml/               # Recommender and surplus predictor
├── database/         # Schema, migrations, seed data
├── docs/             # SRS, diagrams, user manual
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

### 4. Run the frontend
```bash
cd frontend
npm install
npm start
```

### 5. Or run everything with Docker
```bash
docker-compose up --build
```

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `JWT_SECRET` | Secret key for signing tokens |
| `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` | Email settings |
| `TWILIO_SID`, `TWILIO_TOKEN` | SMS settings |
| `FIREBASE_KEY` | Push notification key |
| `MAPS_API_KEY` | Maps key, if used |

Never commit real keys to GitHub. Use `.env` and keep it in `.gitignore`.

## Team and Responsibilities

| Group | People | Responsibilities |
|---|---|---|
| Project lead and Business Analyst | 1 | Requirements, user stories, coordination, standups |
| UI/UX and Frontend | 2 | Figma designs, React screens |
| Backend and APIs | 2 | FastAPI, auth, planner and donation APIs |
| Database and DevOps | 1 | Schema, migrations, Docker, deployment, CI/CD |
| Matching, Maps and Notifications | 1 | Nearest-receiver logic, alerts, expiry timers |
| Data and ML | 1 | Recipe data, recommender, surplus predictor, analytics |
| QA, Documentation and Presentation | 2 | Test cases, bug tracking, docs, demo |

## Roadmap

| Weeks | Goals |
|---|---|
| 1 | Requirement gathering, scope, database design, wireframes, GitHub setup |
| 2 | Auth and roles, database setup, base APIs, data import |
| 3 | Donation flow, NGO verification panel |
| 4 | Meal planner, recipe search, pantry tracker |
| 5 | Grocery list, matching engine, notifications, expiry timers |
| 6 | Pantry-to-donation bridge, impact dashboard, ML features |
| 7 | Integration testing, security checks, trials with real restaurants and NGOs |
| 8 | Bug fixes, deployment, documentation, final demo |

### MVP (minimum to ship)
Role-based login -> post donation -> claim -> status tracking -> simple planner with grocery list -> pantry expiry alert with a "donate" button -> basic impact dashboard.

## Testing

- **Unit tests:** matching logic, expiry rules, grocery calculation
- **API tests:** Pytest and Postman collections
- **Integration tests:** full donation flow from post to completion
- **Usability tests:** 5 real users per role
- **Security tests:** login, role access, SQL injection checks
- **Load test:** 100 simulated users with Locust

```bash
cd backend
pytest
```

## Risks and Safety

| Risk | Mitigation |
|---|---|
| Food safety and liability | Safety timers, disclaimers, verified users only, clear terms |
| Empty platform at launch | Onboard 3 to 5 real partners and seed test data |
| Scope too big | Build the core first, treat ML as a bonus |
| Team integration issues | Agree on API contracts early, weekly integration demos |
| Address privacy | Show approximate location until a claim is confirmed |

**Disclaimer:** FoodLoop connects donors and receivers but cannot verify food quality through software. Donors are responsible for the safety of the food they post, and receivers should inspect food on pickup.

## Contributing

1. Create a branch from `main`: `git checkout -b feature/your-feature`
2. Commit with clear messages
3. Push and open a pull request
4. At least one teammate must review before merging

Each group works in its own folder and branch to avoid conflicts.

## License

This project is built for learning and internship purposes. Add a license (for example MIT) before making it public.
