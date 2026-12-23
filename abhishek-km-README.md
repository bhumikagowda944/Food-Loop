# FoodLoop 🍲♻️

**Plan your meals, manage your groceries, and share surplus food instead of wasting it.**

## About the Project

Food is often wasted because people forget what they already have, or buy and prepare more than they need. **FoodLoop** is a Python full-stack web application that helps users keep track of groceries, plan meals before ingredients expire, and share surplus food with nearby people and organisations.

## Objectives

- Reduce food waste in households and restaurants.
- Help users plan meals using ingredients they already have.
- Connect food donors with NGOs and volunteers.

## User Roles

| Role | What they can do |
|---|---|
| **User / Donor** | Manage groceries, plan meals, and post surplus food. |
| **Collector / NGO** | View, claim, and collect available surplus-food listings. |
| **Admin** | Verify collectors and manage users and listings. |

## Features

### Grocery and Meal Planning

- Add, edit, and delete grocery items, including their quantities and expiry dates.
- Receive alerts for items approaching their expiry dates.
- Get recipe suggestions based on available ingredients.
- Create a weekly meal plan and shopping list.

### Surplus Food Collection

- Post surplus food with its quantity, pickup location, and best-before time.
- Browse and claim available food listings.
- Track each listing through the statuses: **Available → Claimed → Collected**.
- Send notifications to donors and collectors.

## How FoodLoop Works

Groceries that are nearing their expiry dates are first suggested for meal planning. If the user cannot use those items, they can list the food as surplus in one step so that a nearby collector or organisation can claim it.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Django |
| Database | SQLite (development), MySQL (production) |
| Tools | Git, GitHub, Visual Studio Code |

## Project Structure

```text
foodloop/
├── manage.py
├── requirements.txt
├── foodloop/              # Project settings and main URLs
├── accounts/              # Registration, login, and user roles
├── groceries/             # Grocery inventory and expiry tracking
├── meals/                 # Recipes and meal planning
├── surplus/               # Surplus listings and claims
├── templates/             # HTML templates
└── static/                # CSS, JavaScript, and other static files
```

## Database Tables

| Table | Main fields |
|---|---|
| **User** | name, email, password, role, location |
| **GroceryItem** | user, name, quantity, expiry_date |
| **Recipe** | title, ingredients, instructions |
| **MealPlan** | user, recipe, date, meal_type |
| **SurplusListing** | donor, food_name, quantity, pickup_address, best_before, status |
| **Claim** | listing, collector, claimed_at, collected_at |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/foodloop.git
cd foodloop
```

Replace `<your-username>` with your GitHub username.

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## Usage

1. Register as a donor or collector.
2. Add grocery items and their expiry dates.
3. Plan meals using the available suggestions.
4. Post any food that is surplus.
5. Collectors can claim the listing and arrange pickup.

## Screenshots

Add screenshots of the following pages to help users understand the application:

- Home page
- User dashboard
- Meal planner
- Surplus-food listings page

## Future Enhancements

- Add a map view of nearby surplus-food listings.
- Introduce AI-based recipe suggestions.
- Add barcode scanning for grocery items.
- Develop a mobile application.

