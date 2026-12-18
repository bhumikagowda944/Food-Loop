# FoodLoop Database Schema

## 1. Introduction

FoodLoop is a food-management and food-redistribution platform. It helps donors manage grocery items, use ingredients in meal planning, and share surplus food with verified collectors such as NGOs.

This document explains the database design shown in the **FoodLoop Database Schema** diagrams. It covers the Django app structure, entity relationships, table definitions, surplus-listing lifecycle, end-to-end workflow, claim transaction process, and role-based permissions.

### Main objectives

- Maintain user accounts and collector verification details.
- Track grocery items, quantities, and expiry dates.
- Support recipes and weekly meal planning.
- Allow donors to publish surplus food listings.
- Allow verified collectors to claim and collect available listings.
- Notify users about relevant listing and claim events.
- Enforce role-based access to the data.

## 2. Database at a Glance

The schema contains **nine tables** organized into four Django apps.

| Django app | Tables | Responsibility |
|---|---|---|
| `accounts` | `User`, `CollectorProfile` | User accounts, roles, and collector verification |
| `groceries` | `GroceryItem` | Grocery inventory and expiry tracking |
| `meals` | `Recipe`, `RecipeIngredient`, `MealPlan` | Recipes, their ingredients, and meal schedules |
| `surplus` | `SurplusListing`, `Claim`, `Notification` | Food donations, collection claims, and notifications |

```mermaid
flowchart TB
  A[accounts app] --> U[User]
  A --> CP[CollectorProfile]
  G[groceries app] --> GI[GroceryItem]
  M[meals app] --> R[Recipe]
  M --> RI[RecipeIngredient]
  M --> MP[MealPlan]
  S[surplus app] --> SL[SurplusListing]
  S --> C[Claim]
  S --> N[Notification]
  U --> CP
  U --> GI
  U --> MP
  U --> SL
  U --> C
  U --> N
  R --> RI
  R --> MP
  GI --> SL
  SL --> C
  SL --> N
```

**How to read the overview:** Each box represents a database table. The lines show how records are related. The diagram uses `1` for one, `0..1` for zero or one, and `0..*` for zero or many. A dashed relationship indicates an additional relationship between tables.

## 3. Entity Relationship Diagram (ERD)

> **GitHub preview:** The ERD below is written in Mermaid. GitHub renders it as a visual diagram when you open `Schema.md` and select **Preview** (or view the file normally). No separate image files are needed.

The ERD identifies the primary key (PK), foreign key (FK), unique key (UK), and relationships between the nine tables.

```mermaid
erDiagram
    User {
        BIGINT id PK
        VARCHAR name
        VARCHAR email UK
        VARCHAR password
        VARCHAR role
        VARCHAR location
        BOOLEAN is_active
        DATETIME created_at
    }
    CollectorProfile {
        BIGINT id PK
        BIGINT user_id FK,UK
        VARCHAR organisation_name
        VARCHAR registration_no
        BOOLEAN is_verified
        BIGINT verified_by FK
        DATETIME verified_at
    }
    GroceryItem {
        BIGINT id PK
        BIGINT user_id FK
        VARCHAR name
        DECIMAL quantity
        VARCHAR unit
        DATE expiry_date
        DATETIME added_on
    }
    Recipe {
        BIGINT id PK
        VARCHAR title UK
        TEXT instructions
        INT prep_time_min
    }
    RecipeIngredient {
        BIGINT id PK
        BIGINT recipe_id FK
        VARCHAR ingredient_name
        DECIMAL quantity
        VARCHAR unit
    }
    MealPlan {
        BIGINT id PK
        BIGINT user_id FK
        BIGINT recipe_id FK
        DATE date
        VARCHAR meal_type
    }
    SurplusListing {
        BIGINT id PK
        BIGINT donor_id FK
        BIGINT grocery_item_id FK
        VARCHAR food_name
        DECIMAL quantity
        VARCHAR unit
        VARCHAR pickup_address
        DATETIME best_before
        VARCHAR status
        DATETIME posted_at
    }
    Claim {
        BIGINT id PK
        BIGINT listing_id FK,UK
        BIGINT collector_id FK
        DATETIME claimed_at
        DATETIME collected_at
    }
    Notification {
        BIGINT id PK
        BIGINT user_id FK
        BIGINT listing_id FK
        VARCHAR message
        BOOLEAN is_read
        DATETIME created_at
    }
    User ||--o| CollectorProfile : has
    User ||--o{ GroceryItem : owns
    User ||--o{ MealPlan : creates
    User ||--o{ SurplusListing : donates
    User ||--o{ Claim : makes
    User ||--o{ Notification : receives
    User o|--o{ CollectorProfile : verifies
    Recipe ||--o{ RecipeIngredient : contains
    Recipe ||--o{ MealPlan : selected_in
    GroceryItem o|--o{ SurplusListing : may_supply
    SurplusListing ||--o| Claim : has
    SurplusListing o|--o{ Notification : relates_to
```

### 3.1 Relationship explanations

| Parent table | Related table | Relationship / meaning |
|---|---|---|
| `User` | `CollectorProfile` | A user may have a collector profile; the profile belongs to a user. |
| `User` | `GroceryItem` | A user owns grocery items. |
| `User` | `SurplusListing` | A user acts as the donor who posts surplus listings. |
| `GroceryItem` | `SurplusListing` | A surplus listing may refer to the grocery item it came from. |
| `User` | `MealPlan` | A user creates meal-plan entries. |
| `Recipe` | `MealPlan` | A meal-plan entry selects a recipe. |
| `Recipe` | `RecipeIngredient` | A recipe contains ingredient records. |
| `SurplusListing` | `Claim` | A claim records a collector's claim on a listing. |
| `User` | `Claim` | A collector user is associated with a claim. |
| `User` | `Notification` | A user receives notifications. |
| `SurplusListing` | `Notification` | A notification may refer to a related listing. |
| `User` | `CollectorProfile` (verification) | An admin user may verify a collector profile. |

The exact foreign-key columns and delete rules are listed in the table definitions below.

## 4. Django Application Structure

The project separates its models into four Django apps. This keeps account management, grocery inventory, meal planning, and food redistribution responsibilities organized.

```mermaid
flowchart LR
  subgraph accounts
    U[User]
    CP[CollectorProfile]
  end
  subgraph groceries
    GI[GroceryItem]
  end
  subgraph meals
    R[Recipe]
    RI[RecipeIngredient]
    MP[MealPlan]
  end
  subgraph surplus
    SL[SurplusListing]
    C[Claim]
    N[Notification]
  end
  U --> CP
  U --> GI
  U --> MP
  R --> RI
  R --> MP
  U --> SL
  GI --> SL
  SL --> C
  U --> C
  U --> N
  SL --> N
```

### 4.1 `accounts`

Contains:
- `User` — the main account record for donors, collectors, and administrators.
- `CollectorProfile` — organization and verification information for a collector.

### 4.2 `groceries`

Contains:
- `GroceryItem` — grocery name, quantity, unit, expiry date, and the user who owns the item.

### 4.3 `meals`

Contains:
- `Recipe` — recipe title, instructions, and preparation time.
- `RecipeIngredient` — ingredients and quantities required by a recipe.
- `MealPlan` — the recipe scheduled by a user for a particular date and meal type.

### 4.4 `surplus`

Contains:
- `SurplusListing` — food offered by a donor, including quantity, pickup address, best-before time, and status.
- `Claim` — a collector's claim and collection timestamps.
- `Notification` — messages delivered to users about relevant events.

**App dependency overview:** The `accounts` app is central because user records are referenced by the grocery, meal, and surplus apps. The `surplus` app also references grocery items and connects donors, collectors, claims, and notifications.

## 5. Table Structures

The following sections describe the columns, data types, keys, and constraints represented in the schema diagrams.

### 5.1 `User`

Stores the main account information for every platform user.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `name` | VARCHAR(100) | NOT NULL |
| `email` | VARCHAR(254) | NOT NULL; UNIQUE |
| `password` | VARCHAR(128) | NOT NULL; stored hashed |
| `role` | VARCHAR(10) | NOT NULL; donor, collector, or admin |
| `location` | VARCHAR(150) | NOT NULL |
| `is_active` | BOOLEAN | DEFAULT TRUE |
| `created_at` | DATETIME | Automatically set to the current time |

**Purpose:** The `User` table is the central account table. Its role determines which platform actions and records a user can access.

### 5.2 `CollectorProfile`

Stores additional information for users registered as collectors or organizations.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `user_id` | BIGINT | Foreign key to `User`; UNIQUE; CASCADE |
| `organisation_name` | VARCHAR(150) | NOT NULL |
| `registration_no` | VARCHAR(50) | NULL allowed |
| `is_verified` | BOOLEAN | DEFAULT FALSE |
| `verified_by` | BIGINT | Foreign key to `User` (admin); NULL allowed; SET NULL |
| `verified_at` | DATETIME | NULL allowed |

**Purpose:** Stores collector organization details and the result of the administrator's verification process. The unique `user_id` means a user can have at most one collector profile.

### 5.3 `GroceryItem`

Stores grocery items entered by a user.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `user_id` | BIGINT | Foreign key to `User`; CASCADE |
| `name` | VARCHAR(100) | NOT NULL |
| `quantity` | DECIMAL(8,2) | CHECK quantity > 0 |
| `unit` | VARCHAR(20) | DEFAULT `pcs` |
| `expiry_date` | DATE | NOT NULL |
| `added_on` | DATETIME | Automatically set to the current time |

**Index:** `(user_id, expiry_date)` supports finding a user's items by expiry date.

**Purpose:** Helps users maintain an inventory and identify items that are nearing expiry.

### 5.4 `Recipe`

Stores recipes that users can use when planning meals.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `title` | VARCHAR(150) | NOT NULL; UNIQUE |
| `instructions` | TEXT | NOT NULL |
| `prep_time_min` | INT | CHECK preparation time > 0 |

**Purpose:** Provides reusable recipe information for meal planning and ingredient suggestions.

### 5.5 `RecipeIngredient`

Stores the ingredients associated with each recipe.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `recipe_id` | BIGINT | Foreign key to `Recipe`; CASCADE |
| `ingredient_name` | VARCHAR(100) | NOT NULL |
| `quantity` | DECIMAL(8,2) | CHECK quantity > 0 |
| `unit` | VARCHAR(20) | NOT NULL |

**Unique constraint:** `(recipe_id, ingredient_name)` prevents the same ingredient from being entered more than once for the same recipe.

**Purpose:** Represents the one-to-many relationship between a recipe and its ingredient rows.

### 5.6 `MealPlan`

Stores the meals scheduled by users.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `user_id` | BIGINT | Foreign key to `User`; CASCADE |
| `recipe_id` | BIGINT | Foreign key to `Recipe`; RESTRICT |
| `date` | DATE | NOT NULL |
| `meal_type` | VARCHAR(10) | breakfast, lunch, or dinner |

**Unique constraint:** `(user_id, date, meal_type)` prevents a user from creating duplicate entries for the same meal slot on the same date.

**Purpose:** Connects a user and a recipe to a planned date and meal type.

### 5.7 `SurplusListing`

Stores food items that donors make available for collection.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `donor_id` | BIGINT | Foreign key to `User`; CASCADE |
| `grocery_item_id` | BIGINT | Foreign key to `GroceryItem`; NULL allowed; SET NULL |
| `food_name` | VARCHAR(100) | NOT NULL |
| `quantity` | DECIMAL(8,2) | CHECK quantity > 0 |
| `unit` | VARCHAR(20) | DEFAULT `pcs` |
| `pickup_address` | VARCHAR(255) | NOT NULL |
| `best_before` | DATETIME | NOT NULL |
| `status` | VARCHAR(10) | DEFAULT `available` |
| `posted_at` | DATETIME | Automatically set to the current time |

**Index:** `(status, best_before)` supports filtering listings by status and expiry time.

**Purpose:** Represents food offered for redistribution. The optional `grocery_item_id` links the listing to the donor's inventory item when applicable.

### 5.8 `Claim`

Stores a collector's claim on a surplus listing.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `listing_id` | BIGINT | Foreign key to `SurplusListing`; UNIQUE; CASCADE |
| `collector_id` | BIGINT | Foreign key to `User`; RESTRICT |
| `claimed_at` | DATETIME | Automatically set to the current time |
| `collected_at` | DATETIME | NULL until pickup |

**Check constraint:** `collected_at >= claimed_at` when `collected_at` has a value.

**Purpose:** Records which collector claimed a listing and when the food was collected. The unique `listing_id` allows at most one claim record per listing.

### 5.9 `Notification`

Stores notifications sent to platform users.

| Column | Data type | Constraint / description |
|---|---|---|
| `id` | BIGINT | Primary key; auto-increment |
| `user_id` | BIGINT | Foreign key to `User`; CASCADE |
| `listing_id` | BIGINT | Foreign key to `SurplusListing`; NULL allowed; SET NULL |
| `message` | VARCHAR(255) | NOT NULL |
| `is_read` | BOOLEAN | DEFAULT FALSE |
| `created_at` | DATETIME | Automatically set to the current time |

**Index:** `(user_id, is_read, created_at)` supports retrieving a user's read/unread notifications in date order.

**Purpose:** Keeps users informed about listing and claim activity. A notification can remain even if its related listing is deleted, because `listing_id` can be set to NULL.

## 6. Surplus Listing Status Lifecycle

A surplus listing moves through a defined set of statuses based on donor and collector actions and the best-before time.

```mermaid
stateDiagram-v2
  [*] --> Available : donor posts listing
  Available --> Claimed : verified collector claims
  Claimed --> Available : claim cancelled
  Claimed --> Collected : pickup confirmed
  Available --> Expired : best-before time passes
  Claimed --> Expired : expires before pickup
  Available --> Cancelled : donor withdraws
  Collected --> [*]
  Expired --> [*]
  Cancelled --> [*]
```

| Current status | Event / condition | Next status | Explanation |
|---|---|---|---|
| New listing | Donor posts food | `Available` | The listing becomes visible for collection. |
| `Available` | Verified collector successfully claims it | `Claimed` | A claim record is created. |
| `Claimed` | Collector cancels the claim | `Available` | The claim record is deleted and the listing becomes available again. |
| `Claimed` | Pickup is confirmed | `Collected` | The collection timestamp is recorded. |
| `Available` | Best-before time passes | `Expired` | The food is no longer available to claim. |
| `Claimed` | Best-before time passes before pickup | `Expired` | The listing expires before collection. |
| `Available` | Donor withdraws the listing | `Cancelled` | The donor removes the listing from availability. |

### Status meanings

- **Available:** The listing can be viewed and claimed by an eligible, verified collector.
- **Claimed:** A collector has successfully claimed the listing, but pickup is not yet confirmed.
- **Collected:** The collector has picked up the food and collection is confirmed.
- **Expired:** The best-before time has passed before collection.
- **Cancelled:** The donor has withdrawn the listing.

## 7. End-to-End FoodLoop Process

This workflow explains how FoodLoop connects grocery tracking, meal planning, and surplus food redistribution.

```mermaid
flowchart TD
  A[Donor adds groceries] --> B[System checks expiry dates]
  B --> C[Suggest recipes]
  C --> D{Will item be used in a meal?}
  D -->|Yes| E[Add recipe to meal plan]
  D -->|No| F[Donor chooses Donate]
  F --> G[Create Available surplus listing]
  G --> H[Collector browses listings]
  H --> I{Collector verified?}
  I -->|Yes| J[Collector claims listing]
  I -->|No| H
  J --> K[Set status to Claimed and notify donor]
  K --> L[Collector picks up food]
  L --> M[Confirm collection; set Collected]
  M --> N[Notify donor]
```

1. **Donor adds groceries:** The donor records grocery items with their quantities and expiry dates.
2. **System checks expiry dates:** The system checks for grocery items that are nearing expiry.
3. **Recipe suggestions:** The system suggests recipes that can use those items.
4. **Meal-planning decision:**
   - If an item can be used in a meal, the donor can add a recipe to the weekly meal planner. The item is then treated as planned for use.
   - If the item will not be used in a meal, the donor can choose the Donate option to create a surplus listing.
5. **Listing creation:** The system creates a listing with status `Available`.
6. **Collector browses listings:** A collector views available surplus food.
7. **Collector verification and claim:** A verified collector claims the listing.
8. **Donor notification:** The listing status changes to `Claimed`, and the donor is notified.
9. **Food pickup:** The collector visits the pickup address and collects the food.
10. **Collection confirmation:** The collector confirms pickup. The status changes to `Collected`, and the donor is notified.

## 8. Claim Transaction Flow

The claim operation must prevent two collectors from claiming the same listing at the same time. The diagram shows the validation and database transaction steps.

```mermaid
flowchart TD
  A[Collector clicks Claim] --> B{Collector verified?}
  B -->|No| X[Reject: verification pending]
  B -->|Yes| C{Listing is Available?}
  C -->|No| Y[Reject: listing not available]
  C -->|Yes| D{Best-before time is in future?}
  D -->|No| Z[Mark Expired and reject]
  D -->|Yes| E[Begin database transaction]
  E --> F[Lock listing row with select_for_update]
  F --> G[Insert Claim record]
  G --> H[Update listing status to Claimed]
  H --> I[Commit transaction]
  I --> J[Notify donor and collector]
```

### 8.1 Validation checks

When a collector clicks **Claim**, the system checks the following conditions in order:

1. **Collector verification:** Is the collector verified by an administrator? If not, reject the claim because verification is pending.
2. **Listing availability:** Is the listing status `Available`? If not, reject the claim because it has already been claimed or closed.
3. **Best-before date:** Is `best_before` still in the future? If not, mark the listing as `Expired` and reject the claim.

### 8.2 Database transaction

If all checks pass, the system performs the following operations:

1. Begin a database transaction.
2. Lock the listing row using `select_for_update` so another claim operation cannot update the same listing concurrently.
3. Insert a row into `Claim`.
4. Change the listing status to `Claimed`.
5. Commit the transaction.
6. Create notifications for the donor and collector.

**Why the transaction matters:** Locking and updating the listing within a transaction helps avoid duplicate or conflicting claims when multiple collectors attempt to claim the same food listing.

## 9. Role-Based Access Control

The access matrix defines which operations each role can perform on each table.

- **C — Create:** Add a new record.
- **R — Read:** View a record.
- **U — Update:** Modify a record.
- **D — Delete:** Remove a record.
- **none:** No access is granted for that operation or table.

The role-based permissions are summarized in the table below. The matrix is represented as a table here so it remains readable directly in this single Markdown file.

### 9.1 Permissions summary

| Table | Donor | Collector | Admin |
|---|---|---|---|
| `User` | R, U | R, U | C, R, U, D |
| `CollectorProfile` | none | C, R, U | R, U, D |
| `GroceryItem` | C, R, U, D | none | R, D |
| `Recipe` | R | none | C, R, U, D |
| `RecipeIngredient` | R | none | C, R, U, D |
| `MealPlan` | C, R, U, D | none | R |
| `SurplusListing` | C, R, U, D | R | R, U, D |
| `Claim` | R | C, R, U, D | R, D |
| `Notification` | R, U | R, U | R |

**Important access notes:**
- Donor and Collector permissions apply to their own records only.
- Donors can read claims only for their own surplus listings.
- Collector verification is managed by an administrator.
- Collectors can read available surplus listings and manage their own claim-related actions.

## 10. Key Integrity Rules and Constraints

The schema uses keys, uniqueness rules, checks, indexes, and delete behaviors to help keep the data consistent.

| Rule | Where it is applied | Why it matters |
|---|---|---|
| Primary keys | All nine tables | Uniquely identifies each record. |
| Unique email | `User.email` | Prevents duplicate user email addresses. |
| One profile per user | `CollectorProfile.user_id` | Prevents multiple collector profiles for one user. |
| Positive quantity | `GroceryItem.quantity`, `RecipeIngredient.quantity`, `SurplusListing.quantity` | Prevents zero or negative quantities. |
| Positive preparation time | `Recipe.prep_time_min` | Prevents invalid preparation durations. |
| Unique recipe ingredient | `(recipe_id, ingredient_name)` | Prevents duplicate ingredient rows within one recipe. |
| Unique meal slot | `(user_id, date, meal_type)` | Prevents duplicate meal-plan entries for a user's meal slot. |
| One claim per listing | `Claim.listing_id` | Prevents multiple claim records for the same listing. |
| Valid collection time | `Claim.collected_at >= claimed_at` | Prevents collection being recorded before a claim. |
| Query indexes | Grocery, listing, and notification tables | Improves common filtering and lookup operations. |

### 10.1 Foreign-key delete behavior

- **CASCADE:** Deleting the referenced parent record also deletes the dependent record.
- **SET NULL:** Deleting the referenced record clears the optional foreign-key value.
- **RESTRICT:** Prevents deletion of a referenced record while dependent records still refer to it.

The specific delete behavior is documented beside each foreign-key column in Sections 5.2–5.9.

## 11. Conclusion

The FoodLoop database is organized around user accounts and connects grocery inventory, meal planning, surplus food listings, collector claims, and notifications. Its relationships and constraints support traceability and data consistency, while the listing lifecycle and claim transaction flow describe how food moves safely from a donor to a verified collector.

---

**Project:** FoodLoop  
**Document:** Database Schema and Design  
**Contents:** 9 database tables across 4 Django apps, ER diagram, table definitions, workflows, transaction flow, and role permissions.
