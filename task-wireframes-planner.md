# Task: Mobile-First Wireframes — Planner Pages (`MealMind`)

**Target Directory:** `docs/wireframes/planner/`
**App Scope:** `planner` (`SalesEntry`, closed days, `PrepPlan`, `PurchaseList`, End-of-Day check)
**Design Approach:** Mobile-first (`360px` viewport baseline), Bootstrap 5 grid/components, server-rendered Django template structure.
**Status:** Ready for Design

---

## 1. Objective

Create low-to-mid-fidelity, mobile-first (`360px` width) wireframes for the four core daily workflow screens of the **MealMind** planner module. These wireframes must map directly to FoodLoop's database models, unit conversion logic, business constraints, and one-tap donation bridge into the **Surplus Food Connector**.

---

## 2. Deliverables

Create four wireframe files inside `docs/wireframes/planner/`:

1. `docs/wireframes/planner/sales-entry.md` — **Daily Sales Entry**
2. `docs/wireframes/planner/todays-prep.md` — **Today's Prep & Quantity Suggestions**
3. `docs/wireframes/planner/purchase-list.md` — **Automatic Purchase List (1–7 Days)**
4. `docs/wireframes/planner/end-of-day-check.md` — **End-of-Day Check (Donate / Waste / Keep)**

---

## 3. Global Mobile-First Layout & UI Constraints (`360px`)

Every wireframe must adhere to the following system-wide UI rules from the architecture:

- **Viewport Baseline:** `360px` width (`col-12` stacked cards, minimum `44px x 44px` touch targets for thumb usability in a busy kitchen).
- **Top Navbar (`56px` height):**
  - Left: Brand / Role Switcher badge (`Food Business` — switches if user holds multiple roles).
  - Right: Unread Notifications bell icon with badge count + Hamburger menu (`Dashboard`, `Dishes`, `Stock`, `Expiring Soon`, `Sales`, `Prep`, `Purchase List`, `EOD Check`, `Waste`).
- **Time & Locale Formatting:** All dates/times displayed in `Asia/Kolkata` format (e.g., `23 Dec 2026`).
- **Feedback Banners:** Dedicated alert slot at top of `<main>` for Django messages (`success`, `warning`, `error`).
- **Sticky Bottom Action Bar:** Primary `Save` / `Confirm` CTA pinned to the bottom of the viewport so kitchen staff do not have to scroll past long dish/ingredient lists to submit.

---

## 4. Screen-by-Screen Wireframe Specifications

### Screen 1: Daily Sales Entry (`sales-entry.md`)
**Purpose:** Allow kitchen owners to quickly log daily portions sold per dish at closing or edit past entries.

* **Header & Date Controls:**
  * Page Title: `Daily Sales Entry` + quick link to `Sales History (8-Week Chart)`.
  * Date Picker Input: Defaults to **Today** (`23 Dec 2026`).
  * Validation State: Future dates disabled/refused with inline error message; past dates allowed for editing.
* **Closed Day Toggle:**
  * Prominent switch/checkbox card: **"Mark this date as a Closed Day"** (e.g., holiday/maintenance).
  * *Behavior to depict:* When toggled ON, dish portion inputs are disabled/collapsed, and a helper note explains: *"Closed days are skipped in weekly prep averages."*
* **Dish List (`MenuItem` rows):**
  * Search/filter bar at top (for kitchens with large menus).
  * Mobile Card per Dish:
    * Dish Name (e.g., *Dal Rice Plate*) + category/unit tag.
    * Numeric Stepper / Input (`-` `[ 40 ]` `+`, `inputmode="numeric"`).
    * Optional subtle hint showing today's logged `PrepPlan` quantity (if one exists) for quick reference.
* **Footer CTA:**
  * Sticky full-width primary button: **`Save Sales`**.

---

### Screen 2: Today's Prep (`todays-prep.md`)
**Purpose:** Display automated weekday demand suggestions, allow manual overrides, calculate raw ingredient needs, and deduct cooked batches from stock.

* **Header & Date Selector:**
  * Page Title: `Today's Prep` + target prep date selector (defaults to Today; supports planning Tomorrow).
* **Expiring Stock Nudge (Cross-module bridge):**
  * Compact dismissible/expandable banner if `StockItem` records expire within 2 days: *"2 ingredients expire soon — prioritize in today's prep or [Donate]"*.
* **Dish Prep Cards (`MenuItem` + `PrepPlan`):**
  * Each card shows:
    * **Dish Name** (e.g., *Dal Rice Plate*).
    * **Suggested Portions Badge:** Calculated as `ceil(avg of same weekday over last 4 open weeks with sales)`.
    * **Transparent History Caption:** e.g., *"Last 4 Mondays: 40, 45, 38, 42 -> Suggest 42"* OR empty state: *"No sales yet — enter your own number."*
    * **Editable Planned Portions Input:** Pre-filled with the suggestion; owner can adjust up/down.
* **Aggregated Ingredient Needs Accordion/Drawer:**
  * Live-updated summary of required raw ingredients (`planned portions x RecipeLine`, units converted via `core/units.py` to `g/kg` or `ml/l`) alongside current available stock status (`In Stock` vs. `Short`).
* **Primary Actions (Sticky Footer / Bottom Group):**
  * Primary CTA: **`Save Prep Plan`**
  * Secondary/Action CTA: **`Mark Cooked & Deduct Stock`** (with confirmation modal/note: *"Deducts required ingredients from kitchen stock, earliest expiry first"*).

---

### Screen 3: Purchase List (`purchase-list.md`)
**Purpose:** Generate a 1-to-7-day shopping list of missing ingredients and let staff check off bought items straight into kitchen stock.

* **Header & Horizon Selector:**
  * Page Title: `Purchase List`
  * Day Range Segmented Control / Pills: `[ 1 Day ]` `[ 2 Days ]` `[ 3 Days ]` ... `[ 7 Days ]` (default `1 Day`).
  * Export / Share Toolbar (icon buttons): **Print**, **Share as Text** (WhatsApp/clipboard-friendly plain text), **Download CSV**.
* **Calculation Formula Helper:**
  * Subtle info line: *"Needed for selected days minus non-expiring stock (never below 0)."*
* **Checklist Items (`PurchaseList` lines):**
  * Grouped by `Ingredient` category (e.g., Grains, Dairy, Vegetables, Spices).
  * Each row includes:
    * Large `44px` Checkbox (ticking marks item as purchased).
    * **Ingredient Name** (e.g., *Toor Dal*).
    * **Quantity to Buy** (clean converted unit, e.g., `4.5 kg`, never `< 0`).
    * Tap-to-expand / muted subtext showing math breakdown: `Need: 6.0 kg | Valid Stock: 1.5 kg` (plus editable actual bought quantity input when checked).
* **Empty State:**
  * *"All stocked up! You have enough non-expiring ingredients for the next [X] days."*
* **Footer CTA:**
  * Sticky Primary CTA: **`Add Ticked Items to Stock`** (creates `StockItem` entries with default shelf-life expiry dates).

---

### Screen 4: End-of-Day Check (`end-of-day-check.md`)
**Purpose:** Reconcile prepared vs. sold dishes at closing time and route leftovers into **Surplus Food Connector** donations, the **Waste Log**, or carry-over stock with one save.

* **Header & Summary Strip:**
  * Page Title: `End-of-Day Check` + Date (`23 Dec 2026`).
  * Summary Pill Bar: `Total Leftover: 14 portions` | `To Donate: 8` | `Waste: 4` | `Keep: 2`.
* **Leftover Dish Reconciliation Cards:**
  * Auto-populated for dishes where `Prepared - Sold > 0` (plus a `+ Add Unplanned Leftover` button).
  * Each card displays:
    * **Dish Name** & Calculation Breakdown: `Prepared: 45 | Sold: 37` -> **`8 Left`** (bold badge).
    * **3-Way Action Selector (Segmented Button Group):**
      1. **`Donate`** (Green highlight — routes to pre-filled Surplus Food Connector post-food form).
      2. **`Waste`** (Red/Amber highlight — reveals inline Waste Reason dropdown: `over_cooked`, `expired`, `spilled`, `returned` + optional short note).
      3. **`Keep`** (Neutral highlight — retains for next-day use if safe).
    * *Split Portion Support (Optional/Expandable):* Ability to split leftover portions (e.g., 6 portions -> `Donate`, 2 portions -> `Waste`) if needed.
* **Food Safety Reminder Callout:**
  * Compact note: *"Only untouched food in clean, covered containers can be donated. Alcohol is prohibited."*
* **Footer CTA:**
  * Sticky Primary CTA: **`Save & Proceed`**
  * *Flow note to annotate:* Saves all `WasteLog` and `Keep` entries immediately; if >=1 item is marked `Donate`, redirects directly to the **Post Surplus Food** form pre-populated with those dishes and portion counts.

---

## 5. Acceptance Criteria

- [ ] All 4 wireframe files exist in `docs/wireframes/planner/` (`sales-entry.md`, `todays-prep.md`, `purchase-list.md`, `end-of-day-check.md`).
- [ ] Every screen is explicitly designed for a `360px` mobile viewport first, with stacked cards and no horizontal table overflow.
- [ ] All MealMind business rules are reflected in UI states (closed-day skip, 4-week weekday average + empty history fallback, unit conversion `g/kg` & `ml/l`, earliest-expiry stock deduction, 1–7 day purchase horizon, 4 waste reasons, and pre-filled donation handoff).
- [ ] Each wireframe file includes:
  1. **User Goal & Entry Points** (where the user comes from, e.g., Dashboard card or morning/closing cycle)
  2. **Mobile Layout Wireframe (`360px`)** (visual wireframe structure)
  3. **Interactive States & Edge Cases** (empty states, validation errors, loading/confirmation modals)
  4. **Data & Model Mapping** (exact Django models/fields read and written).
