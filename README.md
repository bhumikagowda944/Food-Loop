# Food-Loop
Food Loop – Group Project

<div align="center">

# 🍃 FoodLoop

### Plan better. Rescue surplus. Feed communities.

**One platform. Two connected missions. Zero good food wasted.**

FoodLoop brings together **MealMind**, a smart meal and pantry planner, and a **Surplus Food Rescue Network** that connects food donors with verified NGOs and community kitchens.

[Overview](#-the-idea) · [How it works](#-how-foodloop-works) · [Features](#-what-makes-foodloop-different) · [Architecture](#-technology) · [Setup](#-getting-started)

</div>

---

## 🌍 The idea

Food waste happens at two points:

- **Before food is cooked:** people buy more groceries than they need, forget what is in their pantry, or struggle to plan meals.
- **After food is prepared:** restaurants, bakeries, events, and households may have safe surplus food, while nearby communities may need it.

Most solutions address only one side of the problem. **FoodLoop connects both.**

| MealMind — prevent waste | Food Rescue — recover surplus |
|---|---|
| Plan meals around budget, diet, and household size | Let approved donors publish available surplus food |
| Track pantry items and expiry dates | Match donations with nearby verified receivers |
| Generate a grocery list from the meal plan | Allow NGOs to claim food and coordinate collection |
| Suggest recipes using ingredients already available | Track each donation until handover is confirmed |

> **The FoodLoop connection:** When a pantry item is nearing expiry, the user can choose to cook with it or offer it for donation (where suitable). This turns food planning into a practical food-rescue action.

## 🔄 How FoodLoop works

```text
                         FOODLOOP
                            |
             +--------------+--------------+
             |                             |
          MEALMIND                    FOOD RESCUE
             |                             |
      Set food preferences          Donor registers
             |                             |
      Create meal plan              Admin verifies donor
             |                             |
      Generate grocery list         Donor posts surplus
             |                             |
      Update home pantry             Nearby NGOs are matched
             |                             |
      Check expiry dates             NGO claims the food
             |                             |
       +-----+------+                 Pickup is arranged
       |            |                       |
     COOK         DONATE                Handover confirmed
       |            |                       |
       +------ FOOD WASTE REDUCED -----------+
                            |
                      IMPACT TRACKED
```

### A real-world example

A bakery has extra food that is still within its safe distribution window. The bakery publishes a listing with the quantity, preparation time, pickup deadline, and approximate location. Nearby verified NGOs receive the listing, one claims it, and the handover is recorded. The donor and receiver can then see the rescued quantity in their impact history.

## 👥 User roles

FoodLoop uses role-based access so each account sees only the tools relevant to its work.

| Role | Main responsibilities |
|---|---|
| **Home User** | Plan meals, manage pantry and grocery lists, explore recipes, and offer suitable surplus items |
| **Donor** | Restaurants, bakeries, caterers, hotels, or other approved sources that publish surplus food |
| **Receiver** | Verified NGOs, shelters, and community kitchens that discover and claim donations |
| **Volunteer** | Accept collection tasks and confirm pickup or delivery |
| **Administrator** | Verify accounts, manage reports, review complaints, and monitor platform activity |

*An account may have access to different modules depending on its approved role and permissions.*

## ✨ What makes FoodLoop different?

These are the product ideas that make FoodLoop more than a basic donation listing website.

### 1. Cook It or Share It
A pantry item approaching its expiry date can trigger two useful choices: find a recipe that uses it, or start a donation flow if the item is suitable and safe to share.

### 2. Freshness & Pickup Countdown
Each surplus listing displays its pickup deadline and relevant food details. Expired listings are automatically closed so receivers do not claim outdated offers.

### 3. Nearby Rescue Matching
Receivers can discover available food based on area and distance. Matching can consider food category, quantity, dietary suitability, and pickup window.

### 4. Smart Basket
The grocery list is generated from the selected meal plan and adjusted against items already recorded in the pantry, helping reduce duplicate purchases.

### 5. Verified Handover
A claim is not the end of the process. Pickup and delivery status updates provide a simple record of whether the food reached the receiver.

### 6. Community Impact Board
Show meaningful outcomes such as food quantity listed, quantity successfully handed over, completed rescues, and participating organizations. Display only verified completed activity in impact totals.

### 7. Local Food Rescue Activity
A location-aware view can help receivers understand what food is available in their area without exposing a donor's exact address publicly.

## 🧩 Main modules and pages

| Module | Suggested pages |
|---|---|
| **Authentication** | Register, login, verification, forgot password, profile |
| **Home User / MealMind** | Dashboard, meal planner, recipe finder, pantry, grocery list |
| **Donor** | Dashboard, add food listing, active listings, donation history, impact |
| **Receiver / NGO** | Dashboard, nearby food, listing details, claimed donations, history |
| **Volunteer** | Available tasks, assigned pickups, pickup confirmation, delivery confirmation |
| **Admin** | Overview, user verification, organization management, listings, complaints, reports |
| **Shared** | Notifications, food details, status timeline, feedback, help |

## 🛠️ Core feature scope

### MealMind
- Weekly meal planning based on preferences, budget, and household size.
- Recipe discovery by ingredient and meal category.
- Pantry inventory with quantity and expiry date.
- Grocery list generated from planned meals.
- Expiry reminders and recipe suggestions.
- Cook-or-donate action for suitable items.

### Surplus Food Rescue
- Donor listing with food name, category, quantity, preparation time, and pickup deadline.
- Approximate location and receiver discovery.
- Admin approval for donor and receiver organizations.
- Claim management and prevention of duplicate successful claims.
- Pickup and delivery status tracking.
- Donation history, feedback, and impact summary.

### Platform essentials
- Role-based permissions.
- Form validation and secure authentication.
- Notifications for important status changes.
- Admin moderation and complaint handling.
- Responsive design for mobile, tablet, and desktop.

## 🧱 Technology

The following is the **proposed development stack**. Keep this section aligned with the technologies actually selected and implemented by the team.

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, HTML, CSS, JavaScript | Responsive user interface |
| UI styling | Tailwind CSS or Bootstrap | Reusable, consistent components |
| Backend | Python, Django, Django REST Framework | Business logic and REST APIs |
| Database | PostgreSQL | Users, meal plans, pantry, donations, and claims |
| Maps | OpenStreetMap, Leaflet | Display approximate locations and nearby listings |
| Background tasks | Celery + Redis *(later phase)* | Expiry checks and scheduled notifications |
| Testing | Django tests, Pytest, Postman | Unit and API testing |
| Version control | Git and GitHub | Team collaboration and code reviews |
| Design | Figma | Wireframes and interface planning |

**Build the core first:** authentication, roles, pantry, food listings, claims, and handover tracking. Maps, automated notifications, recommendation logic, and analytics can be added in later iterations.

## 🏗️ High-level architecture

```text
                   React Frontend
                         |
                    REST API
                         |
              Django + Django REST
                         |
       +-----------------+-----------------+
       |                 |                 |
   MealMind          Food Rescue       Admin & Auth
       |                 |                 |
       +-----------------+-----------------+
                         |
                    PostgreSQL
                         |
             Optional background workers
                  (Celery + Redis)
```

## 🗃️ Database design

The following is a **logical starting point**, not a final migration or SQL schema. The team should refine fields, constraints, and relationships during database design.

| Area | Suggested tables |
|---|---|
| Accounts | `users`, `user_profiles`, `organizations`, `volunteer_profiles` |
| MealMind | `user_preferences`, `recipes`, `recipe_ingredients`, `meal_plans`, `meal_plan_items` |
| Pantry | `pantry_items`, `grocery_lists`, `grocery_list_items` |
| Food Rescue | `food_listings`, `claims`, `pickup_tasks`, `handover_records` |
| Platform | `notifications`, `ratings`, `complaints`, `impact_records` |

### Important relationships

- A user can own multiple pantry items and meal plans.
- A meal plan contains multiple planned meals.
- A recipe can use multiple ingredients.
- A donor can create multiple food listings.
- A food listing can have claim attempts, but only one active successful claim at a time.
- A successful claim can be linked to a pickup task and a handover record.
- A completed handover contributes to verified impact records.

### Suggested donation status flow

```text
DRAFT → PUBLISHED → CLAIMED → PICKUP_CONFIRMED → COMPLETED
             |          |
             |          +→ CANCELLED
             +→ EXPIRED
```

Use server-side validation and database constraints to prevent invalid status changes and duplicate active claims.

## 📁 Suggested project structure

This is a suggested layout for a Django + React implementation. Adjust it to match the repository as the team builds the project.

```text
foodloop/
├── backend/
│   ├── config/                 # Django project settings and URLs
│   ├── accounts/               # Authentication, roles, profiles
│   ├── meal_planner/            # Meal plans and recipes
│   ├── pantry/                  # Pantry and grocery lists
│   ├── donations/               # Food listings and claims
│   ├── deliveries/              # Pickup and handover tracking
│   ├── notifications/           # User notifications
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── features/
│       ├── services/            # API calls
│       └── assets/
│
├── docs/                        # SRS, ER diagram, API notes, wireframes
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Getting started

> The commands below are a starter guide for the proposed Django + React structure. They assume the team has created the listed folders and dependency files.

### Prerequisites

- Python 3.10 or newer
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd foodloop
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
```

Activate the environment:

```bash
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

Install dependencies and run migrations:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The Django development server normally runs at `http://127.0.0.1:8000/`.

### 3. Set up the frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Use the development URL printed by the frontend tool in your terminal.

### 4. Configure environment variables

Create a local `.env` file using `.env.example` as a guide. Never commit secrets or production credentials.

Example variable names (the actual names depend on your settings implementation):

```env
DJANGO_SECRET_KEY=replace_me
DEBUG=True
DATABASE_URL=postgresql://username:password@localhost:5432/foodloop
```

## 🗺️ Development roadmap

| Phase | Focus | Expected outcome |
|---|---|---|
| **01 — Foundation** | Requirements, user journeys, wireframes, ER diagram, repository setup | Agreed project scope |
| **02 — Accounts** | Registration, login, roles, organization verification | Secure role-based access |
| **03 — Food Rescue** | Create listing, browse, claim, status tracking | Working donation lifecycle |
| **04 — MealMind** | Pantry, recipes, meal plan, grocery list | Working food-planning module |
| **05 — The connection** | Expiry reminders and cook-or-donate flow | Both modules work together |
| **06 — Polish** | Notifications, impact dashboard, responsive UI | Better user experience |
| **07 — Quality** | Testing, security review, bug fixes, documentation | Demo-ready application |
| **08 — Release** | Deployment and final presentation | Deployed project |

### MVP — the first working version

Prioritize these features before adding advanced ideas:

1. Registration, login, and role-based dashboards.
2. Admin verification for donors and receivers.
3. Donor can publish a surplus food listing.
4. Receiver can view and claim an available listing.
5. Pickup and completion status can be recorded.
6. Home user can manage pantry items and expiry dates.
7. Basic meal plan and grocery list.
8. A simple cook-or-donate connection.
9. A dashboard showing completed rescues.

## 🧪 Testing checklist

- [ ] Users cannot access pages outside their assigned permissions.
- [ ] Unverified organizations cannot publish or claim food.
- [ ] Required food listing fields are validated.
- [ ] Expired listings cannot be claimed.
- [ ] Two receivers cannot both successfully claim the same available listing.
- [ ] Donation status changes follow the allowed workflow.
- [ ] Pantry expiry dates and grocery calculations are handled correctly.
- [ ] Impact totals include completed handovers only.
- [ ] Layout works on mobile and desktop.
- [ ] API errors are handled clearly by the frontend.

## 🔐 Safety, privacy, and responsible use

- FoodLoop is a coordination platform; software cannot certify that food is safe to eat.
- Donors must provide accurate food details, preparation time, storage information where available, and a realistic pickup deadline.
- Receivers should inspect food at collection and follow their own food-safety procedures.
- Do not expose a donor's exact address publicly; share collection details only when appropriate for an accepted claim.
- Store passwords securely using Django's built-in authentication mechanisms.
- Validate permissions on the backend, not only by hiding frontend buttons.
- Keep API keys, secret keys, and database credentials out of GitHub.

## 🤝 Team collaboration

For a team project, agree on API contracts, database naming, branch rules, and ownership of modules before parallel development begins.

Suggested working groups:

| Workstream | Focus |
|---|---|
| Product & coordination | Requirements, user stories, task tracking |
| UI/UX & frontend | Wireframes, reusable components, dashboards |
| Backend & authentication | Django setup, APIs, roles, permissions |
| MealMind | Recipes, meal planning, pantry, grocery logic |
| Food Rescue | Listings, claims, matching, status lifecycle |
| Database & integration | Models, migrations, API integration |
| QA & documentation | Test cases, bug reports, README, demo preparation |

### Contribution workflow

1. Pull the latest changes from the shared development branch.
2. Create a focused feature branch, for example `feature/pantry-expiry-alert`.
3. Make small, meaningful commits.
4. Test your changes locally.
5. Open a pull request and request a teammate's review.
6. Merge only after conflicts and review comments are resolved.

## 🔮 Future possibilities

Ideas to explore after the MVP is stable:

- Personalized recipe recommendations.
- Demand forecasting for recurring surplus patterns.
- QR or one-time-code based handover confirmation.
- Multi-language interface.
- Volunteer route suggestions.
- Food-rescue heatmaps and community impact reports.
- Integration with local community kitchens and food banks.

## 📌 Project status

**Status:** Development / academic team project

FoodLoop is being designed as a combined meal-planning and surplus-food-rescue platform. Features described as future possibilities or optional services should not be considered implemented until they are completed and tested.

## 📄 License

No open-source license has been selected yet. Add a license file before distributing the project for reuse. Until then, all rights remain with the project contributors.

---

<div align="center">

**🍃 FoodLoop — Good food deserves a good destination.**

*Plan what you need. Share what you can. Waste less together.*

</div>
