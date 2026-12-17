# 🔁 FoodLoop

> **From your kitchen shelf to someone's plate, with a record of every step.**

`Django` · `PostgreSQL` · `₹0 budget` · `Status: design complete, build in progress`

FoodLoop is a food management and rescue platform for households, food businesses, NGOs and volunteers. It helps people **use food first, share what they cannot use, and verify what happened to it**.

This README is the product and engineering blueprint. Features described here are **planned** until ticked in the [Roadmap](#-16-roadmap).

## 🧭 Contents

1. [The Problem](#-1-the-problem) · 2. [The Three Loops](#-2-the-three-loops) · 3. [Follow the Food](#-3-follow-the-food) · 4. [Roles and Permissions](#-4-roles-and-permissions)
5. [Functional Modules](#-5-functional-modules) · 6. [Architecture](#-6-architecture) · 7. [Database](#-7-database-design) · 8. [Lifecycles](#-8-lifecycles)
9. [Core Algorithms](#-9-core-algorithms) · 10. [Business Rules](#-10-business-rules) · 11. [When Things Go Wrong](#-11-when-things-go-wrong) · 12. [API](#-12-api-design)
13. [Security and Privacy](#-13-security-privacy-and-food-safety) · 14. [Setup](#-14-setup) · 15. [Testing](#-15-testing) · 16. [Roadmap](#-16-roadmap)

---

## 🎯 1. The Problem

| Where | What goes wrong | FoodLoop's answer |
|---|---|---|
| Homes | Food is forgotten and expires | Pantry, expiry alerts, meal planning |
| Businesses | Unsold food has no quick outlet | Fast and recurring donation posts |
| NGOs | Supply is unpredictable | Need board, matching, capacity control |
| Handover | "Collected" is assumed to mean "eaten" | Custody trail and distribution records |

## ♻️ 2. The Three Loops

```mermaid
flowchart LR
    subgraph Home
        A[Pantry] --> B[Meal plan] --> C[Grocery list] --> A
    end
    subgraph Business
        D[Unsold food] --> E[Donation post]
    end
    subgraph Community
        F[Match] --> G[Request] --> H[Pickup] --> I[Distribute]
    end
    A -- cannot use in time --> E
    E --> F
    J[NGO need board] --> F
```

## 📖 3. Follow the Food

One example, from start to finish:

| Step | Event | What the system records |
|---|---|---|
| 1 | A bakery posts 30 packets | Donation is `AVAILABLE`, safety deadline is set |
| 2 | Matching alerts suitable NGOs | Notifications, ranked by score |
| 3 | NGO A requests 20, NGO B requests 10 | Two requests |
| 4 | Bakery approves both | Quantity reserved, donation `FULLY_ALLOCATED` |
| 5 | A volunteer collects NGO A's 20 | Pickup code verified, custody event |
| 6 | NGO B cancels | 10 packets released and offered again |
| 7 | NGO A receives 20: accepts 18, rejects 2 | Receipt confirmed, discrepancy stored |
| 8 | NGO A distributes 18 | Distribution record |
| 9 | Dashboard updates | **18 rescued**, not 30 posted |

## 👥 4. Roles and Permissions

| Action | Household | Business | NGO | Volunteer | Admin |
|---|:-:|:-:|:-:|:-:|:-:|
| Manage pantry and meal plan | ✅ | | | | |
| Post donation | ✅ | ✅ | | | |
| Publish need, request food | | | ✅ | | |
| Approve a request | ✅ own | ✅ own | | | |
| Confirm handover | ✅ own | ✅ own | ✅ own | ✅ assigned | |
| Record distribution | | | ✅ | | |
| Verify accounts, resolve incidents | | | | | ✅ |

- One person can hold several roles, for example household user and volunteer.
- An organisation can have many staff accounts, each with a permission level.
- **Businesses and NGOs** need document verification. **Households** verify their email and, by default, may donate only sealed or raw food.

## 🧩 5. Functional Modules

| Django app | Responsibility | Key features |
|---|---|---|
| `accounts` | Identity and access | Registration, email OTP, roles, organisations, approval |
| `pantry` | Home inventory | Items, storage location, expiry alerts, consumption and waste ledger |
| `planner` | Meals | Recipes, diet and allergy filters, leftover recipes, grocery list |
| `donations` | Supply | Posts, photos, allergens, safety deadline, recurring drafts |
| `needs` | Demand | NGO need board, "I can help" flow |
| `matching` | Ranking | Score, notification waves, radius widening, capacity |
| `logistics` | Movement | Requests, pickup slots, volunteers, codes, rescheduling |
| `accountability` | Truth | Custody, distribution, incidents, safety hold, audit |
| `impact` | Results | Rescued food, waste trends, badges, PDF certificates |
| `notifications` | Alerts | In-app and email |

## 🏗 6. Architecture

```mermaid
flowchart TD
    U[Browser: Django Templates, CSS, JS] --> V[Views: validation and permissions]
    V --> S[Services: business rules and transactions]
    S --> DB[(PostgreSQL)]
    S --> M[Media storage: local disk]
    T[Scheduled commands] --> S
    U --> Map[Leaflet and OpenStreetMap]
```

**Design decisions**

| Decision | Reason |
|---|---|
| One Django monolith | A small team can build, test and run it |
| Business logic in `services.py` | Views stay thin and rules are testable |
| Management commands before Celery | No extra servers; Redis and Celery can come later |
| PostGIS optional | Start with latitude, longitude and Haversine distance |
| Email OTP, not SMS or WhatsApp | SMS and WhatsApp APIs can cost money |
| Status changes only through services | No screen can skip a step |

## 🗄 7. Database Design

### Relationships

```mermaid
erDiagram
    USER ||--o{ MEMBERSHIP : has
    ORGANISATION ||--o{ MEMBERSHIP : includes
    USER ||--o{ PANTRY_ITEM : owns
    PANTRY_ITEM ||--o{ INVENTORY_TXN : logs
    PANTRY_ITEM |o--o{ DONATION : becomes
    USER ||--o{ DONATION : posts
    ORGANISATION |o--o{ DONATION : donates
    ORGANISATION ||--o{ NEED : publishes
    NEED |o--o{ DONATION : answered_by
    DONATION ||--o{ REQUEST : receives
    ORGANISATION ||--o{ REQUEST : makes
    REQUEST ||--o{ PICKUP : scheduled_as
    REQUEST ||--o{ CUSTODY_EVENT : traced_by
    REQUEST ||--o| DISTRIBUTION : ends_in
    DONATION ||--o{ INCIDENT : may_have
```

### Identity

| Table | Fields | Constraints |
|---|---|---|
| `users` | id, name, email, phone, password_hash, status | unique email |
| `organisations` | id, name, type, address, lat, lng, verification_status, max_capacity, opens_at, closes_at, accepted_food_type | capacity ≥ 0 |
| `memberships` | id, user_id, organisation_id, permission_role | unique (user, organisation) |
| `volunteer_profiles` | user_id, area, availability | one per user |
| `documents` | id, organisation_id, file, review_status, reviewed_by | private files |
| `otp_codes` | id, user_id, code_hash, expires_at, attempts | attempts ≤ 5 |

### Home

| Table | Fields |
|---|---|
| `pantry_items` | id, user_id, name, category, quantity, unit, storage, purchase_date, expiry_date |
| `inventory_transactions` | id, item_id, type (ADD, CONSUME, WASTE, DONATE, CORRECT), quantity, reason, created_at |
| `recipes` / `recipe_ingredients` | title, steps, diet_type / recipe_id, ingredient, quantity, unit |
| `meal_plans` / `meal_plan_items` | user_id, week_start / plan_id, recipe_id, date, meal_type, servings |
| `grocery_lists` / `grocery_list_items` | user_id, created_at / list_id, name, quantity, unit, status |

### Food sharing

| Table | Fields |
|---|---|
| `food_safety_rules` | id, category, storage_condition, max_holding_minutes, household_allowed |
| `donations` | id, donor_user_id, donor_org_id?, pantry_item_id?, need_id?, title, category, food_type, allergens, quantity, unit, est_portions, prepared_at, use_by, address, lat, lng, status |
| `needs` | id, organisation_id, food_type, portions, needed_by, status |
| `requests` | id, donation_id, organisation_id, requested_qty, approved_qty, status, cancel_reason, cancelled_by |
| `pickups` | id, request_id, volunteer_id?, slot_start, slot_end, pickup_code_hash, delivery_code_hash, status |
| `recurring_schedules` | id, donor_user_id, weekdays, post_time, template, is_active |

### Accountability and platform

| Table | Fields |
|---|---|
| `custody_events` | id, request_id, from_user_id, to_user_id, quantity, event_type, created_at |
| `distribution_records` | id, request_id, received, accepted, rejected, distributed, discarded |
| `incident_reports` | id, donation_id, reported_by, type, description, evidence, status, admin_action |
| `status_history` | id, entity_type, entity_id, old_status, new_status, actor_id, reason, created_at |
| `ratings` | id, request_id, from_user_id, stars, comment |
| `notifications` | id, user_id, message, is_read, created_at |
| `badges` / `user_badges` | code, title, rule / user_id, badge_id, earned_at |
| `audit_logs` | id, actor_id, action, record_ref, created_at |

**Indexes:** `pantry_items(expiry_date)`, `donations(status, use_by)`, `requests(donation_id, status)`, `notifications(user_id, is_read)`.

## 🔄 8. Lifecycles

A donation can be split between NGOs, so **the donation and each request have separate statuses**.

### Donation: is food still on offer?

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> AVAILABLE : publish
    AVAILABLE --> FULLY_ALLOCATED : quantity used up
    FULLY_ALLOCATED --> AVAILABLE : a request cancelled
    AVAILABLE --> EXPIRED : deadline passed
    AVAILABLE --> CANCELLED : donor withdraws
    AVAILABLE --> SAFETY_HOLD : safety report
    FULLY_ALLOCATED --> SAFETY_HOLD : safety report
    FULLY_ALLOCATED --> CLOSED : all requests finished
```

### Request: where is this portion?

```mermaid
stateDiagram-v2
    [*] --> REQUESTED
    REQUESTED --> APPROVED
    REQUESTED --> REJECTED
    APPROVED --> SCHEDULED
    SCHEDULED --> COLLECTED : pickup code
    COLLECTED --> RECEIVED : NGO confirms quantity
    RECEIVED --> COMPLETED : distribution recorded
    APPROVED --> CANCELLED
    SCHEDULED --> CANCELLED
    SCHEDULED --> NO_SHOW
    COLLECTED --> SAFETY_HOLD : damage or spoilage
```

## ⚙️ 9. Core Algorithms

### Safe allocation (no double booking)

```python
@transaction.atomic
def approve_request(request_id, qty, actor):
    req = FoodRequest.objects.get(id=request_id)
    donation = Donation.objects.select_for_update().get(id=req.donation_id)
    req.refresh_from_db()          # re-read after taking the lock

    check_owner(actor, donation)
    check_open(donation, req)      # status and deadline
    if qty <= 0 or qty > min(req.requested_qty, donation.remaining_qty()):
        raise ValidationError("Quantity not available")
    check_capacity(req.organisation, donation, qty)

    req.approve(qty, actor)        # also writes status history
    donation.refresh_status()
```

`remaining = quantity − sum(approved_qty of requests that are not cancelled, rejected or no-show)`

### Matching score (0 to 100)

First remove NGOs that are unverified, incompatible, full or out of range. Then rank:

```text
score = 40×distance + 20×need_match + 15×open_now + 15×trust + 10×response_speed
```

Each factor is between 0 and 1. New NGOs start at a neutral 0.5 trust.

- **Wave 1:** notify the top 5.
- **After 10 minutes:** notify the next 5.
- **After 20 minutes:** widen from 5 km to 10 km and alert volunteers.

### Other calculations

- **Available capacity** = maximum − approved incoming − received but not yet distributed (in portions).
- **Grocery list** = meal plan needs − usable pantry stock.
- **Safety deadline** = the earlier of the label expiry and `prepared_at + permitted holding time`.
- **Impact** counts distributed quantity only.

### Scheduled jobs

| Command | Runs | Does |
|---|---|---|
| `expire_donations` | 5 min | Closes overdue offers |
| `run_matching_waves` | 5 min | Sends next wave, widens radius |
| `expire_requests` | 5 min | Releases unanswered or missed reservations |
| `pantry_alerts` | Daily 8 AM | Warns about items expiring in 2 days |
| `recurring_drafts` | 15 min | Prepares drafts for the donor to review |
| `certificates` | Monthly | Generates impact PDFs |

## 📏 10. Business Rules

1. Expired or ineligible food cannot be listed, requested or handed over.
2. Allocated quantity never exceeds donation quantity.
3. Pantry consumption and waste never exceed stock.
4. Only verified businesses and NGOs can take part as organisations.
5. The exact address is visible only to approved participants.
6. Every handover code is single-use.
7. `accepted + rejected = received` and `distributed + discarded ≤ accepted`.
8. Food on safety hold is never redistributed automatically.
9. Ratings are allowed only after completion; no self-rating.
10. Every status change is recorded with who, when and why.

## 🚨 11. When Things Go Wrong

| Failure | System response |
|---|---|
| Two approvals at the same moment | Row lock; the second is checked against what is left |
| Volunteer unavailable | Reassign, or let the NGO self-collect |
| NGO cancels or does not show | Release quantity, recheck deadline, rematch |
| Donor withdraws | Cancel pickups and notify everyone involved |
| Quantity mismatch | Store both figures and flag for review |
| Food damaged or suspected unsafe | Safety hold, evidence, admin review |
| Email fails | In-app notification remains; retry later |

## 🔌 12. API Design

The first version uses Django views and templates. These routes are the plan for an optional REST layer.

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/auth/register/`, `/api/auth/verify-otp/` | Sign up and verify |
| GET, POST | `/api/pantry/` | List and add items |
| POST | `/api/pantry/{id}/donate/` | Turn an item into a draft donation |
| GET, POST | `/api/donations/` | Browse and post |
| POST | `/api/donations/{id}/requests/` | Request a quantity |
| POST | `/api/requests/{id}/approve/`, `/cancel/`, `/receive/` | Move a request forward |
| POST | `/api/pickups/{id}/verify-code/` | Confirm handover |
| GET, POST | `/api/needs/` | Need board |
| POST | `/api/incidents/` | Report a problem |
| GET | `/api/impact/me/` | Personal impact |

## 🔐 13. Security, Privacy and Food Safety

- Django password hashing, CSRF protection and object-level permission checks.
- OTPs and handover codes are stored hashed, expire and have attempt limits.
- Uploads are limited by type and size. Verification documents stay private.
- Secrets live in `.env`, which is never committed.

**Food safety:** holding limits are set per food category by an admin from authoritative guidance. A countdown does not certify that food is safe, so receivers must inspect it. In India, the reference point is FSSAI's *Food Safety and Standards (Recovery and Distribution of Surplus Food) Regulations, 2019*. Check the current text before any real-world pilot. FoodLoop records incidents; it does not diagnose illness or decide legal liability.

## 🚀 14. Setup

**Needs:** Python 3.10+, PostgreSQL, Git.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FoodLoop
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
# create the database, then edit .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

```ini
SECRET_KEY=change-me
DEBUG=True
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/foodloop
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

```text
FoodLoop/
├── config/            # settings, urls
├── apps/              # the modules listed in section 5
├── templates/
├── static/
├── media/             # ignored by Git
├── tests/
├── .env.example
├── requirements.txt
└── manage.py
```

**₹0 stack:** Django, PostgreSQL, Bootstrap, Chart.js, Leaflet, GitHub and VS Code. Public OpenStreetMap tiles have a usage policy and suit light use only. Public hosting is not required for the demo.

## 🧪 15. Testing

| Level | Must prove |
|---|---|
| Unit | Safety deadline, score, grocery subtraction, capacity |
| State | Invalid status jumps are rejected |
| Concurrency | Parallel approvals never over-allocate |
| Permission | No one can read or change another's private data |
| End to end | Post → request → approve → collect → receive → distribute |

**Definition of done:** feature works, validation and permissions tested, migration committed, code reviewed.

## 🗺 16. Roadmap

- [ ] **M1 Foundation:** accounts, roles, organisations, approval
- [ ] **M2 Core rescue:** donate, request, approve, pickup, receive
- [ ] **M3 Trust:** cancellation recovery, custody, incidents, audit
- [ ] **M4 Home:** pantry, waste ledger, meal plan, grocery list
- [ ] **M5 Smart:** need board, matching, capacity, scheduled jobs
- [ ] **M6 Community:** impact reports, ratings, badges, recurring posts

**Minimum demo:** M1 + M2, plus one "Donate" button on a pantry item.

**Later:** barcode scanning, Kannada and Hindi support, mobile app, surplus forecasting.

---

## 🤝 Team and Contribution

| Member | Area |
|---|---|
| *Your Name* | Product design, accountability and workflows |
| *Teammate* | *Area* |

Branch as `feature/<name>`, open a pull request, get one review, then merge.

**Licence:** educational project. Add a licence such as MIT before publishing.

> **FoodLoop: plan more, waste less, share responsibly.**
