# FoodLoop

**A neighbourhood food-rescue network: from your kitchen shelf to someone's plate.**

Built with Python, Django, and PostgreSQL.

---

## The Big Idea

Food waste is not one problem. It happens in three places, and FoodLoop gives each place its own loop:

| Loop | Where waste happens | What FoodLoop does |
|------|--------------------|--------------------|
| **Home Loop** | Fridge and pantry at home | Tells you what to cook before it spoils |
| **Business Loop** | Bakeries, restaurants, hotels, caterers | Turns unsold food into a quick donation post |
| **Community Loop** | NGOs, shelters, volunteers | Matches available food with real need, nearby, within hours |

The loops are connected. A home user with extra rice can move from the Home Loop into the Community Loop in one tap.

---

## Who Is It For?

- **Households** who want to waste less and spend less
- **Food businesses** who want a fast, low-effort way to donate (and proof that they did)
- **NGOs and shelters** who want reliable, local, timely food, and who can also post what they *need*
- **Volunteers** who want small, nearby, time-boxed tasks
- **Admins** who keep the platform trustworthy

---

## Feature Map

### Phase 1: Core (must work)

| Feature | In plain words |
|---------|----------------|
| Sign up with OTP | Phone or email must be verified |
| Role-based accounts | Home user, donor, receiver, volunteer, admin |
| Admin approval | Businesses and NGOs upload proof and wait for a green tick |
| Post surplus food | Type, quantity, cooked time, deadline, photo, location |
| Safety clock | Every food category has a safe time limit. The app counts it down |
| Nearby alerts | Closest suitable receivers are told first |
| Claim and pickup | One receiver wins the claim, a code confirms the handover |
| Pantry tracker | Items with expiry dates and a "use soon" list |
| Simple meal plan and grocery list | Plan minus pantry equals shopping list |
| Impact counter | Meals saved, kg rescued |

### Phase 2: Smart (makes it feel intelligent)

| Feature | What it adds |
|---------|--------------|
| **Smart matching score** | Ranks receivers by distance, need, capacity, rating, and response speed, not distance alone |
| **Need Board** | NGOs post what they need ("40 meals, veg, tonight") and donors respond. This works in reverse as well |
| **Leftover Rescue Recipes** | Type 3 ingredients you have, get recipes that use them up |
| **Cook-it-or-donate-it** | Expiring items show a recipe option and a donate button |
| **Auto radius widening** | Nobody claimed in 20 minutes? Search grows from 5 km to 10 km, then calls volunteers |
| **Recurring donor schedule** | "Every night at 9 PM, about 20 items" creates a draft post automatically |
| **Receipt or barcode add** | Add pantry items by scanning a barcode instead of typing |

### Phase 3: Community (makes people stay)

| Feature | What it adds |
|---------|--------------|
| **Impact certificate (PDF)** | Donors download a monthly report. Useful for CSR and publicity |
| **Streaks and badges** | "7 nights in a row", "100 meals saved" |
| **Neighbourhood leaderboard** | Friendly competition between areas |
| **Festival and event mode** | Weddings, functions, and canteens can post bulk surplus with extra rules |
| **Emergency mode** | During floods or lockdowns, admin can raise priority for relief kitchens |
| **Fallback outlet** | If food is no longer fit for people, suggest compost or animal-feed partners |
| **Multi-language** | English, Kannada, Hindi |
| **WhatsApp alerts** | Many small NGOs use WhatsApp more than email |
| **Demand forecast (ML)** | Predict a bakery's surplus by weekday so receivers can plan |

---

## How It Works

### Flow A: Donate surplus food

1. Donor fills the Post Food form (or one-tap repeat of yesterday's post).
2. System checks the safety rule for that food category and sets a deadline.
3. System scores nearby verified receivers and notifies the top few.
4. First receiver to claim locks it. Other receivers see "Taken".
5. App reveals the exact address and creates a 6-digit handover code.
6. Volunteer or receiver collects, entering the code at pickup.
7. Both sides confirm. Status becomes **Completed** and impact is updated.
8. If the deadline passes, status becomes **Expired** and the donor is told.

### Flow B: Respond to a need (reverse flow)

1. NGO posts a need: quantity, food type, time window.
2. Matching donors nearby see it on their dashboard.
3. A donor taps "I can help", which pre-fills a donation tied to that need.
4. Pickup continues like Flow A.

### Flow C: Home planning

1. User sets diet, allergies, budget, and family size.
2. App builds a weekly plan from the recipe database.
3. Grocery list is created from the plan, minus what is already in the pantry.
4. After shopping, items go into the pantry with expiry dates.
5. A daily job flags items expiring in 2 days.
6. User chooses: **Cook** (see recipes) or **Donate** (creates a prefilled donation).

---

## Donation State Machine

```
              ┌────────────┐
              │   POSTED   │
              └─────┬──────┘
       claimed │            │ deadline passed
               ▼            ▼
        ┌──────────┐   ┌─────────┐
        │ CLAIMED  │   │ EXPIRED │
        └────┬─────┘   └─────────┘
  code ok    │
             ▼
        ┌──────────┐
        │PICKED_UP │
        └────┬─────┘
  both confirm│
             ▼
        ┌──────────┐
        │COMPLETED │
        └──────────┘

CANCELLED is allowed from POSTED or CLAIMED, with a reason.
```

Only these transitions are allowed. Every change is saved in a history table.

---

## Business Rules

| # | Rule |
|---|------|
| 1 | Only **active** (admin-approved) donors and receivers can post or claim |
| 2 | Pickup deadline cannot be later than cooked time plus the safe hours for that category |
| 3 | A donation can have only one accepted claim |
| 4 | Exact address is hidden until claim is accepted |
| 5 | A receiver cannot claim food outside its accepted food type (veg/non-veg) |
| 6 | Donors cannot rate themselves, and ratings are allowed only after completion |
| 7 | OTP expires in 5 minutes and allows 5 attempts |
| 8 | No-show receivers lose trust score. Repeated no-shows are flagged to admin |

---

## Smart Matching Score

Instead of "nearest first", each receiver gets a score from 0 to 100:

```
score = 40 * distance_score
      + 20 * need_match        (accepts this food type and quantity)
      + 15 * open_now          (inside working hours)
      + 15 * trust_score       (ratings and past completions)
      + 10 * response_speed    (how fast they claimed before)
```

- `distance_score` = 1 at 0 km, falling to 0 at the search radius.
- Top 5 receivers are notified first. If no claim in 10 minutes, notify the next group.

This is easy to explain in a viva or demo, and easy to tune later.

---

## Data Model (Summary)

Full column lists live in `docs/schema.md`. These are the main groups:

| Group | Tables |
|-------|--------|
| People | `users`, `organizations`, `volunteer_profiles`, `documents`, `otp_codes` |
| Home | `food_items`, `recipes`, `recipe_ingredients`, `meal_plans`, `meal_plan_items`, `pantry_items`, `grocery_lists`, `grocery_list_items` |
| Food sharing | `donations`, `needs`, `claims`, `pickups`, `ratings`, `donation_events`, `food_safety_rules` |
| Platform | `notifications`, `impact_metrics`, `badges`, `user_badges`, `complaints`, `recurring_schedules` |

### New tables in this version

**needs** (NGO requests)

| Column | Type |
|--------|------|
| id | UUID |
| receiver_id | FK to users |
| food_type | veg / non_veg / any |
| quantity | INT |
| needed_by | TIMESTAMP |
| status | open / fulfilled / closed |

**recurring_schedules**

| Column | Type |
|--------|------|
| id | UUID |
| donor_id | FK to users |
| weekday_mask | VARCHAR(7), for example `1111100` for Mon to Fri |
| post_time | TIME |
| template_json | JSON with title, category, usual quantity |
| is_active | BOOLEAN |

**badges / user_badges**

| Column | Type |
|--------|------|
| badge: id, code, title, rule_text | |
| user_badge: user_id, badge_id, earned_at | |

Location fields use PostGIS `geography(Point)` with a GiST index. Add indexes on `pantry_items.expiry_date` and `donations(status, pickup_deadline)`.

---

## Django Apps

| App | Job |
|-----|-----|
| `accounts` | Users, roles, OTP, approval |
| `pantry` | Pantry, expiry, grocery list |
| `planner` | Recipes, meal plans, leftover rescue |
| `donations` | Posts, claims, pickups, state machine |
| `needs` | NGO need board |
| `matching` | Scoring and notification waves |
| `notifications` | Email, SMS, push, WhatsApp |
| `impact` | Metrics, badges, PDF certificates |
| `core` | Shared helpers and permissions |

Keep business logic in a `services.py` file inside each app. Views should stay thin.

---

## Main Pages

| Role | Pages |
|------|-------|
| Everyone | Sign up, OTP, login, profile, notifications, help |
| Home user | Dashboard, meal plan, recipes, pantry, grocery list, donate item |
| Donor | Dashboard, post food, recurring schedule, my donations, impact report |
| Receiver | Dashboard, nearby food map, need board, my claims |
| Volunteer | Task list, pickup confirmation |
| Admin | Approvals, users, complaints, reports, emergency mode switch |

---

## API Endpoints (if you add a REST layer)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/auth/register/` | Create account |
| POST | `/api/auth/verify-otp/` | Verify OTP |
| POST | `/api/donations/` | Post food |
| GET | `/api/donations/nearby/?lat=&lng=&radius=` | List nearby food |
| POST | `/api/donations/{id}/claim/` | Claim food |
| POST | `/api/pickups/{id}/confirm/` | Enter handover code |
| POST | `/api/needs/` | NGO posts a need |
| GET | `/api/pantry/expiring/` | Items close to expiry |
| POST | `/api/pantry/{id}/donate/` | Turn pantry item into donation |
| GET | `/api/impact/me/` | My impact numbers |

---

## Scheduled Jobs (Celery Beat)

| Job | Runs | Does |
|-----|------|------|
| `expire_donations` | Every 5 min | Marks unclaimed, overdue posts as Expired |
| `widen_search` | Every 5 min | Expands radius for unclaimed posts |
| `pantry_expiry_alerts` | Daily 8 AM | Notifies users about items expiring soon |
| `create_recurring_drafts` | Every 15 min | Prepares drafts from donor schedules |
| `monthly_certificates` | Monthly | Generates donor impact PDFs |

---

## Run Locally

**Needs:** Python 3.10+, PostgreSQL with PostGIS, Redis, GDAL.

```bash
git clone https://github.com/<you>/foodloop.git
cd foodloop

python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt

createdb foodloop
psql -d foodloop -c "CREATE EXTENSION postgis;"

cp .env.example .env                # fill in values
python manage.py migrate
python manage.py loaddata fixtures/safety_rules.json fixtures/recipes.json
python manage.py createsuperuser
python manage.py runserver
```

In two more terminals:

```bash
celery -A config worker -l info
celery -A config beat -l info
```

Key settings: `SECRET_KEY`, `DEBUG`, `DATABASE_URL`, `REDIS_URL`, email and SMS credentials. Do not commit `.env`.

---

## Roadmap

| Stage | Build |
|-------|-------|
| 1 | Project setup, custom user, OTP, roles, admin approval |
| 2 | Donation post, safety clock, claim, handover code, status history |
| 3 | PostGIS matching and the scoring formula, notifications |
| 4 | Pantry, recipes, meal plan, grocery list |
| 5 | Cook-or-donate bridge, impact counter, expiry jobs |
| 6 | Need Board, recurring schedules, badges, certificate PDF |
| 7 | Testing, security review, pilot with 3 to 5 real partners |
| 8 | Deployment, docs, demo |

**Smallest demo that still tells the story:** a bakery posts food, a shelter gets alerted and claims it, a code confirms pickup, and the impact counter goes up. Add the pantry "donate" button on top.

---

## Testing Plan

| Type | What to check |
|------|---------------|
| Unit | Safety rule, scoring formula, grocery subtraction, state transitions |
| Concurrency | Two receivers claim at the same moment, and only one wins |
| Integration | Post, match, claim, pickup, complete |
| Permissions | Each role can reach only its own pages |
| Security | OTP brute force, CSRF, file upload limits |
| Usability | Test with a real bakery and a real NGO |

---

## Trust, Safety, and Ethics

- Verified organizations only, with documents checked by an admin
- Food safety timer and a clear disclaimer: donors are responsible for what they post, receivers inspect at pickup
- Approximate location until claimed
- Collect only the data needed, and record consent
- Complaints go to admin, and repeated issues lower trust score
- Do not shame NGOs or recipients in leaderboards. Rank donors and volunteers only

---

## How to Know It Works (Success Metrics)

- Median time from post to claim (goal: under 20 minutes)
- Percentage of donations claimed before expiry (goal: above 70%)
- Meals saved per week
- Pantry items rescued per user per month
- Number of repeat donors

---

## Future Ideas

- Mobile app or fully offline-capable PWA.
- Cold-chain check: donor adds a temperature photo for high-risk food.
- Route batching so one volunteer picks up several nearby donations.
- Integration with food delivery riders for last-mile help.
- Public map of rescued meals for community awareness.

---

## License

Built for learning and internship purposes. Add an open-source license (for example MIT) before publishing.
