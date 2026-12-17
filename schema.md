# FoodLoop Database Schema

Database: **PostgreSQL 14+ with PostGIS**. The full runnable script is in `schema.sql`.
This page explains the tables in plain words and shows how they connect.

## ER Diagram

```mermaid
erDiagram
    users ||--o| user_preferences : has
    users ||--o| organizations : "donor / NGO profile"
    users ||--o| volunteer_profiles : "volunteer profile"
    users ||--o{ documents : uploads
    users ||--o{ otp_codes : verifies_with
    users ||--o{ notifications : receives
    users ||--o| impact_metrics : has
    users ||--o{ user_badges : earns
    badges ||--o{ user_badges : given_as

    users ||--o{ meal_plans : creates
    meal_plans ||--o{ meal_plan_items : includes
    recipes ||--o{ meal_plan_items : planned_in
    recipes ||--o{ recipe_ingredients : needs
    food_items ||--o{ recipe_ingredients : used_in
    food_items ||--o{ pantry_items : stored_as
    users ||--o{ pantry_items : owns
    users ||--o{ grocery_lists : owns
    meal_plans ||--o{ grocery_lists : generates
    grocery_lists ||--o{ grocery_list_items : contains
    food_items ||--o{ grocery_list_items : item

    users ||--o{ donations : posts
    users ||--o{ needs : "NGO posts"
    needs ||--o{ donations : answered_by
    pantry_items ||--o| donations : "becomes (bridge)"
    food_safety_rules ||--o{ donations : limits
    users ||--o{ recurring_schedules : sets
    donations ||--o{ claims : receives
    claims ||--o| pickups : creates
    donations ||--o{ ratings : gets
    donations ||--o{ donation_events : logs
    users ||--o{ complaints : raises
```

## Tables at a Glance

### People

| Table | Purpose | Key points |
|-------|---------|-----------|
| `users` | Every account | `role`, `status` (admin approval), `is_verified` (OTP), `trust_score`, soft delete via `is_active` |
| `user_preferences` | Diet, allergies, family size, budget, notification choices | One row per user |
| `organizations` | Donor and NGO profile | PostGIS `location`, `accepts_food`, `daily_capacity`, working hours |
| `volunteer_profiles` | Volunteer vehicle, radius, availability | One row per volunteer |
| `documents` | Proof files for approval (FSSAI, NGO registration, ID) | `verified`, `verified_by` |
| `otp_codes` | One-time passwords | Hash only, 5 attempts, expiry time |

### Home loop

| Table | Purpose | Key points |
|-------|---------|-----------|
| `food_items` | Master ingredient list | Shelf life, calories, optional barcode |
| `recipes` | Recipe library | Diet, cook time, calories, cost |
| `recipe_ingredients` | Ingredients per recipe | Unique per recipe and item |
| `meal_plans` | A user's plan for one week | One plan per user per week |
| `meal_plan_items` | Which recipe on which day and meal | `day_of_week` 0 to 6 |
| `pantry_items` | What the user has at home | `expiry_date`, status: available / used / donated / expired |
| `grocery_lists` | Shopping list for a plan | Links to `meal_plans` |
| `grocery_list_items` | Items to buy | `quantity_needed` = plan minus pantry |

### Community loop

| Table | Purpose | Key points |
|-------|---------|-----------|
| `food_safety_rules` | Max safe hours per food category | Checked when a donation is posted |
| `needs` | NGO requests ("40 veg meals tonight") | Status: open / fulfilled / closed |
| `donations` | Surplus food posts | PostGIS `location`, exact `address` hidden until claim, `search_radius_km` widened by a job, optional `pantry_item_id` and `need_id` |
| `claims` | A receiver's claim | Partial unique index allows only one accepted claim per donation |
| `pickups` | Handover | Hashed 6-digit code, both confirmations, optional volunteer |
| `ratings` | Feedback | 1 to 5 stars, cannot rate yourself, one rating per pair per donation |
| `donation_events` | History of status changes | Who, when, old and new status |
| `recurring_schedules` | "Every night at 9 PM" templates | `weekday_mask` like `1111100`, JSON template |

### Platform

| Table | Purpose | Key points |
|-------|---------|-----------|
| `notifications` | Messages sent to users | Channel: email / sms / push / whatsapp / in_app |
| `impact_metrics` | Meals saved, kg rescued, CO2 saved, streak | One row per user |
| `badges`, `user_badges` | Gamification | Many-to-many |
| `complaints` | Reports to admin | Status: open / in_review / resolved / rejected |

## Enum Values

| Enum | Values |
|------|--------|
| `user_role` | home_user, donor, receiver, volunteer, admin |
| `account_status` | pending, active, rejected, suspended |
| `donation_status` | posted, claimed, picked_up, completed, expired, cancelled |
| `claim_status` | accepted, cancelled, no_show |
| `need_status` | open, fulfilled, closed |
| `pantry_status` | available, used, donated, expired |
| `notify_channel` | email, sms, push, whatsapp, in_app |

## Important Constraints

| Rule | How the schema enforces it |
|------|----------------------------|
| One accepted claim per donation | `UNIQUE INDEX ... ON claims(donation_id) WHERE status='accepted'` |
| Deadline after cooked time | `CHECK (pickup_deadline > cooked_at)` |
| Valid food category | `donations.category` references `food_safety_rules.category` |
| No self-rating | `CHECK (from_user_id <> to_user_id)` |
| OTP attempt limit | `CHECK (attempts <= 5)` |
| Trust score range | `CHECK (trust_score BETWEEN 0 AND 100)` |
| One meal plan per user per week | `UNIQUE (user_id, week_start)` |

## Indexes

| Index | Why |
|-------|-----|
| GiST on `donations.location`, `organizations.location`, `volunteer_profiles.home_location` | Fast "within X km" search |
| `donations(status, pickup_deadline)` | Fast expiry jobs |
| `pantry_items(expiry_date)` where status = available | Fast expiry alerts |
| `notifications(user_id, is_read, created_at)` | Fast inbox |
| `recipe_ingredients(food_item_id)` | Fast "recipes using X" search |

## Using This With Django

- Create one Django model per table. Use `django.contrib.gis.db.models.PointField(geography=True)` for location columns.
- Use `models.TextChoices` for the enums.
- The partial unique index becomes `UniqueConstraint(fields=["donation"], condition=Q(status="accepted"), name="uq_one_accepted_claim")`.
- Let Django migrations create the tables. Do not run `schema.sql` on the same database afterwards, or the two will conflict.
- If you use Django's default `User`, extend it with `AbstractUser` and add `role`, `phone`, `status`, `trust_score`.
