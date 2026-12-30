# Planner Rules and Worked Examples (FL-017)

This document defines the exact calculation rules for **MealMind** planning in the `planner` app. Every worked example below doubles as a test case for `planner/tests.py` (Sprint 2 `FL-053` weekday average function and Sprint 4 purchase list generation).

All ingredient names and base units in the examples match `ingredients.csv` (`g`, `ml`, `pcs`) and the Django models in `Schema.md` (`SalesEntry`, `ClosedDay`, `PrepPlan`, `RecipeLine`, `StockItem`, `PurchaseList`, `PurchaseListLine`).

---

## Part 1: Prep Quantity Suggestion

### Rules

1. **Same weekday, last 4 sales days:** Look backwards strictly before `target_date` for dates with the **same weekday** (e.g., Monday → previous Mondays only). Take up to the **4 most recent** dates that have a `SalesEntry` for that `(organization, menu_item)`.
2. **Skip closed days:** Any date listed in `ClosedDay` for that organization is **ignored** and does not count toward the 4 weeks — keep looking further back until 4 open sales days are found (or history ends).
3. **Skip missing entries:** Dates with no `SalesEntry` row for that dish are ignored.
4. **Count open `0`-sale days:** If the kitchen was open and an owner explicitly saved `portions_sold = 0` for a dish, that day **is included** in the average.
5. **Round up:** Always round the mean **up** to the next whole portion using `math.ceil` (e.g., `41.25 → 42`, `30.0 → 30`).
6. **No history = no suggestion:** If zero matching weekday entries exist, return `None` (`suggested_portions = None`). The UI displays:
   > *"No sales yet — enter your own number"*
7. **Show the history:** Always display which dates/numbers were used (e.g., *"last 4 Mondays: 40, 45, 38, 42"*).
8. **Future dates refused:** `SalesEntry.sale_date` cannot be after today.
9. **Other weekdays ignored:** A Tuesday's sales never affect a Monday's suggestion.

### Formula

```python
suggested_portions = math.ceil(sum(sales) / len(sales)) if sales else None
```

*(Where `sales` is the list of up to 4 most recent `portions_sold` values for the same weekday, excluding `ClosedDay` dates and missing rows.)*

### Worked Examples — Prep Suggestion (`P1`–`P6`)

#### Example P1 — Standard 4 weeks (decimal rounded up)
- **Dish:** `Dal Tadka` | **Target date:** Monday, 4 Jan 2027
- **History (newest → oldest Mondays):**
  - 28 Dec 2026: `40`
  - 21 Dec 2026: `45`
  - 14 Dec 2026: `38`
  - 7 Dec 2026: `42`
- **Calculation:** `(40 + 45 + 38 + 42) / 4 = 165 / 4 = 41.25`
- **Rounded up:** `ceil(41.25) = 42`
- **Result:** Suggest **`42` portions** (*"last 4 Mondays: 40, 45, 38, 42"*).

#### Example P2 — Exact whole-number average (no extra +1)
- **Dish:** `Jeera Rice` | **Target date:** Wednesday, 6 Jan 2027
- **History:**
  - 30 Dec 2026: `30`
  - 23 Dec 2026: `35`
  - 16 Dec 2026: `25`
  - 9 Dec 2026: `30`
- **Calculation:** `(30 + 35 + 25 + 30) / 4 = 120 / 4 = 30.0`
- **Rounded up:** `ceil(30.0) = 30`
- **Result:** Suggest **`30` portions** (*"last 4 Wednesdays: 30, 35, 25, 30"*).

#### Example P3 — Skipping a closed day (`ClosedDay`)
- **Dish:** `Veg Biryani` | **Target date:** Monday, 4 Jan 2027
- **History:**
  - 28 Dec 2026: **Closed** (`ClosedDay` — holiday) → **SKIPPED**
  - 21 Dec 2026: `50`
  - 14 Dec 2026: `44`
  - 7 Dec 2026: `46`
  - 30 Nov 2026: `48` *(pulled in to reach 4 open Mondays)*
- **Calculation:** `(50 + 44 + 46 + 48) / 4 = 188 / 4 = 47.0`
- **Rounded up:** `ceil(47.0) = 47`
- **Result:** Suggest **`47` portions** (*"last 4 open Mondays: 50, 44, 46, 48"*).

#### Example P4 — Fewer than 4 weeks of sales (partial history)
- **Dish:** `Paneer Butter Masala` | **Target date:** Friday, 8 Jan 2027
- **History:** Only 2 Fridays have `SalesEntry` rows:
  - 1 Jan 2027: `18`
  - 25 Dec 2026: `21`
- **Calculation:** `(18 + 21) / 2 = 39 / 2 = 19.5`
- **Rounded up:** `ceil(19.5) = 20`
- **Result:** Suggest **`20` portions** (*"last 2 Fridays: 18, 21"*).

#### Example P5 — Open day with `0` portions sold (included)
- **Dish:** `Masala Dosa` | **Target date:** Tuesday, 5 Jan 2027
- **History:**
  - 29 Dec 2026: `0` *(kitchen was open — explicitly recorded as 0)* → **INCLUDED**
  - 22 Dec 2026: `20`
  - 15 Dec 2026: `22`
  - 8 Dec 2026: `19`
- **Calculation:** `(0 + 20 + 22 + 19) / 4 = 61 / 4 = 15.25`
- **Rounded up:** `ceil(15.25) = 16`
- **Result:** Suggest **`16` portions** (*"last 4 Tuesdays: 0, 20, 22, 19"*).

#### Example P6 — No sales history yet (brand-new dish)
- **Dish:** `Ragi Mudde` | **Target date:** Saturday, 9 Jan 2027
- **History:** No `SalesEntry` rows exist for any previous Saturday.
- **Calculation:** Empty list → `None`
- **Result:** `suggested_portions = None`. UI shows *"No sales yet — enter your own number"*, and the owner manually fills `chosen_portions`.

---

## Part 2: Automatic Purchase List

### Rules

1. **Date window:** A `PurchaseList` covers `1` to `7` days starting on `list_date`.
2. **Ingredient need:** For each planned dish in the window:
   ```text
   required_qty = sum(chosen_portions × recipe_line.quantity_per_portion)
   ```
   converted into the ingredient's base unit (`g`, `ml`, or `pcs`) using `core/units.py`.
3. **Unit conversions (via `core/units.py` / `FL-030`):**
   - Weight: `1 kg = 1000 g` (base unit: `g`)
   - Volume: `1 l = 1000 ml` (base unit: `ml`)
   - Count: `pcs` stays `pcs`
   - **Incompatible conversions are refused** (`g` ↔ `ml`, `pcs` ↔ `g`, `pcs` ↔ `ml` raise `ValueError`).
4. **Usable stock filter:** Only include `StockItem` rows where:
   - `organization` matches the kitchen
   - `status == "available"` (ignore `used`, `donated`, `expired`)
   - `expiry_date >= target_date` (exclude anything expiring *before* the date it is needed)
5. **Multi-day expiry (FEFO):** When a list spans multiple days (`days > 1`), allocate stock **First-Expired, First-Out** day-by-day. A lot expiring on Day 2 can cover Day 1 and Day 2 needs, but **cannot** cover Day 3 needs.
6. **Never negative:**
   ```python
   quantity_to_buy = max(required_qty - in_stock_qty, Decimal("0"))
   ```
7. **Display formatting:** Store exact amounts in the ingredient's base unit (`g`, `ml`, `pcs`). For display, values `>= 1000 g` may also show `kg` (e.g., `3900 g (3.9 kg)`) and `>= 1000 ml` may show `l` (e.g., `1300 ml (1.3 l)`).
8. **Rounding for `pcs`:** If a fractional piece is required (e.g., `0.5 pcs` lemon × 35 portions = `17.5 pcs`), round **up** the quantity to buy to whole pieces (`18 pcs`).

### Worked Examples — Purchase List (`L1`–`L6`)

#### Example L1 — Mixing `g` and `kg` (need > stock)
- **Target date:** Monday, 4 Jan 2027 (1-day list)
- **Ingredient:** `Rice` (base unit: `g`)
- **Planned need:**
  - `Dal Rice`: `40 portions × 100 g = 4000 g`
  - `Jeera Rice`: `20 portions × 0.12 kg = 20 × 120 g = 2400 g`
  - **Total required:** `4000 + 2400 = 6400 g` (`6.4 kg`)
- **Usable stock:** `2.5 kg` (`status = available`, expires `30 Mar 2027`) = **`2500 g`**
- **Calculation:** `max(6400 - 2500, 0) = 3900 g`
- **Result:** Buy **`3900 g` (`3.9 kg`)** of `Rice`.

#### Example L2 — Mixing `ml` and `l` (need > stock)
- **Target date:** Monday, 4 Jan 2027 (1-day list)
- **Ingredient:** `Sunflower Oil` (base unit: `ml`)
- **Planned need:**
  - `Dal Tadka`: `50 portions × 15 ml = 750 ml`
  - `Mixed Veg Curry`: `50 portions × 0.02 l = 50 × 20 ml = 1000 ml`
  - `Jeera Rice`: `25 portions × 10 ml = 250 ml`
  - **Total required:** `750 + 1000 + 250 = 2000 ml` (`2.0 l`)
- **Usable stock:** `1.2 l` (`status = available`, expires `15 Apr 2027`) = **`1200 ml`**
- **Calculation:** `max(2000 - 1200, 0) = 800 ml`
- **Result:** Buy **`800 ml` (`0.8 l`)** of `Sunflower Oil`.

#### Example L3 — Enough stock on hand (never below 0)
- **Target date:** Monday, 4 Jan 2027 (1-day list)
- **Ingredient:** `Toor Dal` (base unit: `g`)
- **Planned need:** `30 portions × 50 g = 1500 g` (`1.5 kg`)
- **Usable stock:** `3 kg` (`status = available`, expires `20 Jun 2027`) = **`3000 g`**
- **Calculation:** `1500 - 3000 = -1500 g` → clamped with `max(-1500, 0) = 0 g`
- **Result:** Buy **`0 g`** (do **not** show a negative quantity).

#### Example L4 — Stock expiring before target date or not `available` is excluded
- **Target date:** Monday, 4 Jan 2027 (1-day list)
- **Ingredient:** `Paneer` (base unit: `g`)
- **Planned need:** `25 portions × 80 g = 2000 g` (`2.0 kg`)
- **Stock lots in `StockItem`:**

  | Lot | Qty | Base qty | Expiry date | Status | Included? | Why |
  |---|---|---|---|---|---|---|
  | A | `1.0 kg` | `1000 g` | 3 Jan 2027 | `available` | No | Expires **before** 4 Jan |
  | B | `600 g` | `600 g` | 4 Jan 2027 | `available` | **Yes** | Valid on 4 Jan (`expiry_date >= 4 Jan`) |
  | C | `0.5 kg` | `500 g` | 6 Jan 2027 | `donated` | No | Status is not `available` |

- **Total usable stock:** `600 g`
- **Calculation:** `max(2000 - 600, 0) = 1400 g`
- **Result:** Buy **`1400 g` (`1.4 kg`)** of `Paneer`. *(Note: Lot A should trigger the "Use it or donate it" prompt before it expires.)*

#### Example L5 — Multi-day list (3 days) mixing `ml` and `l` with FEFO expiry
- **Window:** 3 days — 4 Jan, 5 Jan, 6 Jan 2027 (`days = 3`)
- **Ingredient:** `Milk` (base unit: `ml`)
- **Daily planned need:**
  - Day 1 (4 Jan): `1.5 l` = `1500 ml`
  - Day 2 (5 Jan): `2000 ml` = `2.0 l`
  - Day 3 (6 Jan): `1.25 l` = `1250 ml`
  - **Total required:** `1500 + 2000 + 1250 = 4750 ml` (`4.75 l`)
- **Stock lots in `StockItem`:**
  - Lot A: `500 ml`, expires `3 Jan 2027` (`available`) → **excluded** (expires before Day 1)
  - Lot B: `1.0 l` (`1000 ml`), expires `5 Jan 2027` (`available`) → usable on Day 1 & Day 2
  - Lot C: `0.5 l` (`500 ml`), expires `7 Jan 2027` (`available`) → usable on Day 1–3
- **FEFO day-by-day allocation:**
  - Day 1 (need `1500 ml`): takes `1000 ml` from Lot B (Lot B now `0 ml`) + `500 ml` from Lot C (Lot C now `0 ml`) → **`0 ml` short**
  - Day 2 (need `2000 ml`): no stock left → **`2000 ml` short**
  - Day 3 (need `1250 ml`): no stock left → **`1250 ml` short**
- **Total usable stock:** `1500 ml` | **Total to buy:** `0 + 2000 + 1250 = 3250 ml`
- **Result:** Buy **`3250 ml` (`3.25 l`)** of `Milk`.

#### Example L6 — Count items (`pcs`) and incompatible unit refusal
- **Part A — Valid `pcs` calculation:**
  - **Target date:** Monday, 4 Jan 2027 (1-day list)
  - **Ingredient:** `Lemon` (base unit: `pcs`)
  - **Planned need:** `35 portions × 0.5 pcs = 17.5 pcs`
  - **Usable stock:** `8 pcs` (`available`, expires `12 Jan 2027`)
  - **Raw shortage:** `max(17.5 - 8, 0) = 9.5 pcs` → rounded up to whole pieces: **`10 pcs`**
- **Part B — Refused conversions (`core/units.py` raises `ValueError`):**
  - `500 g` + `200 ml` → **Refused** (cannot convert weight ↔ volume)
  - `250 g` + `2 pcs` → **Refused** (cannot convert weight ↔ count)
  - `1 l` + `3 pcs` → **Refused** (cannot convert volume ↔ count)

---

## Test Summary Matrix

| ID | Feature | Key Input | Expected Output |
|---|---|---|---|
| **P1** | Prep suggestion | 4 Mondays: `40, 45, 38, 42` | `42` (`ceil(41.25)`) |
| **P2** | Prep suggestion | 4 Wednesdays: `30, 35, 25, 30` | `30` (exact) |
| **P3** | Prep suggestion | Latest Monday `ClosedDay`; prior 4: `50, 44, 46, 48` | `47` (skips closed day) |
| **P4** | Prep suggestion | Only 2 Fridays: `18, 21` | `20` (`ceil(19.5)`) |
| **P5** | Prep suggestion | 4 open Tuesdays: `0, 20, 22, 19` | `16` (`0` included) |
| **P6** | Prep suggestion | No Saturday sales | `None` |
| **L1** | Purchase list | Need `4000 g + 2.4 kg`; stock `2.5 kg` | `3900 g` (`3.9 kg`) |
| **L2** | Purchase list | Need `750 ml + 1.0 l + 250 ml`; stock `1.2 l` | `800 ml` (`0.8 l`) |
| **L3** | Purchase list | Need `1500 g`; stock `3 kg` | `0 g` (never negative) |
| **L4** | Purchase list | Need `2000 g`; `1 kg` expiring early, `600 g` valid, `0.5 kg` donated | `1400 g` (`1.4 kg`) |
| **L5** | Purchase list | 3 days need `1.5 l, 2000 ml, 1.25 l`; lots `500 ml` expired, `1 l` valid d1–2, `0.5 l` valid d1–3 | `3250 ml` (`3.25 l`) |
| **L6** | Purchase list | `Lemon` need `17.5 pcs`, stock `8 pcs`; bad conversions `g↔ml`, `g↔pcs`, `l↔pcs` | Buy `10 pcs`; raise `ValueError` |

---

## Notes from Cook Research (`FL-027`)

- **MVP enhancement:** Display **last week's sales** prominently next to the 4-week average so cooks immediately recognize the baseline number.
- **Later (post-MVP, avoids scope creep):**
  - Optional expected-customer / special-day scaling (festivals, rain, bulk orders)
  - Supplier minimum pack-size rounding and buying-frequency grouping for perishables vs dry staples
