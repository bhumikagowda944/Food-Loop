# FoodLoop Database Schema (Django Models)

**Engine:** PostgreSQL 14+, accessed through the **Django 5.2 (LTS) ORM**.
**Migrations:** All schema changes are managed with Django migrations (`python manage.py makemigrations` / `migrate`).

This document is the single reference for models, relationships, choices, constraints, and indexes across the six Django apps:

- `accounts` — Users, roles, organizations, email codes, documents, volunteer profiles
- `kitchen` — Master ingredients, dishes, recipe lines, stock items, waste logs
- `planner` — Daily sales entries, closed days, prep plans, purchase lists and lines
- `donations` — Food categories, events, donations, donation items
- `claims` — Claims, pickups, ratings, sent alerts
- `core` — Notifications, notification preferences, complaints, audit logs

---

## Key Changes from the Previous Schema

| Previous Schema (FastAPI / SQLAlchemy) | Current Schema (Django 5.2 LTS) |
|---|---|
| PostGIS `GEOGRAPHY(POINT, 4326)` + GiST indexes | Plain `latitude` and `longitude` `DecimalField(max_digits=9, decimal_places=6)` with B-tree indexes; bounding-box pre-filter + Haversine distance in `core/geo.py` |
| `device_tokens` table (Firebase push) | **Removed** (MVP uses `in_app` and `email` notifications only) |
| `impact_metrics` table | **Removed** (computed dynamically from completed `Claim`/`Pickup` rows using `KG_PER_PORTION = 0.4` setting) |
| `otp_codes`, `inventory_items`, `sales_history`, `menu_item_ingredients`, `purchase_list_items`, `audit_logs` | Renamed to Django model conventions: `EmailCode`, `StockItem`, `SalesEntry`, `RecipeLine`, `PurchaseListLine`, `AuditLog` |
| SQLAlchemy enums & Alembic migrations | Django `TextChoices` (`models.CharField(..., choices=...)`) & Django migrations |
| Celery radius-widening job | Django management command `send_food_alerts` (run by cron / Windows Task Scheduler) |
| S3 URL strings for uploads | Django `FileField` / `ImageField` (local disk in dev, local or Cloudinary in prod) |
| UUID / mixed IDs | **Integer primary keys** (`BigAutoField`, Django default) |

## Design Conventions

- **Primary keys:** Integer IDs via `DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"`.
- **Custom user model:** `accounts.User` extends `AbstractUser`, uses `email` as `USERNAME_FIELD`, and sets `AUTH_USER_MODEL = "accounts.User"` **before the first migration**.
- **Choices:** Implemented with `models.TextChoices` (stored as `varchar`, validated in Python and forms/admin).
- **Timestamps:** All `DateTimeField` values are stored in **UTC** (`USE_TZ = True`) and displayed in `Asia/Kolkata` (`TIME_ZONE = "Asia/Kolkata"`).
- **Locations:** `latitude` (`-90` to `90`) and `longitude` (`-180` to `180`) stored as `DecimalField(max_digits=9, decimal_places=6)`. No spatial extension is required.
- **Data integrity:** Business rules are enforced both in model `clean()` methods and as PostgreSQL database constraints (`models.CheckConstraint` using Django 5.2's `condition=` parameter, and `models.UniqueConstraint`).
- **Concurrency:** Claims execute inside `transaction.atomic()` with `Donation.objects.select_for_update().get(pk=donation_id)` so claimed portions never exceed remaining portions.
- **Privacy & account deletion:** Personal fields on `User` are scrubbed on deletion request while historical `Donation` rows remain intact (`on_delete=models.SET_NULL`, shown as "deleted user").
- **Soft deletes:** `User.is_active` and `MenuItem.is_active` are used instead of hard deletes where historical references exist.

---

## Cross-App Overview

```mermaid
flowchart LR
    accounts["accounts<br/>User, UserRole, Organization,<br/>VolunteerProfile, Document, EmailCode"]
    kitchen["kitchen<br/>Ingredient, MenuItem, RecipeLine,<br/>StockItem, WasteLog"]
    planner["planner<br/>SalesEntry, ClosedDay, PrepPlan,<br/>PurchaseList, PurchaseListLine"]
    donations["donations<br/>FoodCategory, Event,<br/>Donation, DonationItem"]
    claims["claims<br/>Claim, Pickup,<br/>Rating, AlertSent"]
    core["core<br/>Notification, NotificationPreference,<br/>Complaint, AuditLog"]

    accounts --> kitchen
    accounts --> planner
    accounts --> donations
    accounts --> claims
    accounts --> core
    kitchen --> planner
    kitchen -->|"source_stock_item (bridge)"| donations
    donations --> claims
    donations --> core
```

---

## App 1: `accounts`

Handles authentication, multi-role access, organizations, email verification codes, approval documents, and volunteer profiles.

> **Note:** `VolunteerProfile` is placed in `accounts` (per the app layout in `README.md`) and built in Sprint 2 (`FL-043`) with coordination between the Claims and Accounts squads.

### ER Diagram — `accounts`

```mermaid
erDiagram
    Organization ||--o{ User : "has members"
    User ||--o{ UserRole : holds
    User ||--o| VolunteerProfile : "volunteer profile"
    User ||--o{ Document : uploads
    User ||--o{ Document : verifies
    Organization ||--o{ Document : "proof for"
    User ||--o{ EmailCode : "verifies with"

    Organization {
        bigint id PK
        varchar name
        varchar type
        varchar license_no
        text address
        varchar area
        varchar pincode
        decimal latitude
        decimal longitude
        boolean accepts_food
        integer daily_capacity
        varchar status
        datetime created_at
        datetime updated_at
    }

    User {
        bigint id PK
        varchar email UK
        varchar phone UK
        varchar password
        varchar first_name
        varchar last_name
        boolean is_email_verified
        boolean is_active
        boolean is_staff
        boolean is_superuser
        varchar status
        text status_reason
        datetime consent_at
        bigint organization_id FK "nullable"
        datetime date_joined
    }

    UserRole {
        bigint id PK
        bigint user_id FK
        varchar role
        datetime created_at
    }

    VolunteerProfile {
        bigint id PK
        bigint user_id FK, UK
        varchar vehicle
        decimal radius_km
        varchar days_available
        decimal home_latitude
        decimal home_longitude
        boolean is_available
        datetime updated_at
    }

    Document {
        bigint id PK
        bigint owner_id FK
        bigint organization_id FK "nullable"
        varchar doc_type
        varchar file
        boolean verified
        bigint verified_by_id FK "nullable"
        datetime uploaded_at
    }

    EmailCode {
        bigint id PK
        bigint user_id FK
        varchar code_hash
        smallint attempts
        datetime expires_at
        datetime used_at "nullable"
        datetime created_at
    }
```

### Models — `accounts`

#### `Organization`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `name` | `CharField(max_length=150)` | Required |
| `type` | `CharField(max_length=32, choices=OrgType.choices)` | See `OrgType` choices |
| `license_no` | `CharField(max_length=80, blank=True)` | Locked after admin approval |
| `address` | `TextField()` | Exact address — kept private until a claim is confirmed |
| `area` | `CharField(max_length=100)` | Publicly shown before claim |
| `pincode` | `CharField(max_length=6)` | `RegexValidator(r"^\d{6}$")` |
| `latitude` | `DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)` | Set via map pin picker; `-90 <= lat <= 90` |
| `longitude` | `DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)` | Set via map pin picker; `-180 <= lng <= 180` |
| `accepts_food` | `BooleanField(default=True)` | Receivers toggle food acceptance on/off |
| `daily_capacity` | `PositiveIntegerField(null=True, blank=True)` | Max portions/day for receivers |
| `status` | `CharField(max_length=16, choices=AccountStatus.choices, default="pending")` | Admin approval status (`pending`, `active`, `rejected`) |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Check constraints:**
  - `CheckConstraint(condition=Q(latitude__isnull=True) | (Q(latitude__gte=-90) & Q(latitude__lte=90)), name="chk_org_lat_range")`
  - `CheckConstraint(condition=Q(longitude__isnull=True) | (Q(longitude__gte=-180) & Q(longitude__lte=180)), name="chk_org_lng_range")`
- **Index:** `Index(fields=["latitude", "longitude"], name="idx_org_lat_lng")`

#### `User` (extends `AbstractUser`)
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `username` | `None` (removed) | Email is the login (`USERNAME_FIELD = "email"`) |
| `email` | `EmailField(unique=True)` | Login identifier, unique |
| `phone` | `CharField(max_length=15, unique=True)` | Unique contact number |
| `password` | `CharField(max_length=128)` | Inherited; hashed by Django |
| `is_email_verified` | `BooleanField(default=False)` | Set `True` after 6-digit email code verification |
| `status` | `CharField(max_length=16, choices=AccountStatus.choices, default="pending")` | `pending` / `active` / `rejected` / `suspended` |
| `status_reason` | `TextField(blank=True)` | Reason when rejected or suspended |
| `consent_at` | `DateTimeField(null=True, blank=True)` | DPDP Act 2023 consent timestamp at signup |
| `organization` | `ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="members")` | Optional link to the user's organization |
| `is_active` | `BooleanField(default=True)` | Inherited; soft delete / deactivation |
| `is_staff` / `is_superuser` | `BooleanField` | Inherited; Django admin access |
| `date_joined` | `DateTimeField` | Inherited; UTC |

Helper method: `user.has_role(role: str) -> bool` checks whether `(user, role)` exists in `UserRole`.

#### `UserRole`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey(User, on_delete=models.CASCADE, related_name="roles")` | One user can hold multiple roles |
| `role` | `CharField(max_length=20, choices=Role.choices)` | `food_business`, `event_donor`, `receiver`, `volunteer`, `admin` |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["user", "role"], name="uniq_user_role")`

#### `VolunteerProfile`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `user` | `OneToOneField(User, on_delete=models.CASCADE, related_name="volunteer_profile")` | One row per volunteer |
| `vehicle` | `CharField(max_length=16, choices=VehicleType.choices, default="none")` | `none`, `cycle`, `bike`, `car` |
| `radius_km` | `DecimalField(max_digits=5, decimal_places=2, default=5)` | Must be `> 0` |
| `days_available` | `CharField(max_length=64, blank=True)` | Comma-separated weekdays (e.g. `mon,wed,sat`) |
| `home_latitude` | `DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)` | `-90 <= lat <= 90` |
| `home_longitude` | `DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)` | `-180 <= lng <= 180` |
| `is_available` | `BooleanField(default=True)` | Active availability toggle |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Check constraints:**
  - `CheckConstraint(condition=Q(radius_km__gt=0), name="chk_volunteer_radius_positive")`
  - `CheckConstraint(condition=Q(home_latitude__isnull=True) | (Q(home_latitude__gte=-90) & Q(home_latitude__lte=90)), name="chk_volunteer_lat_range")`
  - `CheckConstraint(condition=Q(home_longitude__isnull=True) | (Q(home_longitude__gte=-180) & Q(home_longitude__lte=180)), name="chk_volunteer_lng_range")`
- **Index:** `Index(fields=["home_latitude", "home_longitude"], name="idx_volunteer_lat_lng")`

#### `Document`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `owner` | `ForeignKey(User, on_delete=models.CASCADE, related_name="documents")` | Uploader; private access (owner + admins only) |
| `organization` | `ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name="documents")` | Optional proof link |
| `doc_type` | `CharField(max_length=24, choices=DocumentType.choices)` | `license`, `ngo_registration`, `id_proof`, `venue_photo`, `other` |
| `file` | `FileField(upload_to="documents/%Y/%m/")` | PDF, JPG, PNG; max 5 MB; served via permission-checked view |
| `verified` | `BooleanField(default=False)` | Approved by admin |
| `verified_by` | `ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_documents")` | Admin reviewer |
| `uploaded_at` | `DateTimeField(auto_now_add=True)` | UTC |

#### `EmailCode`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey(User, on_delete=models.CASCADE, related_name="email_codes")` | Target account |
| `code_hash` | `CharField(max_length=128)` | Hashed 6-digit code (never store plain code) |
| `attempts` | `PositiveSmallIntegerField(default=0)` | Max 5 attempts per code |
| `expires_at` | `DateTimeField()` | Created time + 10 minutes |
| `used_at` | `DateTimeField(null=True, blank=True)` | Single-use marker |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC; resend allowed after 60 seconds |

- **Check constraint:** `CheckConstraint(condition=Q(attempts__lte=5), name="chk_emailcode_attempts_lte_5")`

---

## App 2: `kitchen`

MealMind core data: master ingredients, each kitchen's dishes and recipes, current stock with expiry dates, and waste logs.

### ER Diagram — `kitchen`

```mermaid
erDiagram
    Ingredient ||--o{ RecipeLine : "used in"
    Ingredient ||--o{ StockItem : "stored as"
    Ingredient ||--o{ WasteLog : "wasted (optional)"
    MenuItem ||--o{ RecipeLine : needs
    MenuItem ||--o{ WasteLog : "wasted (optional)"

    Ingredient {
        bigint id PK
        varchar name UK
        varchar category
        varchar default_unit
        integer shelf_life_days
        datetime created_at
    }

    MenuItem {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        varchar name
        decimal price "nullable"
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    RecipeLine {
        bigint id PK
        bigint menu_item_id FK
        bigint ingredient_id FK
        decimal quantity_per_portion
        varchar unit
    }

    StockItem {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        bigint ingredient_id FK
        decimal quantity
        varchar unit
        date purchase_date
        date expiry_date
        varchar status
        datetime created_at
        datetime updated_at
    }

    WasteLog {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        bigint ingredient_id FK "nullable"
        bigint menu_item_id FK "nullable"
        decimal quantity
        varchar unit
        varchar reason
        text note
        date waste_date
        datetime created_at
    }
```

### Models — `kitchen`

#### `Ingredient`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `name` | `CharField(max_length=120, unique=True)` | Unique master name (loaded from `docs/data/ingredients.csv`) |
| `category` | `CharField(max_length=32, choices=IngredientCategory.choices)` | `grain`, `pulse`, `vegetable`, `fruit`, `dairy`, `meat`, `spice`, `oil`, `nut`, `other` |
| `default_unit` | `CharField(max_length=8, choices=Unit.choices)` | Base units only: `g`, `ml`, `pcs` |
| `shelf_life_days` | `PositiveIntegerField()` | Used to default `StockItem.expiry_date` |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Check constraint:** `CheckConstraint(condition=Q(default_unit__in=["g", "ml", "pcs"]), name="chk_ingredient_base_unit")`

#### `MenuItem`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="menu_items")` | Scoped per kitchen |
| `name` | `CharField(max_length=150)` | Dish name (e.g. "Dal Rice Plate") |
| `price` | `DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)` | Optional |
| `is_active` | `BooleanField(default=True)` | Soft delete |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

#### `RecipeLine`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `menu_item` | `ForeignKey(MenuItem, on_delete=models.CASCADE, related_name="recipe_lines")` | Parent dish |
| `ingredient` | `ForeignKey(Ingredient, on_delete=models.PROTECT, related_name="recipe_lines")` | Required ingredient |
| `quantity_per_portion` | `DecimalField(max_digits=10, decimal_places=3)` | Must be `> 0` |
| `unit` | `CharField(max_length=8, choices=Unit.choices)` | `g`, `kg`, `ml`, `l`, `pcs` (compatible with `ingredient.default_unit`) |

- **Unique constraint:** `UniqueConstraint(fields=["menu_item", "ingredient"], name="uniq_recipe_dish_ingredient")`
- **Check constraint:** `CheckConstraint(condition=Q(quantity_per_portion__gt=0), name="chk_recipe_qty_positive")`
- **Index:** `Index(fields=["ingredient"], name="idx_recipe_ingredient")`

#### `StockItem`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="stock_items")` | Owning kitchen |
| `ingredient` | `ForeignKey(Ingredient, on_delete=models.PROTECT, related_name="stock_items")` | Stocked ingredient |
| `quantity` | `DecimalField(max_digits=10, decimal_places=3)` | Must be `>= 0`; auto-moves to `used` at `0` |
| `unit` | `CharField(max_length=8, choices=Unit.choices)` | `g`, `kg`, `ml`, `l`, `pcs` |
| `purchase_date` | `DateField()` | Defaults to today |
| `expiry_date` | `DateField()` | Defaults to `purchase_date + ingredient.shelf_life_days` |
| `status` | `CharField(max_length=16, choices=InventoryStatus.choices, default="available")` | `available`, `used`, `donated`, `expired` |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Check constraint:** `CheckConstraint(condition=Q(quantity__gte=0), name="chk_stock_qty_non_negative")`
- **Check constraint:** `CheckConstraint(condition=Q(expiry_date__gte=F("purchase_date")), name="chk_stock_expiry_after_purchase")`
- **Partial index:** `Index(fields=["expiry_date"], condition=Q(status="available"), name="idx_stock_available_expiry")`

#### `WasteLog`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="waste_logs")` | Owning kitchen |
| `ingredient` | `ForeignKey(Ingredient, on_delete=models.SET_NULL, null=True, blank=True, related_name="waste_logs")` | Set when wasting an ingredient |
| `menu_item` | `ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True, blank=True, related_name="waste_logs")` | Set when wasting a prepared dish |
| `quantity` | `DecimalField(max_digits=10, decimal_places=3)` | Must be `> 0` |
| `unit` | `CharField(max_length=8, choices=Unit.choices)` | `g`, `kg`, `ml`, `l`, `pcs` |
| `reason` | `CharField(max_length=20, choices=WasteReason.choices)` | `expired`, `over_cooked`, `spilled`, `returned` |
| `note` | `TextField(blank=True)` | Optional free-text note |
| `waste_date` | `DateField()` | Defaults to today |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Check constraint:** `CheckConstraint(condition=Q(quantity__gt=0), name="chk_waste_qty_positive")`
- **Check constraint:** `CheckConstraint(condition=Q(ingredient__isnull=False) | Q(menu_item__isnull=False), name="chk_waste_has_item")`

---

## App 3: `planner`

MealMind planning: daily sales logs, closed days, weekday-average prep suggestions/plans, and generated purchase lists.

### ER Diagram — `planner`

```mermaid
erDiagram
    PurchaseList ||--o{ PurchaseListLine : contains

    SalesEntry {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        bigint menu_item_id FK "kitchen.MenuItem"
        date sale_date
        integer portions_sold
        datetime updated_at
    }

    ClosedDay {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        date closed_date
        varchar note
    }

    PrepPlan {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        bigint menu_item_id FK "kitchen.MenuItem"
        date plan_date
        integer suggested_portions "nullable"
        integer chosen_portions
        varchar method
        text note
        datetime cooked_at "nullable"
        datetime created_at
    }

    PurchaseList {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        date list_date
        smallint days
        datetime created_at
    }

    PurchaseListLine {
        bigint id PK
        bigint purchase_list_id FK
        bigint ingredient_id FK "kitchen.Ingredient"
        decimal required_qty
        decimal in_stock_qty
        decimal quantity_to_buy
        varchar unit
        boolean is_bought
        datetime bought_at "nullable"
    }
```

### Models — `planner`

#### `SalesEntry`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="sales_entries")` | Owning kitchen |
| `menu_item` | `ForeignKey("kitchen.MenuItem", on_delete=models.CASCADE, related_name="sales_entries")` | Dish sold |
| `sale_date` | `DateField()` | Future dates refused in `clean()` / forms |
| `portions_sold` | `PositiveIntegerField(default=0)` | `>= 0` |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["organization", "menu_item", "sale_date"], name="uniq_sales_org_dish_date")`
- **Index:** `Index(fields=["organization", "menu_item", "sale_date"], name="idx_sales_lookup")`

#### `ClosedDay`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="closed_days")` | Owning kitchen |
| `closed_date` | `DateField()` | Skipped in 4-week weekday averages |
| `note` | `CharField(max_length=150, blank=True)` | Optional reason (e.g. "Holiday") |

- **Unique constraint:** `UniqueConstraint(fields=["organization", "closed_date"], name="uniq_closed_day_org_date")`

#### `PrepPlan`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="prep_plans")` | Owning kitchen |
| `menu_item` | `ForeignKey("kitchen.MenuItem", on_delete=models.CASCADE, related_name="prep_plans")` | Dish to prepare |
| `plan_date` | `DateField()` | Target prep date |
| `suggested_portions` | `PositiveIntegerField(null=True, blank=True)` | `None` if no prior sales exist for that weekday |
| `chosen_portions` | `PositiveIntegerField(default=0)` | Editable by owner before cooking |
| `method` | `CharField(max_length=20, choices=PrepMethod.choices, default="weekday_avg")` | `weekday_avg` (MVP), `ml` (Phase 2) |
| `note` | `TextField(blank=True)` | E.g. expiring-stock note ("Use paneer first") |
| `cooked_at` | `DateTimeField(null=True, blank=True)` | Set when marked cooked (deducts stock FEFO) |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["organization", "menu_item", "plan_date"], name="uniq_prep_org_dish_date")`

#### `PurchaseList`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="purchase_lists")` | Owning kitchen |
| `list_date` | `DateField()` | Start date covered by the list |
| `days` | `PositiveSmallIntegerField(default=1)` | 1 to 7 days |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Check constraint:** `CheckConstraint(condition=Q(days__gte=1) & Q(days__lte=7), name="chk_purchase_list_days_1_7")`

#### `PurchaseListLine`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `purchase_list` | `ForeignKey(PurchaseList, on_delete=models.CASCADE, related_name="lines")` | Parent list |
| `ingredient` | `ForeignKey("kitchen.Ingredient", on_delete=models.PROTECT, related_name="purchase_lines")` | Ingredient to buy |
| `required_qty` | `DecimalField(max_digits=10, decimal_places=3)` | Total recipe need across planned portions |
| `in_stock_qty` | `DecimalField(max_digits=10, decimal_places=3)` | Usable stock (not expiring before `list_date`) |
| `quantity_to_buy` | `DecimalField(max_digits=10, decimal_places=3)` | `max(required_qty - in_stock_qty, 0)` |
| `unit` | `CharField(max_length=8, choices=Unit.choices)` | Converted via `core/units.py` |
| `is_bought` | `BooleanField(default=False)` | Ticking adds a `StockItem` row |
| `bought_at` | `DateTimeField(null=True, blank=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["purchase_list", "ingredient"], name="uniq_purchase_line_ingredient")`
- **Check constraint:** `CheckConstraint(condition=Q(quantity_to_buy__gte=0), name="chk_purchase_qty_non_negative")`

---

## App 4: `donations`

Surplus Food Connector postings, food safety hour limits, one-time events, and individual food line items.

### ER Diagram — `donations`

```mermaid
erDiagram
    FoodCategory ||--o{ Donation : limits
    Event ||--o{ Donation : "event mode"
    Donation ||--o{ DonationItem : contains

    FoodCategory {
        bigint id PK
        varchar name UK
        decimal max_safe_hours
        boolean allowed
        text notes
    }

    Event {
        bigint id PK
        bigint organization_id FK "accounts.Organization"
        varchar event_type
        integer guest_count
        datetime ends_at
        datetime created_at
    }

    Donation {
        bigint id PK
        bigint donor_org_id FK "accounts.Organization"
        bigint posted_by_id FK "accounts.User (nullable)"
        bigint event_id FK "nullable"
        bigint source_stock_item_id FK "kitchen.StockItem (nullable)"
        bigint category_id FK
        varchar title
        boolean is_veg
        integer total_portions
        integer remaining_portions
        boolean allow_split
        datetime cooked_at
        datetime safe_until
        datetime pickup_deadline
        text address
        varchar area
        varchar pincode
        decimal latitude
        decimal longitude
        decimal search_radius_km
        varchar photo
        varchar allergens
        boolean confirmed_untouched
        boolean confirmed_covered
        boolean confirmed_no_alcohol
        varchar status
        text cancel_reason
        datetime created_at
        datetime updated_at
    }

    DonationItem {
        bigint id PK
        bigint donation_id FK
        varchar name
        decimal quantity
        varchar unit
    }
```

### Models — `donations`

#### `FoodCategory`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `name` | `CharField(max_length=80, unique=True)` | Unique name (e.g. "Cooked rice and curry"). Replaces old natural-key FK with integer ID |
| `max_safe_hours` | `DecimalField(max_digits=4, decimal_places=2)` | Admin-editable safe window at room temperature; must be `> 0` |
| `allowed` | `BooleanField(default=True)` | Set `False` for banned items (alcohol, open buffet, served plates) |
| `notes` | `TextField(blank=True)` | Source notes (FSSAI or reference from `docs/research/food_safety.md`) |

- **Check constraint:** `CheckConstraint(condition=Q(max_safe_hours__gt=0), name="chk_food_cat_hours_positive")`

#### `Event`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `organization` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="events")` | Hosting caterer / venue |
| `event_type` | `CharField(max_length=20, choices=EventType.choices)` | `wedding`, `party`, `corporate`, `religious`, `other` |
| `guest_count` | `PositiveIntegerField()` | Must be `> 0` |
| `ends_at` | `DateTimeField()` | Scheduled event end time (UTC) |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Check constraint:** `CheckConstraint(condition=Q(guest_count__gt=0), name="chk_event_guest_count_positive")`

#### `Donation`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `donor_org` | `ForeignKey("accounts.Organization", on_delete=models.PROTECT, related_name="donations")` | Donor business / event host |
| `posted_by` | `ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="posted_donations")` | `SET_NULL` keeps history as "deleted user" on account deletion |
| `event` | `ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True, related_name="donations")` | Optional; enables event mode (split on, 10 km immediately) |
| `source_stock_item` | `ForeignKey("kitchen.StockItem", on_delete=models.SET_NULL, null=True, blank=True, related_name="donations")` | MealMind bridge link |
| `category` | `ForeignKey(FoodCategory, on_delete=models.PROTECT, related_name="donations")` | Must reference an allowed `FoodCategory` |
| `title` | `CharField(max_length=160)` | Short summary |
| `is_veg` | `BooleanField(default=True)` | Veg / non-veg filter |
| `total_portions` | `PositiveIntegerField()` | Must be `> 0` |
| `remaining_portions` | `PositiveIntegerField()` | Between `0` and `total_portions` |
| `allow_split` | `BooleanField(default=False)` | Defaults `True` for event donations |
| `cooked_at` | `DateTimeField()` | UTC |
| `safe_until` | `DateTimeField()` | Computed: `cooked_at + category.max_safe_hours` |
| `pickup_deadline` | `DateTimeField()` | Must be `> cooked_at` and `<= safe_until` |
| `address` | `TextField()` | Exact pickup address — hidden until claim confirmed |
| `area` | `CharField(max_length=100)` | Publicly shown before claim |
| `pincode` | `CharField(max_length=6)` | `RegexValidator(r"^\d{6}$")` |
| `latitude` | `DecimalField(max_digits=9, decimal_places=6)` | Rounded to ~1 km for pre-claim map markers |
| `longitude` | `DecimalField(max_digits=9, decimal_places=6)` | Rounded to ~1 km for pre-claim map markers |
| `search_radius_km` | `DecimalField(max_digits=5, decimal_places=2, default=3)` | 3 km (0–15 min) → 5 km (15–30 min) → 10 km (30+ min); 10 km immediately for events |
| `photo` | `ImageField(upload_to="donations/%Y/%m/", blank=True)` | Optional JPG/PNG, 3 MB max, resized to 1200 px wide (Pillow) |
| `allergens` | `CharField(max_length=255, blank=True)` | Optional comma-separated allergens (e.g. `dairy, cashews`) |
| `confirmed_untouched` | `BooleanField(default=False)` | Donor safety checkbox (must be `True` in `clean()`) |
| `confirmed_covered` | `BooleanField(default=False)` | Donor safety checkbox (must be `True` in `clean()`) |
| `confirmed_no_alcohol` | `BooleanField(default=False)` | Donor safety checkbox (must be `True` in `clean()`) |
| `status` | `CharField(max_length=16, choices=DonationStatus.choices, default="posted")` | Validated transition table in `clean()` / service |
| `cancel_reason` | `TextField(blank=True)` | Required when donor cancels |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Check constraints:**
  - `CheckConstraint(condition=Q(total_portions__gt=0), name="chk_donation_total_positive")`
  - `CheckConstraint(condition=Q(remaining_portions__gte=0) & Q(remaining_portions__lte=F("total_portions")), name="chk_donation_remaining_range")`
  - `CheckConstraint(condition=Q(pickup_deadline__gt=F("cooked_at")), name="chk_donation_deadline_after_cooked")`
  - `CheckConstraint(condition=Q(safe_until__gt=F("cooked_at")), name="chk_donation_safe_after_cooked")`
  - `CheckConstraint(condition=Q(pickup_deadline__lte=F("safe_until")), name="chk_donation_deadline_within_safe")`
  - `CheckConstraint(condition=Q(latitude__gte=-90) & Q(latitude__lte=90), name="chk_donation_lat_range")`
  - `CheckConstraint(condition=Q(longitude__gte=-180) & Q(longitude__lte=180), name="chk_donation_lng_range")`
- **Indexes:**
  - `Index(fields=["status", "pickup_deadline"], name="idx_donation_status_deadline")`
  - `Index(fields=["safe_until"], name="idx_donation_safe_until")`
  - `Index(fields=["latitude", "longitude"], name="idx_donation_lat_lng")`

**Allowed status transitions** (enforced in code — any other move raises `ValidationError`):
- `posted` → `claimed` | `expired` | `cancelled`
- `claimed` → `picked_up` | `cancelled`
- `picked_up` → `completed`
- `completed`, `expired`, `cancelled` → terminal (no further moves)

#### `DonationItem`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `donation` | `ForeignKey(Donation, on_delete=models.CASCADE, related_name="items")` | Parent listing |
| `name` | `CharField(max_length=120)` | Food item name |
| `quantity` | `DecimalField(max_digits=10, decimal_places=3)` | Must be `> 0` |
| `unit` | `CharField(max_length=16)` | E.g. `plates`, `kg`, `l`, `pcs`, `trays` |

- **Check constraint:** `CheckConstraint(condition=Q(quantity__gt=0), name="chk_donation_item_qty_positive")`

---

## App 5: `claims`

Receiver claims (with transactional row locking), pickups with handover codes, post-delivery ratings, and alert deduplication.

### ER Diagram — `claims`

```mermaid
erDiagram
    Claim ||--o| Pickup : creates

    Claim {
        bigint id PK
        bigint donation_id FK "donations.Donation"
        bigint receiver_id FK "accounts.Organization"
        bigint claimed_by_id FK "accounts.User (nullable)"
        integer portions_claimed
        varchar pickup_method
        datetime pickup_slot_start "nullable"
        datetime pickup_slot_end "nullable"
        boolean confirmed_safe_handling
        varchar status
        datetime created_at
        datetime updated_at
    }

    Pickup {
        bigint id PK
        bigint claim_id FK, UK
        bigint volunteer_id FK "accounts.User (nullable)"
        varchar handover_code
        varchar photo
        boolean checked_packed_sealed
        boolean checked_temp_hygiene
        boolean checked_quantity_match
        datetime picked_up_at "nullable"
        datetime delivered_at "nullable"
        datetime donor_confirmed_at "nullable"
        datetime receiver_confirmed_at "nullable"
        datetime created_at
    }

    Rating {
        bigint id PK
        bigint donation_id FK "donations.Donation"
        bigint from_user_id FK "accounts.User"
        bigint to_user_id FK "accounts.User"
        smallint stars
        text comment
        datetime created_at
    }

    AlertSent {
        bigint id PK
        bigint donation_id FK "donations.Donation"
        bigint receiver_id FK "accounts.Organization"
        decimal radius_km
        datetime sent_at
    }
```

### Models — `claims`

#### `Claim`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `donation` | `ForeignKey("donations.Donation", on_delete=models.CASCADE, related_name="claims")` | Row-locked with `select_for_update()` during claim |
| `receiver` | `ForeignKey("accounts.Organization", on_delete=models.PROTECT, related_name="claims")` | Verified receiver organization |
| `claimed_by` | `ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="claims_made")` | Acting user |
| `portions_claimed` | `PositiveIntegerField()` | Must be `> 0`; full only if `donation.allow_split=False`; respects `receiver.daily_capacity` |
| `pickup_method` | `CharField(max_length=20, choices=PickupMethod.choices, default="self_pickup")` | `self_pickup` or `volunteer` |
| `pickup_slot_start` | `DateTimeField(null=True, blank=True)` | Optional chosen pickup window start (UTC) |
| `pickup_slot_end` | `DateTimeField(null=True, blank=True)` | Optional chosen pickup window end (UTC); must be `> pickup_slot_start` |
| `confirmed_safe_handling` | `BooleanField(default=False)` | Receiver safety pledge (must be `True` in `clean()`) |
| `status` | `CharField(max_length=16, choices=ClaimStatus.choices, default="accepted")` | `accepted`, `cancelled`, `no_show` |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `updated_at` | `DateTimeField(auto_now=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["donation", "receiver"], name="uniq_claim_donation_receiver")` (one claim per receiver per donation)
- **Check constraints:**
  - `CheckConstraint(condition=Q(portions_claimed__gt=0), name="chk_claim_portions_positive")`
  - `CheckConstraint(condition=(Q(pickup_slot_start__isnull=True) & Q(pickup_slot_end__isnull=True)) | (Q(pickup_slot_start__isnull=False) & Q(pickup_slot_end__isnull=False) & Q(pickup_slot_end__gt=F("pickup_slot_start"))), name="chk_claim_slot_order")`
- **Index:** `Index(fields=["donation"], name="idx_claim_donation")`

#### `Pickup`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `claim` | `OneToOneField(Claim, on_delete=models.CASCADE, related_name="pickup")` | Enforces one pickup per claim (`UNIQUE(claim_id)`) |
| `volunteer` | `ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="volunteer_pickups")` | Optional assigned volunteer |
| `handover_code` | `CharField(max_length=12)` | Revealed to claimer/volunteer after claim confirmation (e.g. 4-digit PIN) |
| `photo` | `ImageField(upload_to="pickups/%Y/%m/", blank=True)` | Packed-trays handover photo (JPG/PNG; required when confirming pickup) |
| `checked_packed_sealed` | `BooleanField(default=False)` | Quality check: food is packed and sealed |
| `checked_temp_hygiene` | `BooleanField(default=False)` | Quality check: temperature and hygiene are fine |
| `checked_quantity_match` | `BooleanField(default=False)` | Quality check: quantity matches claimed portions |
| `picked_up_at` | `DateTimeField(null=True, blank=True)` | UTC |
| `delivered_at` | `DateTimeField(null=True, blank=True)` | UTC |
| `donor_confirmed_at` | `DateTimeField(null=True, blank=True)` | UTC |
| `receiver_confirmed_at` | `DateTimeField(null=True, blank=True)` | UTC |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Index:** `Index(fields=["volunteer"], name="idx_pickup_volunteer")`

#### `Rating`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `donation` | `ForeignKey("donations.Donation", on_delete=models.CASCADE, related_name="ratings")` | Completed donation |
| `from_user` | `ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="ratings_given")` | Rater |
| `to_user` | `ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="ratings_received")` | Ratee |
| `stars` | `PositiveSmallIntegerField()` | 1 to 5 |
| `comment` | `TextField(blank=True)` | Optional feedback |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["donation", "from_user", "to_user"], name="uniq_rating_donation_pair")`
- **Check constraint:** `CheckConstraint(condition=~Q(from_user=F("to_user")), name="chk_rating_no_self")`
- **Check constraint:** `CheckConstraint(condition=Q(stars__gte=1) & Q(stars__lte=5), name="chk_rating_stars_1_5")`

#### `AlertSent`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `donation` | `ForeignKey("donations.Donation", on_delete=models.CASCADE, related_name="alerts_sent")` | Alerted listing |
| `receiver` | `ForeignKey("accounts.Organization", on_delete=models.CASCADE, related_name="alerts_received")` | Receiver org alerted |
| `radius_km` | `DecimalField(max_digits=5, decimal_places=2)` | Radius tier when alert fired (3, 5, or 10 km) |
| `sent_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Unique constraint:** `UniqueConstraint(fields=["donation", "receiver"], name="uniq_alert_donation_receiver")` (guarantees a receiver is never alerted twice for the same donation)

---

## App 6: `core`

Shared platform models: in-app/email notifications, per-type email preferences, user complaints, and admin/status audit logs. (Also houses `core/units.py`, `core/geo.py`, and shared template filters.)

> **No `device_tokens` table:** Push notification tokens from the earlier schema are omitted because MVP uses `in_app` and `email` channels only.

### ER Diagram — `core`

```mermaid
erDiagram
    Notification {
        bigint id PK
        bigint user_id FK "accounts.User"
        varchar notification_type
        varchar channel
        varchar title
        text body
        varchar link
        boolean is_read
        datetime created_at
    }

    NotificationPreference {
        bigint id PK
        bigint user_id FK "accounts.User"
        varchar notification_type
        boolean email_enabled
        boolean in_app_enabled
    }

    Complaint {
        bigint id PK
        bigint raised_by_id FK "accounts.User"
        bigint donation_id FK "donations.Donation (nullable)"
        varchar reason
        text details
        varchar photo
        varchar status
        text admin_reply
        datetime created_at
        datetime resolved_at "nullable"
    }

    AuditLog {
        bigint id PK
        bigint actor_id FK "accounts.User (nullable)"
        varchar action
        varchar entity_type
        varchar entity_id
        json old_value "nullable"
        json new_value "nullable"
        datetime created_at
    }
```

### Models — `core`

#### `Notification`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notifications")` | Recipient |
| `notification_type` | `CharField(max_length=40)` | E.g. `account_approved`, `new_food_nearby`, `claim_created`, `stock_expired`, `pickup_reminder` |
| `channel` | `CharField(max_length=16, choices=NotifyChannel.choices, default="in_app")` | `email`, `in_app` (MVP); `sms`, `push` reserved for later |
| `title` | `CharField(max_length=160)` | Short heading |
| `body` | `TextField()` | Message content |
| `link` | `CharField(max_length=255, blank=True)` | Relative app URL |
| `is_read` | `BooleanField(default=False)` | Inbox read flag |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Index:** `Index(fields=["user", "is_read", "created_at"], name="idx_notification_inbox")`

#### `NotificationPreference`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notification_preferences")` | Account owner |
| `notification_type` | `CharField(max_length=40)` | Matches `Notification.notification_type` |
| `email_enabled` | `BooleanField(default=True)` | User toggles email per type |
| `in_app_enabled` | `BooleanField(default=True)` | Always `True` in MVP |

- **Unique constraint:** `UniqueConstraint(fields=["user", "notification_type"], name="uniq_notif_pref_user_type")`

#### `Complaint`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `raised_by` | `ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="complaints")` | Reporter |
| `donation` | `ForeignKey("donations.Donation", on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")` | Optional related donation |
| `reason` | `CharField(max_length=120)` | Short category/reason |
| `details` | `TextField()` | Full description |
| `photo` | `ImageField(upload_to="complaints/%Y/%m/", blank=True)` | Optional evidence photo |
| `status` | `CharField(max_length=16, choices=ComplaintStatus.choices, default="open")` | `open`, `in_review`, `resolved`, `rejected` |
| `admin_reply` | `TextField(blank=True)` | Admin resolution message |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |
| `resolved_at` | `DateTimeField(null=True, blank=True)` | UTC |

#### `AuditLog`
| Field | Django Field | Rules / Notes |
|---|---|---|
| `id` | `BigAutoField` | Primary key |
| `actor` | `ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")` | User/admin who performed the action |
| `action` | `CharField(max_length=80)` | E.g. `approve_user`, `reject_org`, `suspend_user`, `donation_status_change`, `update_food_category` |
| `entity_type` | `CharField(max_length=60)` | Model/app label (e.g. `accounts.User`) |
| `entity_id` | `CharField(max_length=40)` | Record ID as string |
| `old_value` | `JSONField(null=True, blank=True)` | Previous values snapshot |
| `new_value` | `JSONField(null=True, blank=True)` | Updated values snapshot |
| `created_at` | `DateTimeField(auto_now_add=True)` | UTC |

- **Index:** `Index(fields=["entity_type", "entity_id"], name="idx_audit_entity")`
- **Index:** `Index(fields=["created_at"], name="idx_audit_created_at")`

---

## Django `TextChoices` Reference

| Choice Class | App | Values |
|---|---|---|
| `Role` | `accounts` | `food_business`, `event_donor`, `receiver`, `volunteer`, `admin` |
| `AccountStatus` | `accounts` | `pending`, `active`, `rejected`, `suspended` |
| `OrgType` | `accounts` | `restaurant`, `bar`, `dhaba`, `cafe`, `bakery`, `hotel`, `cloud_kitchen`, `stall`, `caterer`, `event_host`, `ngo`, `shelter`, `orphanage`, `community_kitchen` |
| `VehicleType` | `accounts` | `none`, `cycle`, `bike`, `car` |
| `DocumentType` | `accounts` | `license`, `ngo_registration`, `id_proof`, `venue_photo`, `other` |
| `IngredientCategory` | `kitchen` | `grain`, `pulse`, `vegetable`, `fruit`, `dairy`, `meat`, `spice`, `oil`, `nut`, `other` |
| `Unit` | `kitchen` / `core` | `g`, `kg`, `ml`, `l`, `pcs` |
| `InventoryStatus` | `kitchen` | `available`, `used`, `donated`, `expired` |
| `WasteReason` | `kitchen` | `expired`, `over_cooked`, `spilled`, `returned` |
| `PrepMethod` | `planner` | `weekday_avg`, `ml` |
| `EventType` | `donations` | `wedding`, `party`, `corporate`, `religious`, `other` |
| `DonationStatus` | `donations` | `posted`, `claimed`, `picked_up`, `completed`, `expired`, `cancelled` |
| `ClaimStatus` | `claims` | `accepted`, `cancelled`, `no_show` |
| `PickupMethod` | `claims` | `self_pickup`, `volunteer` |
| `NotifyChannel` | `core` | `email`, `in_app`, `sms` *(later)*, `push` *(later)* |
| `ComplaintStatus` | `core` | `open`, `in_review`, `resolved`, `rejected` |

---

## All Constraints Summary (Database + `clean()`)

Every constraint from the original schema is preserved and mapped to Django 5.2:

| Rule | Model | Enforcement |
|---|---|---|
| Unique contact details | `accounts.User` | `email` `unique=True`, `phone` `unique=True` |
| One role row per user and role | `accounts.UserRole` | `UniqueConstraint(fields=["user", "role"])` |
| Valid 6-digit pincode | `accounts.Organization`, `donations.Donation` | `RegexValidator(r"^\d{6}$")` |
| Valid lat/lng coordinates | `accounts.Organization`, `accounts.VolunteerProfile`, `donations.Donation` | `CheckConstraint` (`latitude` in `[-90, 90]`, `longitude` in `[-180, 180]`) |
| Volunteer radius > 0 | `accounts.VolunteerProfile` | `CheckConstraint(condition=Q(radius_km__gt=0))` |
| Email code attempt limit | `accounts.EmailCode` | `CheckConstraint(condition=Q(attempts__lte=5))` |
| Unique ingredient name | `kitchen.Ingredient` | `name` `unique=True` |
| Ingredient base unit only | `kitchen.Ingredient` | `CheckConstraint(condition=Q(default_unit__in=["g", "ml", "pcs"]))` |
| Dish uses an ingredient once | `kitchen.RecipeLine` | `UniqueConstraint(fields=["menu_item", "ingredient"])` |
| Recipe quantity positive | `kitchen.RecipeLine` | `CheckConstraint(condition=Q(quantity_per_portion__gt=0))` |
| Stock quantity non-negative | `kitchen.StockItem` | `CheckConstraint(condition=Q(quantity__gte=0))` |
| Stock expiry on/after purchase | `kitchen.StockItem` | `CheckConstraint(condition=Q(expiry_date__gte=F("purchase_date")))` |
| Waste log has item & qty > 0 | `kitchen.WasteLog` | `CheckConstraint(condition=Q(quantity__gt=0))`, `CheckConstraint(condition=Q(ingredient__isnull=False) \| Q(menu_item__isnull=False))` |
| One sales row per org, dish, day | `planner.SalesEntry` | `UniqueConstraint(fields=["organization", "menu_item", "sale_date"])` |
| One closed day per org, day | `planner.ClosedDay` | `UniqueConstraint(fields=["organization", "closed_date"])` |
| One prep plan per org, dish, day | `planner.PrepPlan` | `UniqueConstraint(fields=["organization", "menu_item", "plan_date"])` |
| Purchase list window 1–7 days | `planner.PurchaseList` | `CheckConstraint(condition=Q(days__gte=1) & Q(days__lte=7))` |
| Purchase quantity never negative | `planner.PurchaseListLine` | `CheckConstraint(condition=Q(quantity_to_buy__gte=0))` |
| Unique ingredient per purchase list | `planner.PurchaseListLine` | `UniqueConstraint(fields=["purchase_list", "ingredient"])` |
| Unique food category & hours > 0 | `donations.FoodCategory` | `name` `unique=True`, `CheckConstraint(condition=Q(max_safe_hours__gt=0))` |
| Valid food category on donation | `donations.Donation` | `ForeignKey(FoodCategory, on_delete=models.PROTECT)` (+ `clean()` checks `category.allowed`) |
| Event guest count > 0 | `donations.Event` | `CheckConstraint(condition=Q(guest_count__gt=0))` |
| Total portions > 0 | `donations.Donation` | `CheckConstraint(condition=Q(total_portions__gt=0))` |
| Remaining portions in `[0, total]` | `donations.Donation` | `select_for_update()` row lock + `CheckConstraint(condition=Q(remaining_portions__gte=0) & Q(remaining_portions__lte=F("total_portions")))` |
| Deadline after cooked time | `donations.Donation` | `CheckConstraint(condition=Q(pickup_deadline__gt=F("cooked_at")))` |
| Safe window after cooked time | `donations.Donation` | `CheckConstraint(condition=Q(safe_until__gt=F("cooked_at")))` |
| Deadline not after safe time | `donations.Donation` | `CheckConstraint(condition=Q(pickup_deadline__lte=F("safe_until")))` + `clean()` |
| Safety checkboxes confirmed | `donations.Donation` | `clean()` requires `confirmed_untouched`, `confirmed_covered`, `confirmed_no_alcohol` |
| One claim per receiver per donation | `claims.Claim` | `UniqueConstraint(fields=["donation", "receiver"])` |
| Claimed portions > 0 | `claims.Claim` | `CheckConstraint(condition=Q(portions_claimed__gt=0))` |
| Valid pickup time slot | `claims.Claim` | `CheckConstraint` (`pickup_slot_start` & `pickup_slot_end` both null or `end > start`) |
| Safe handling pledge confirmed | `claims.Claim` | `clean()` requires `confirmed_safe_handling=True` |
| One pickup per claim | `claims.Pickup` | `OneToOneField(Claim)` |
| Pickup handover proof & checks | `claims.Pickup` | `clean()` on pickup confirm requires `photo` and all 3 `checked_*` booleans `True` |
| No self-rating | `claims.Rating` | `CheckConstraint(condition=~Q(from_user=F("to_user")))` |
| One rating per pair per donation | `claims.Rating` | `UniqueConstraint(fields=["donation", "from_user", "to_user"])` |
| Stars range 1–5 | `claims.Rating` | `CheckConstraint(condition=Q(stars__gte=1) & Q(stars__lte=5))` |
| No duplicate food alerts | `claims.AlertSent` | `UniqueConstraint(fields=["donation", "receiver"])` |
| One notif preference per user/type | `core.NotificationPreference` | `UniqueConstraint(fields=["user", "notification_type"])` |

---

## Indexes Summary

| Model / Columns | Type | Why |
|---|---|---|
| `Organization(latitude, longitude)` | B-tree | Fast bounding-box pre-filter before Haversine (`core/geo.py`) |
| `VolunteerProfile(home_latitude, home_longitude)` | B-tree | Fast nearby volunteer lookup |
| `Donation(latitude, longitude)` | B-tree | Fast nearby donation queries |
| `Donation(status, pickup_deadline)` | B-tree | Fast `expire_donations` scheduled command |
| `Donation(safe_until)` | B-tree | Fast food safety enforcement |
| `StockItem(expiry_date)` where `status="available"` | Partial B-tree | Fast `expire_stock` and "Use it or donate it" queries |
| `SalesEntry(organization, menu_item, sale_date)` | B-tree (unique) | Fast 4-week weekday average for prep suggestions |
| `RecipeLine(ingredient)` | B-tree | Fast "which dishes use X" lookup |
| `Claim(donation)` | B-tree | Fast claim lookup per donation |
| `Pickup(volunteer)` | B-tree | Fast volunteer task list |
| `AlertSent(donation, receiver)` | B-tree (unique) | Guarantees idempotent alerts in `send_food_alerts` |
| `Notification(user, is_read, created_at)` | B-tree | Fast notification bell and inbox |
| `AuditLog(entity_type, entity_id)` & `(created_at)` | B-tree | Fast admin audit history filtering |

---

## How the MealMind Bridge & Claims Locking Work in Django

### 1. Expiring ingredient → Donation
When an owner taps **"Donate"** on a `StockItem`, the post-food form opens pre-filled. Saving creates a `Donation` with `source_stock_item=stock_item` and updates `stock_item.status = StockItem.Status.DONATED` inside one transaction.

### 2. End-of-day leftovers → Donation or WasteLog
For each dish: `left = prepared - sold`. Depending on the owner's choice:
- **Donate:** opens the pre-filled post-food form to create a `Donation`.
- **Waste:** creates a `WasteLog` row (`reason`, `quantity`, `unit`, `menu_item`).
- **Keep:** no record written.

### 3. Purchase list calculation
Using `core/units.py` (converts `g`↔`kg`, `ml`↔`l`; refuses `g`↔`ml` or `pcs`↔`g`):
```python
quantity_to_buy = max(required_qty - in_stock_qty, Decimal("0"))
```
where `required_qty` = sum of `chosen_portions * recipe_line.quantity_per_portion` and `in_stock_qty` excludes expired stock and stock expiring before the target date.

### 4. Concurrent claim locking (`claims`)
```python
from django.db import transaction
from django.utils import timezone

with transaction.atomic():
    donation = Donation.objects.select_for_update().get(pk=donation_id)
    now = timezone.now()
    if donation.status not in (Donation.Status.POSTED, Donation.Status.CLAIMED):
        raise ValidationError("Donation is no longer available.")
    if now >= donation.pickup_deadline or now >= donation.safe_until:
        raise ValidationError("Donation has expired.")
    if not donation.allow_split and portions != donation.remaining_portions:
        raise ValidationError("Partial claims are not allowed for this listing.")
    if portions > donation.remaining_portions:
        raise ValidationError("Not enough portions remaining.")

    claim = Claim.objects.create(
        donation=donation,
        receiver=receiver_org,
        claimed_by=user,
        portions_claimed=portions,
    )
    Pickup.objects.create(claim=claim, handover_code=generate_handover_code())
    donation.remaining_portions -= portions
    donation.status = Donation.Status.CLAIMED
    donation.save(update_fields=["remaining_portions", "status", "updated_at"])
```

### 5. Impact metrics (no separate table)
Computed directly from completed claims/pickups:
- **Meals saved** = sum of `Claim.portions_claimed` where `donation.status == "completed"` and `claim.status == "accepted"`.
- **Kg rescued** = `meals_saved * settings.KG_PER_PORTION` (default `0.4`).
