-- FoodLoop database schema
-- PostgreSQL 14+ with PostGIS
-- Run: psql -d foodloop -f database/schema.sql

CREATE EXTENSION IF NOT EXISTS postgis;

-- ---------------------------------------------------------------
-- Enums
-- ---------------------------------------------------------------
CREATE TYPE user_role        AS ENUM ('food_business', 'event_donor', 'receiver', 'volunteer', 'admin');
CREATE TYPE account_status   AS ENUM ('pending', 'active', 'rejected', 'suspended');
CREATE TYPE org_type         AS ENUM ('restaurant', 'bar', 'dhaba', 'cafe', 'bakery', 'hotel', 'cloud_kitchen',
                                      'stall', 'caterer', 'event_host', 'ngo', 'shelter', 'orphanage',
                                      'community_kitchen');
CREATE TYPE document_type    AS ENUM ('license', 'ngo_registration', 'id_proof', 'other');
CREATE TYPE inventory_status AS ENUM ('available', 'used', 'donated', 'expired');
CREATE TYPE prep_method      AS ENUM ('weekday_avg', 'ml');
CREATE TYPE waste_reason     AS ENUM ('expired', 'over_cooked', 'spilled', 'returned');
CREATE TYPE donation_status  AS ENUM ('posted', 'claimed', 'picked_up', 'completed', 'expired', 'cancelled');
CREATE TYPE claim_status     AS ENUM ('accepted', 'cancelled', 'no_show');
CREATE TYPE notify_channel   AS ENUM ('email', 'in_app', 'sms', 'push');
CREATE TYPE complaint_status AS ENUM ('open', 'in_review', 'resolved', 'rejected');

-- ---------------------------------------------------------------
-- Users module
-- ---------------------------------------------------------------
CREATE TABLE organizations (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name           VARCHAR(200) NOT NULL,
    type           org_type NOT NULL,
    license_no     VARCHAR(100),
    location       GEOGRAPHY(Point, 4326),
    address        TEXT,                      -- exact address, hidden until claim is confirmed
    area           VARCHAR(150),
    pincode        VARCHAR(10),
    accepts_food   BOOLEAN NOT NULL DEFAULT FALSE,   -- receivers
    daily_capacity INTEGER CHECK (daily_capacity IS NULL OR daily_capacity >= 0),
    status         account_status NOT NULL DEFAULT 'pending',
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID REFERENCES organizations(id),
    name            VARCHAR(150) NOT NULL,
    email           VARCHAR(255) NOT NULL UNIQUE,
    phone           VARCHAR(20)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    is_verified     BOOLEAN NOT NULL DEFAULT FALSE,
    status          account_status NOT NULL DEFAULT 'pending',
    consent_at      TIMESTAMPTZ,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE user_roles (
    id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role    user_role NOT NULL,
    UNIQUE (user_id, role)
);

CREATE TABLE volunteer_profiles (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    vehicle_type     VARCHAR(50),
    service_radius_km NUMERIC(5,1) NOT NULL DEFAULT 5 CHECK (service_radius_km > 0),
    home_location    GEOGRAPHY(Point, 4326),
    is_available     BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE documents (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id),
    doc_type        document_type NOT NULL,
    file_url        TEXT NOT NULL,
    verified        BOOLEAN NOT NULL DEFAULT FALSE,
    verified_by     UUID REFERENCES users(id),
    verified_at     TIMESTAMPTZ,
    uploaded_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE otp_codes (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    code_hash  VARCHAR(255) NOT NULL,
    attempts   SMALLINT NOT NULL DEFAULT 0 CHECK (attempts <= 5),
    expires_at TIMESTAMPTZ NOT NULL,
    used_at    TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------
-- MealMind module
-- ---------------------------------------------------------------
CREATE TABLE ingredients (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(150) NOT NULL UNIQUE,
    default_unit    VARCHAR(20) NOT NULL DEFAULT 'g',
    shelf_life_days INTEGER CHECK (shelf_life_days IS NULL OR shelf_life_days > 0)
);

CREATE TABLE menu_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name            VARCHAR(150) NOT NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (organization_id, name)
);

CREATE TABLE menu_item_ingredients (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    menu_item_id        UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    ingredient_id       UUID NOT NULL REFERENCES ingredients(id),
    quantity_per_portion NUMERIC(10,2) NOT NULL CHECK (quantity_per_portion > 0),
    unit                VARCHAR(20) NOT NULL DEFAULT 'g',
    UNIQUE (menu_item_id, ingredient_id)
);

CREATE TABLE inventory_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    ingredient_id   UUID NOT NULL REFERENCES ingredients(id),
    quantity        NUMERIC(10,2) NOT NULL CHECK (quantity >= 0),
    unit            VARCHAR(20) NOT NULL DEFAULT 'g',
    purchase_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    expiry_date     DATE NOT NULL,
    status          inventory_status NOT NULL DEFAULT 'available',
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (expiry_date >= purchase_date)
);

CREATE TABLE sales_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    menu_item_id    UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    sale_date       DATE NOT NULL,
    portions_sold   INTEGER NOT NULL CHECK (portions_sold >= 0),
    UNIQUE (organization_id, menu_item_id, sale_date)
);

CREATE TABLE prep_plans (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id    UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    menu_item_id      UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    plan_date         DATE NOT NULL,
    suggested_portions INTEGER NOT NULL CHECK (suggested_portions >= 0),
    method            prep_method NOT NULL DEFAULT 'weekday_avg',
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (organization_id, menu_item_id, plan_date)
);

CREATE TABLE purchase_lists (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    list_date       DATE NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (organization_id, list_date)
);

CREATE TABLE purchase_list_items (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    purchase_list_id UUID NOT NULL REFERENCES purchase_lists(id) ON DELETE CASCADE,
    ingredient_id    UUID NOT NULL REFERENCES ingredients(id),
    required_qty     NUMERIC(10,2) NOT NULL CHECK (required_qty >= 0),
    in_stock_qty     NUMERIC(10,2) NOT NULL CHECK (in_stock_qty >= 0),
    quantity_to_buy  NUMERIC(10,2) NOT NULL CHECK (quantity_to_buy >= 0),  -- max(required - in stock, 0)
    unit             VARCHAR(20) NOT NULL DEFAULT 'g',
    UNIQUE (purchase_list_id, ingredient_id)
);

CREATE TABLE waste_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    ingredient_id   UUID REFERENCES ingredients(id),
    menu_item_id    UUID REFERENCES menu_items(id),
    item_name       VARCHAR(150) NOT NULL,
    quantity        NUMERIC(10,2) NOT NULL CHECK (quantity > 0),
    unit            VARCHAR(20) NOT NULL,
    reason          waste_reason NOT NULL,
    logged_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------
-- Donation module (Surplus Food Connector)
-- ---------------------------------------------------------------
CREATE TABLE food_categories (
    category       VARCHAR(80) PRIMARY KEY,
    max_safe_hours NUMERIC(4,1) NOT NULL CHECK (max_safe_hours > 0),
    is_active      BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE events (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id     UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    event_type          VARCHAR(80) NOT NULL,
    guest_count         INTEGER CHECK (guest_count IS NULL OR guest_count > 0),
    scheduled_end_time  TIMESTAMPTZ NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE donations (
    id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    donor_org_id             UUID NOT NULL REFERENCES organizations(id),
    event_id                 UUID REFERENCES events(id),
    source_inventory_item_id UUID REFERENCES inventory_items(id),
    category                 VARCHAR(80) NOT NULL REFERENCES food_categories(category),
    food_type                VARCHAR(150) NOT NULL,
    is_veg                   BOOLEAN NOT NULL,
    total_portions           INTEGER NOT NULL CHECK (total_portions > 0),
    remaining_portions       INTEGER NOT NULL,
    cooked_at                TIMESTAMPTZ NOT NULL,
    safe_until               TIMESTAMPTZ NOT NULL,
    pickup_deadline          TIMESTAMPTZ NOT NULL,
    allow_split              BOOLEAN NOT NULL DEFAULT FALSE,
    location                 GEOGRAPHY(Point, 4326) NOT NULL,
    address                  TEXT NOT NULL,          -- exact address, hidden until claim is confirmed
    area                     VARCHAR(150),
    search_radius_km         SMALLINT NOT NULL DEFAULT 3 CHECK (search_radius_km IN (3, 5, 10)),
    photo_url                TEXT,
    status                   donation_status NOT NULL DEFAULT 'posted',
    created_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (remaining_portions BETWEEN 0 AND total_portions),
    CHECK (safe_until > cooked_at),
    CHECK (pickup_deadline > cooked_at)
);

CREATE TABLE donation_items (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    donation_id UUID NOT NULL REFERENCES donations(id) ON DELETE CASCADE,
    name        VARCHAR(150) NOT NULL,
    quantity    NUMERIC(10,2) NOT NULL CHECK (quantity > 0),
    unit        VARCHAR(20) NOT NULL
);

CREATE TABLE claims (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    donation_id      UUID NOT NULL REFERENCES donations(id) ON DELETE CASCADE,
    receiver_org_id  UUID NOT NULL REFERENCES organizations(id),
    portions_claimed INTEGER NOT NULL CHECK (portions_claimed > 0),
    status           claim_status NOT NULL DEFAULT 'accepted',
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE pickups (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    claim_id              UUID NOT NULL UNIQUE REFERENCES claims(id) ON DELETE CASCADE,
    volunteer_id          UUID REFERENCES users(id),
    picked_up_at          TIMESTAMPTZ,
    delivered_at          TIMESTAMPTZ,
    donor_confirmed_at    TIMESTAMPTZ,
    receiver_confirmed_at TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ratings (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    donation_id  UUID NOT NULL REFERENCES donations(id) ON DELETE CASCADE,
    from_user_id UUID NOT NULL REFERENCES users(id),
    to_user_id   UUID NOT NULL REFERENCES users(id),
    stars        SMALLINT NOT NULL CHECK (stars BETWEEN 1 AND 5),
    comment      TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (from_user_id <> to_user_id),
    UNIQUE (donation_id, from_user_id, to_user_id)
);

-- ---------------------------------------------------------------
-- System module
-- ---------------------------------------------------------------
CREATE TABLE notifications (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    donation_id UUID REFERENCES donations(id) ON DELETE SET NULL,
    channel     notify_channel NOT NULL DEFAULT 'in_app',
    title       VARCHAR(200) NOT NULL,
    body        TEXT,
    is_read     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE device_tokens (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token      TEXT NOT NULL UNIQUE,
    platform   VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE complaints (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raised_by       UUID NOT NULL REFERENCES users(id),
    against_user_id UUID REFERENCES users(id),
    donation_id     UUID REFERENCES donations(id) ON DELETE SET NULL,
    description     TEXT NOT NULL,
    status          complaint_status NOT NULL DEFAULT 'open',
    resolved_by     UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at     TIMESTAMPTZ
);

CREATE TABLE impact_metrics (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    meals_saved         INTEGER NOT NULL DEFAULT 0 CHECK (meals_saved >= 0),
    kg_rescued          NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (kg_rescued >= 0),
    donations_completed INTEGER NOT NULL DEFAULT 0 CHECK (donations_completed >= 0),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE audit_logs (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_user_id UUID REFERENCES users(id),
    action        VARCHAR(100) NOT NULL,
    entity_type   VARCHAR(60) NOT NULL,
    entity_id     UUID,
    old_value     JSONB,
    new_value     JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------
-- Indexes
-- ---------------------------------------------------------------
CREATE INDEX idx_donations_location      ON donations USING GIST (location);
CREATE INDEX idx_organizations_location  ON organizations USING GIST (location);
CREATE INDEX idx_volunteers_home_loc     ON volunteer_profiles USING GIST (home_location);

CREATE INDEX idx_donations_status_deadline ON donations (status, pickup_deadline);
CREATE INDEX idx_donations_safe_until      ON donations (safe_until);
CREATE INDEX idx_inventory_expiry          ON inventory_items (expiry_date) WHERE status = 'available';
CREATE INDEX idx_sales_lookup              ON sales_history (organization_id, menu_item_id, sale_date);
CREATE INDEX idx_notifications_inbox       ON notifications (user_id, is_read, created_at);
CREATE INDEX idx_claims_donation           ON claims (donation_id);
CREATE INDEX idx_pickups_volunteer         ON pickups (volunteer_id);
CREATE INDEX idx_menu_ingredients_ing      ON menu_item_ingredients (ingredient_id);

-- ---------------------------------------------------------------
-- Seed data: food categories (admins can change these later)
-- ---------------------------------------------------------------
INSERT INTO food_categories (category, max_safe_hours) VALUES
    ('cooked_rice_curry', 4),
    ('bread_bakery',      12),
    ('dry_snacks',        24),
    ('sweets',            8),
    ('packaged_food',     48)
ON CONFLICT DO NOTHING;
