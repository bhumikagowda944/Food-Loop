# FoodLoop Database Schema

Database: **PostgreSQL 14+ with PostGIS**. The full runnable script is in `schema.sql`.
This page explains the tables in plain words and shows how they connect.

## ER Diagram

```mermaid
erDiagram
    organizations ||--o{ users : "has members"
    users ||--o{ user_roles : holds
    users ||--o| volunteer_profiles : "volunteer profile"
    users ||--o{ documents : uploads
    organizations ||--o{ documents : "proof for"
    users ||--o{ otp_codes : verifies_with
    users ||--o{ notifications : receives
    users ||--o{ device_tokens : registers
    users ||--o| impact_metrics : has
    users ||--o{ complaints : raises
    users ||--o{ audit_logs : acts_in

    organizations ||--o{ menu_items : owns
    organizations ||--o{ inventory_items : stocks
    organizations ||--o{ sales_history : records
    organizations ||--o{ prep_plans : plans
    organizations ||--o{ purchase_lists : generates
    organizations ||--o{ waste_logs : logs
    menu_items ||--o{ menu_item_ingredients : needs
    ingredients ||--o{ menu_item_ingredients : used_in
    ingredients ||--o{ inventory_items : stored_as
    menu_items ||--o{ sales_history : sold_as
    menu_items ||--o{ prep_plans : suggested_for
    purchase_lists ||--o{ purchase_list_items : contains
    ingredients ||--o{ purchase_list_items : item
    ingredients ||--o{ waste_logs : wasted
    menu_items ||--o{ waste_logs : wasted

    organizations ||--o{ donations : posts
    organizations ||--o{ events : hosts
    events ||--o{ donations : "event mode"
    inventory_items ||--o{ donations : "becomes (bridge)"
    food_categories ||--o{ donations : limits
    donations ||--o{ donation_items : contains
    donations ||--o{ claims : receives
    organizations ||--o{ claims : "receiver makes"
    claims ||--o| pickups : creates
    users ||--o{ pickups : "volunteer assigned"
    donations ||--o{ ratings : gets
    donations ||--o{ complaints : "reported on"
```

## Tables at a Glance

### Users

| Table | Purpose | Key points |
|-------|---------|-----------|
| `users` | Every account | `status` (admin approval), `is_verified` (OTP), `consent_at` (DPDP consent), optional `organization_id`, soft delete via `is_active` |
| `user_roles` | Roles a user holds | One user can have many roles (a hotel can be food business and event donor). Unique per user and role |
| `organizations` | Business, NGO, shelter or event host profile | PostGIS `location`, exact `address` kept private, `accepts_food`, `daily_capacity`, `license_no`, admin `status` |
| `volunteer_profiles` | Volunteer vehicle, radius, availability | One row per volunteer user, PostGIS `home_location` |
| `documents` | Proof files for approval (license, NGO registration, ID) | `verified`, `verified_by`, file stored in S3 or Cloudinary, only the URL is saved |
| `otp_codes` | One-time passwords for email verification | Hash only, 5 attempts, expiry time |

### MealMind

| Table | Purpose | Key points |
|-------|---------|-----------|
| `ingredients` | Master ingredient list | Default unit, typical shelf life, unique name |
| `menu_items` | Dishes a business sells | Belongs to one organization, soft delete via `is_active` |
| `menu_item_ingredients` | Which ingredients a dish uses and how much per portion | Unique per dish and ingredient, quantity must be above 0 |
| `inventory_items` | Current kitchen stock | `quantity`, `unit`, `purchase_date`, `expiry_date`, status: available / used / donated / expired |
| `sales_history` | Portions sold per dish per day | One row per organization, dish and date. Feeds the prep suggestion |
| `prep_plans` | Daily prep suggestion | `suggested_portions`, `method` (weekday_avg in MVP, ml in Phase 2), one per dish per day |
| `purchase_lists` | Generated shopping list for a day | Linked to an organization and a date |
| `purchase_list_items` | Items to buy | `quantity_to_buy` = required minus in stock, never negative |
| `waste_logs` | Food that was thrown away | Item, quantity, reason: expired / over_cooked / spilled / returned |

### Donation (Surplus Food Connector)

| Table | Purpose | Key points |
|-------|---------|-----------|
| `food_categories` | Max safe hours per food category | Admin configurable, checked when a donation is posted (e.g. about 4 hours for cooked rice and curry) |
| `events` | One-time event details | Event type, guest count, scheduled end time |
| `donations` | Surplus food posts | PostGIS `location`, exact `address` hidden until a claim is confirmed, `total_portions` and `remaining_portions`, `allow_split`, `safe_until`, `pickup_deadline`, `search_radius_km` widened by a Celery job, optional `source_inventory_item_id` and `event_id` |
| `donation_items` | Line items inside a donation | Name, quantity, unit |
| `claims` | A receiver's claim, full or partial | `portions_claimed`, status: accepted / cancelled / no_show. Several accepted claims allowed for split donations |
| `pickups` | Handover for one claim | Optional volunteer, picked up time, delivered time, donor and receiver confirmation times |
| `ratings` | Feedback after a donation | 1 to 5 stars, cannot rate yourself, one rating per pair per donation |

### System

| Table | Purpose | Key points |
|-------|---------|-----------|
| `notifications` | Messages sent to users | Channel: email / in_app in MVP, sms / push in Phase 2 |
| `device_tokens` | Push notification tokens | Firebase token per device (Phase 2) |
| `complaints` | Reports to admin | Status: open / in_review / resolved / rejected |
| `impact_metrics` | Meals saved, kg rescued, donations completed | One row per user, platform totals are summed |
| `audit_logs` | Admin and status change history | Who, what, entity, old and new values as JSON |

## Enum Values

| Enum | Values |
|------|--------|
| `user_role` | food_business, event_donor, receiver, volunteer, admin |
| `account_status` | pending, active, rejected, suspended |
| `org_type` | restaurant, bar, dhaba, cafe, bakery, hotel, cloud_kitchen, stall, caterer, event_host, ngo, shelter, orphanage, community_kitchen |
| `document_type` | license, ngo_registration, id_proof, other |
| `inventory_status` | available, used, donated, expired |
| `prep_method` | weekday_avg, ml |
| `waste_reason` | expired, over_cooked, spilled, returned |
| `donation_status` | posted, claimed, picked_up, completed, expired, cancelled |
| `claim_status` | accepted, cancelled, no_show |
| `notify_channel` | email, in_app, sms, push |
| `complaint_status` | open, in_review, resolved, rejected |

## Important Constraints

| Rule | How the schema enforces it |
|------|----------------------------|
| Claimed portions never exceed remaining portions | `SELECT ... FOR UPDATE` row lock on the donation inside the claim transaction, plus `CHECK (remaining_portions BETWEEN 0 AND total_portions)` |
| Deadline after cooked time | `CHECK (pickup_deadline > cooked_at)` |
| Safe window after cooked time | `CHECK (safe_until > cooked_at)` |
| Valid food category | `donations.category` references `food_categories.category` |
| One role row per user and role | `UNIQUE (user_id, role)` |
| One sales row per dish per day | `UNIQUE (organization_id, menu_item_id, sale_date)` |
| One prep suggestion per dish per day | `UNIQUE (organization_id, menu_item_id, plan_date)` |
| Dish uses an ingredient once | `UNIQUE (menu_item_id, ingredient_id)` |
| Purchase quantity never negative | `CHECK (quantity_to_buy >= 0)` |
| One pickup per claim | `UNIQUE (claim_id)` on `pickups` |
| No self-rating | `CHECK (from_user_id <> to_user_id)` |
| One rating per pair per donation | `UNIQUE (donation_id, from_user_id, to_user_id)` |
| OTP attempt limit | `CHECK (attempts <= 5)` |
| Stars range | `CHECK (stars BETWEEN 1 AND 5)` |
| Unique contact details | `UNIQUE` on `users.email` and `users.phone` |

## Indexes

| Index | Why |
|-------|-----|
| GiST on `donations.location`, `organizations.location`, `volunteer_profiles.home_location` | Fast "within 3, 5 or 10 km" matching |
| `donations(status, pickup_deadline)` | Fast expiry jobs |
| `donations(safe_until)` | Fast food safety enforcement |
| `inventory_items(expiry_date)` where status = available | Fast expiry alerts and "Use it or donate it" |
| `sales_history(organization_id, menu_item_id, sale_date)` | Fast weekday average for prep suggestions |
| `notifications(user_id, is_read, created_at)` | Fast inbox |
| `claims(donation_id)` and `pickups(volunteer_id)` | Fast claim lookup and volunteer task list |
| `menu_item_ingredients(ingredient_id)` | Fast "which dishes use X" lookup |

## How the MealMind Bridge Works

- `donations.source_inventory_item_id` links a donation to the stock item that created it.
- Expiring ingredient: owner taps donate, the donation is created from the `inventory_items` row and the item status becomes `donated`.
- End-of-day leftovers: `POST /end-of-day` creates a donation, and anything unusable goes to `waste_logs` instead.
- Purchase list math: `quantity_to_buy = max(required - in_stock, 0)`, where `required` = suggested portions times `quantity_per_portion`.

## Using This With FastAPI and SQLAlchemy

- Create one SQLAlchemy model per table. Use GeoAlchemy2 `Geography(geometry_type="POINT", srid=4326)` for location columns.
- Use Python `enum.Enum` classes with `sqlalchemy.Enum` for the enums.
- Claim locking: `db.query(Donation).filter_by(id=donation_id).with_for_update().one()`, then check `remaining_portions`, insert the claim and reduce `remaining_portions` in the same transaction.
- Use Alembic to create and change tables. Do not run `schema.sql` on the same database afterwards, or the two will conflict. Use `schema.sql` for a quick first setup, or as the reference for the first Alembic migration.
- Store all timestamps in UTC (`TIMESTAMPTZ`).
