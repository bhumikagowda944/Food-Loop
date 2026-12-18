# FoodLoop Database Schema

## 1. Overview

FoodLoop is a food management and food-sharing platform designed to help food providers manage available food, reduce food waste, and make surplus food available to people or organizations that need it.

This document explains the database tables, their purpose, important fields, and the relationships between them.

**Database:** MySQL 8.0  
**Backend:** Django  
**Frontend:** HTML, CSS and JavaScript

> This is the proposed logical schema for the FoodLoop project. Field names and rules can be adjusted to match the final application screens and features.

---

## 2. Main Modules

1. **User Management** – registration, login, roles and user profiles.
2. **Organization Management** – restaurants, hotels, NGOs and other food providers/receivers.
3. **Food Management** – food categories and food item details.
4. **Donation Management** – providers create and manage surplus-food donations.
5. **Claim Management** – eligible receivers request available donations.
6. **Pickup Management** – volunteers and receivers coordinate collection.
7. **Feedback and Support** – ratings and complaints.
8. **Notifications** – updates about donations, claims and pickups.

---

## 3. ER Diagram

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    USERS ||--o| ORGANIZATIONS : manages
    USERS ||--o| VOLUNTEER_PROFILES : may_have
    ORGANIZATIONS ||--o{ DONATIONS : creates
    FOOD_CATEGORIES ||--o{ DONATION_ITEMS : categorizes
    DONATIONS ||--|{ DONATION_ITEMS : contains
    USERS ||--o{ CLAIMS : submits
    DONATIONS ||--o{ CLAIMS : receives
    CLAIMS ||--o| PICKUPS : has
    USERS ||--o{ PICKUPS : volunteers_for
    DONATIONS ||--o{ RATINGS : receives
    USERS ||--o{ RATINGS : writes
    USERS ||--o{ COMPLAINTS : submits
    USERS ||--o{ NOTIFICATIONS : receives
```

---

## 4. Tables at a Glance

### User Management

| Table | Purpose | Important fields |
|---|---|---|
| `users` | Stores every registered account. | `user_id` (PK), `full_name`, `email` (unique), `phone`, `password_hash`, `status`, `created_at` |
| `user_roles` | Stores the role assigned to each user, such as provider, receiver, volunteer or admin. | `user_role_id` (PK), `user_id` (FK), `role_name` |
| `organizations` | Stores details of restaurants, hotels, NGOs and other organizations using FoodLoop. | `organization_id` (PK), `owner_user_id` (FK), `organization_name`, `organization_type`, `address`, `city`, `status` |
| `volunteer_profiles` | Stores additional details for users who volunteer for food pickups. | `volunteer_id` (PK), `user_id` (FK), `vehicle_type`, `service_area`, `availability_status` |

### Food and Donation Management

| Table | Purpose | Important fields |
|---|---|---|
| `food_categories` | Stores food categories such as cooked food, bakery items, fruits and vegetables. | `category_id` (PK), `category_name`, `description`, `is_active` |
| `donations` | Stores the main information about each food donation posted by a provider. | `donation_id` (PK), `organization_id` (FK), `created_by` (FK), `title`, `description`, `pickup_address`, `available_quantity`, `expiry_time`, `status`, `created_at` |
| `donation_items` | Stores the individual food items included in a donation. | `donation_item_id` (PK), `donation_id` (FK), `category_id` (FK), `item_name`, `quantity`, `unit`, `food_condition` |

### Claim and Pickup Management

| Table | Purpose | Important fields |
|---|---|---|
| `claims` | Records requests made by receivers for available donations. | `claim_id` (PK), `donation_id` (FK), `receiver_user_id` (FK), `requested_quantity`, `claim_status`, `requested_at` |
| `pickups` | Tracks the collection and handover of a claimed donation. | `pickup_id` (PK), `claim_id` (FK), `volunteer_user_id` (FK), `pickup_time`, `delivery_time`, `pickup_status`, `remarks` |

### Feedback and Communication

| Table | Purpose | Important fields |
|---|---|---|
| `ratings` | Stores feedback and ratings for completed donations. | `rating_id` (PK), `donation_id` (FK), `user_id` (FK), `rating_value`, `review`, `created_at` |
| `complaints` | Stores complaints or issues reported by users. | `complaint_id` (PK), `user_id` (FK), `donation_id` (FK, nullable), `subject`, `description`, `complaint_status`, `created_at` |
| `notifications` | Stores notifications sent to users about important FoodLoop activities. | `notification_id` (PK), `user_id` (FK), `message`, `notification_type`, `is_read`, `created_at` |

---

## 5. Table Relationships

- One user can have multiple roles, but each role record belongs to one user.
- One organization can create multiple donations.
- One donation can contain multiple donation items.
- Each donation item belongs to one food category.
- One user can submit multiple claims.
- One donation can receive multiple claims, depending on its availability and claim rules.
- A claim can have one pickup record.
- A volunteer can be assigned to multiple pickups over time.
- Users can submit ratings and complaints.
- One user can receive multiple notifications.

---

## 6. Primary Keys and Foreign Keys

- **Primary Key (PK):** Uniquely identifies each row in a table.
- **Foreign Key (FK):** Connects a record to a related record in another table.
- IDs use `INT` with `AUTO_INCREMENT` in the MySQL implementation.
- Email addresses should be unique in the `users` table.
- Passwords must be stored as secure password hashes, never as plain text.

---

## 7. Important Database Rules

1. A user must be registered before creating a donation or submitting a claim.
2. Only an authorized provider/organization can create or update its donations.
3. A receiver can claim a donation only while it is available and before its expiry time.
4. The system should prevent the total approved claimed quantity from exceeding the available quantity.
5. A pickup should be created only for an approved claim.
6. A donation should be marked completed after the handover is confirmed.
7. Ratings should be allowed only after a donation is completed.
8. Deleting important transaction records should be avoided; use status fields to preserve history.

---

## 8. Suggested Status Values

| Table | Example status values |
|---|---|
| `users` | `active`, `inactive`, `blocked` |
| `organizations` | `pending`, `approved`, `rejected`, `inactive` |
| `donations` | `available`, `partially_claimed`, `fully_claimed`, `expired`, `completed`, `cancelled` |
| `claims` | `pending`, `approved`, `rejected`, `cancelled`, `completed` |
| `pickups` | `assigned`, `accepted`, `picked_up`, `delivered`, `cancelled` |
| `complaints` | `open`, `in_progress`, `resolved`, `closed` |

---

## 9. Security and Data Integrity

- Store passwords using Django's password-hashing system.
- Validate user input before saving it to the database.
- Use foreign-key constraints to maintain relationships between tables.
- Use appropriate permissions so users can access only the records they are allowed to manage.
- Keep timestamps such as `created_at` and `updated_at` for important records.
- Do not expose private user information to other users.

---

## 10. Summary

The FoodLoop database is organized into related tables for users, organizations, food categories, donations, claims, pickups and feedback. The relationships help the application track food from the time it is donated until it is collected and handed over, while maintaining user and transaction records.
