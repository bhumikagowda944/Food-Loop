# 🔁 FoodLoop

> **From your kitchen shelf to someone's plate, with a record of every step.**

`Django` · `PostgreSQL` · `₹0 budget` · `Status: design complete, build in progress`

FoodLoop is a food management and rescue platform for households, food businesses, NGOs and volunteers. It helps people **use food first, share what they cannot use, and verify what happened to it**.

This README is the product and engineering blueprint. Features described here are **planned** until ticked in the Roadmap.

## 🎯 1. The Problem

- **Homes:** Food is forgotten and expires. FoodLoop adds pantry, expiry alerts, meal planning.
- **Businesses:** Unsold food has no quick outlet. FoodLoop adds fast and recurring donation posts.
- **NGOs:** Supply is unpredictable. FoodLoop adds need board, matching, capacity control.
- **Handover:** "Collected" is assumed to mean "eaten". FoodLoop adds custody trail and distribution records.

## ♻️ 2. The Three Loops

- **Home:** Pantry → Meal plan → Grocery list → back to Pantry
- **Business:** Unsold food → Donation post
- **Community:** Match → Request → Pickup → Distribute

Food a home cannot use in time becomes a donation post. NGOs can also post what they need.

## 📖 3. Follow the Food

One example, from start to finish:

1. A bakery posts 30 packets. *Donation is `AVAILABLE`, safety deadline is set.*
2. Matching alerts suitable NGOs. *Notifications, ranked by score.*
3. NGO A requests 20, NGO B requests 10. *Two requests.*
4. Bakery approves both. *Quantity reserved, donation `FULLY_ALLOCATED`.*
5. A volunteer collects NGO A's 20. *Pickup code verified, custody event.*
6. NGO B cancels. *10 packets released and offered again.*
7. NGO A receives 20: accepts 18, rejects 2. *Receipt confirmed, discrepancy stored.*
8. NGO A distributes 18. *Distribution record.*
9. Dashboard updates. ***18 rescued**, not 30 posted.*

## 👥 4. Roles and Permissions

- **Household:** manage pantry and meal plan, post donation, approve a request, confirm handover
- **Business:** post donation, approve a request, confirm handover
- **NGO:** publish need, request food, confirm handover, record distribution
- **Volunteer:** confirm handover
- **Admin:** verify accounts, resolve incidents

- One person can hold several roles, for example household user and volunteer.
- An organisation can have many staff accounts, each with a permission level.
- **Businesses and NGOs** need document verification. **Households** verify their email and, by default, may donate only sealed or raw food.

## 🧩 5. Functional Modules

- **accounts** (Identity and access): Registration, email OTP, roles, organisations, approval
- **pantry** (Home inventory): Items, storage location, expiry alerts, consumption and waste ledger
- **planner** (Meals): Recipes, diet and allergy filters, leftover recipes, grocery list
- **donations** (Supply): Posts, photos, allergens, safety deadline, recurring drafts
- **needs** (Demand): NGO need board, "I can help" flow
- **matching** (Ranking): Score, notification waves, radius widening, capacity
- **logistics** (Movement): Requests, pickup slots, volunteers, codes, rescheduling
- **accountability** (Truth): Custody, distribution, incidents, safety hold, audit
- **impact** (Results): Rescued food, waste trends, badges, PDF certificates
- **notifications** (Alerts): In-app and email

## 🏗 6. Architecture

```text
Browser (Django templates)
        ↓
Views (validation and permissions)
        ↓
Services (business rules)
        ↓
PostgreSQL + media storage
```

Scheduled commands run through the same services. Maps use Leaflet and OpenStreetMap.

**Design decisions**

- **One Django monolith:** A small team can build, test and run it
- **Business logic in services.py:** Views stay thin and rules are testable
- **Management commands before Celery:** No extra servers; Redis and Celery can come later
- **PostGIS optional:** Start with latitude, longitude and Haversine distance
- **Email OTP, not SMS or WhatsApp:** SMS and WhatsApp APIs can cost money
- **Status changes only through services:** No screen can skip a step

## 🗄 7. Database Design

### Relationships

- A user can belong to organisations through memberships.
- A user owns pantry items, and each item has many inventory records.
- A user or business posts donations. A donation may come from a pantry item or answer an NGO need.
- One donation receives many requests, each made by an NGO.
- Each request has pickups, custody events and one distribution record.
- A donation may have incident reports.

### Identity

- **users:** id, name, email, phone, password_hash, status. Rule: unique email
- **organisations:** id, name, type, address, lat, lng, verification_status, max_capacity, opens_at, closes_at, accepted_food_type. Rule: capacity ≥ 0
- **memberships:** id, user_id, organisation_id, permission_role. Rule: unique (user, organisation)
- **volunteer_profiles:** user_id, area, availability. Rule: one per user
- **documents:** id, organisation_id, file, review_status, reviewed_by. Rule: private files
- **otp_codes:** id, user_id, code_hash, expires_at, attempts. Rule: attempts ≤ 5

### Home

- **pantry_items:** id, user_id, name, category, quantity, unit, storage, purchase_date, expiry_date
- **inventory_transactions:** id, item_id, type (ADD, CONSUME, WASTE, DONATE, CORRECT), quantity, reason, created_at
- **recipes / recipe_ingredients:** title, steps, diet_type / recipe_id, ingredient, quantity, unit
- **meal_plans / meal_plan_items:** user_id, week_start / plan_id, recipe_id, date, meal_type, servings
- **grocery_lists / grocery_list_items:** user_id, created_at / list_id, name, quantity, unit, status

### Food sharing

- **food_safety_rules:** id, category, storage_condition, max_holding_minutes, household_allowed
- **donations:** id, donor_user_id, donor_org_id?, pantry_item_id?, need_id?, title, category, food_type, allergens, quantity, unit, est_portions, prepared_at, use_by, address, lat, lng, status
- **needs:** id, organisation_id, food_type, portions, needed_by, status
- **requests:** id, donation_id, organisation_id, requested_qty, approved_qty, status, cancel_reason, cancelled_by
- **pickups:** id, request_id, volunteer_id?, slot_start, slot_end, pickup_code_hash, delivery_code_hash, status
- **recurring_schedules:** id, donor_user_id, weekdays, post_time, template, is_active

### Accountability and platform

- **custody_events:** id, request_id, from_user_id, to_user_id, quantity, event_type, created_at
- **distribution_records:** id, request_id, received, accepted, rejected, distributed, discarded
- **incident_reports:** id, donation_id, reported_by, type, description, evidence, status, admin_action
- **status_history:** id, entity_type, entity_id, old_status, new_status, actor_id, reason, created_at
- **ratings:** id, request_id, from_user_id, stars, comment
- **notifications:** id, user_id, message, is_read, created_at
- **badges / user_badges:** code, title, rule / user_id, badge_id, earned_at
- **audit_logs:** id, actor_id, action, record_ref, created_at

**Indexes:** `pantry_items(expiry_date)`, `donations(status, use_by)`, `requests(donation_id, status)`, `notifications(user_id, is_read)`.

## 🔄 8. Lifecycles

A donation can be split between NGOs, so **the donation and each request have separate statuses**.

### Donation: is food still on offer?

- **Normal:** Draft → Available → Fully allocated → Closed
- **A request is cancelled:** Fully allocated → Available
- **Other endings:** Available → Expired or Cancelled
- **Safety report:** Available or Fully allocated → Safety hold

### Request: where is this portion?

- **Normal:** Requested → Approved → Scheduled → Collected → Received → Completed
- **Declined:** Requested → Rejected
- **Dropped:** Approved or Scheduled → Cancelled
- **Missed:** Scheduled → No-show
- **Damaged or spoiled:** Collected → Safety hold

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

- **expire_donations** (5 min): Closes overdue offers
- **run_matching_waves** (5 min): Sends next wave, widens radius
- **expire_requests** (5 min): Releases unanswered or missed reservations
- **pantry_alerts** (Daily 8 AM): Warns about items expiring in 2 days
- **recurring_drafts** (15 min): Prepares drafts for the donor to review
- **certificates** (Monthly): Generates impact PDFs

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

- **Two approvals at the same moment:** Row lock; the second is checked against what is left
- **Volunteer unavailable:** Reassign, or let the NGO self-collect
- **NGO cancels or does not show:** Release quantity, recheck deadline, rematch
- **Donor withdraws:** Cancel pickups and notify everyone involved
- **Quantity mismatch:** Store both figures and flag for review
- **Food damaged or suspected unsafe:** Safety hold, evidence, admin review
- **Email fails:** In-app notification remains; retry later

## 🔌 12. API Design

The first version uses Django views and templates. These routes are the plan for an optional REST layer.

- `POST` `/api/auth/register/`, `/api/auth/verify-otp/`: Sign up and verify
- `GET, POST` `/api/pantry/`: List and add items
- `POST` `/api/pantry/{id}/donate/`: Turn an item into a draft donation
- `GET, POST` `/api/donations/`: Browse and post
- `POST` `/api/donations/{id}/requests/`: Request a quantity
- `POST` `/api/requests/{id}/approve/`, `/cancel/`, `/receive/`: Move a request forward
- `POST` `/api/pickups/{id}/verify-code/`: Confirm handover
- `GET, POST` `/api/needs/`: Need board
- `POST` `/api/incidents/`: Report a problem
- `GET` `/api/impact/me/`: Personal impact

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

- **Unit:** Safety deadline, score, grocery subtraction, capacity
- **State:** Invalid status jumps are rejected
- **Concurrency:** Parallel approvals never over-allocate
- **Permission:** No one can read or change another's private data
- **End to end:** Post → request → approve → collect → receive → distribute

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

- ***Your Name*:** Product design, accountability and workflows
- ***Teammate*:** *Area*

Branch as `feature/<name>`, open a pull request, get one review, then merge.

**Licence:** educational project. Add a licence such as MIT before publishing.

> **FoodLoop: plan more, waste less, share responsibly.**
