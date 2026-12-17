# FoodLoop

A web platform for managing household groceries, planning meals around items nearing expiry, and redirecting unused food to those who need it.

## Overview

A significant amount of edible food is discarded every day because people lose track of what they have stored, buy in excess, or prepare more than they can consume. FoodLoop addresses this problem through a Django-based web application that brings three activities together in one place: tracking groceries, planning meals, and donating surplus food to nearby NGOs and volunteers.

The central idea is simple. Food that is close to its expiry date is first presented to the user as part of a meal suggestion. If it still cannot be used in time, the user can convert it into a surplus food listing with a single action, making it available for collection by a verified collector.

## Objectives

- Minimise food waste in homes, restaurants and small food businesses.
- Enable users to prepare meals from ingredients they already own, reducing unnecessary purchases.
- Provide a reliable channel between food donors, NGOs and volunteers.
- Maintain trust on the platform through administrator verification of collectors.

## User Roles

| Role | Responsibilities |
|------|------------------|
| Donor (User) | Maintains the grocery inventory, follows expiry alerts, plans meals and publishes surplus food listings |
| Collector (NGO / Volunteer) | Searches available listings, claims food items and confirms collection |
| Administrator | Approves collector accounts, manages users and moderates listings |

## Features

### Grocery Management and Meal Planning

- Create, update and remove grocery items along with their quantity and expiry date.
- Alerts for items approaching or past their expiry date.
- Recipe recommendations generated from the ingredients currently in stock.
- A weekly meal planner for breakfast, lunch and dinner.
- An automatically prepared shopping list for ingredients that are missing.

### Surplus Food Sharing

- Publish surplus food with its quantity, pickup address and best-before time.
- Browse available listings and claim the ones that match a collector's capacity.
- Status tracking through each stage: Available, Claimed and Collected.
- Notifications sent to both the donor and the collector when a listing changes status.

### Administration

- Verification of collectors before they are permitted to claim food.
- Role-based access so that each user sees only the pages relevant to their role.
- Centralised management of users, listings and claims through the admin panel.

## How the Loop Works

1. The user records groceries with their expiry dates.
2. Items nearing expiry are highlighted and matched with suitable recipes.
3. If the user cannot consume an item in time, it is posted as surplus with one click.
4. A verified collector claims the listing and collects the food from the donor.

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Django |
| Database | SQLite for development, MySQL for production |
| Tools | Git, GitHub, Visual Studio Code |

## Project Structure

```
foodloop/
├── manage.py
├── requirements.txt
├── foodloop/        # Project configuration and root URL routing
├── accounts/        # User registration, authentication and role handling
├── groceries/       # Grocery inventory and expiry monitoring
├── meals/           # Recipe data and weekly meal planning
├── surplus/         # Surplus listings, claims and notifications
├── templates/       # HTML templates
└── static/          # Stylesheets, scripts and images
```

## Database Design

| Model | Fields |
|-------|--------|
| User | name, email, password, role, location |
| GroceryItem | user, name, quantity, expiry_date |
| Recipe | title, ingredients, instructions |
| MealPlan | user, recipe, date, meal_type |
| SurplusListing | donor, food_name, quantity, pickup_address, best_before, status |
| Claim | listing, collector, claimed_at, collected_at |

## Installation

Clone the repository and move into the project directory:

```
git clone https://github.com/<your-username>/foodloop.git
cd foodloop
```

Create and activate a virtual environment:

```
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

Install the dependencies, prepare the database, create an administrator account and start the server:

```
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The application will be available at http://127.0.0.1:8000/

## Usage

1. Register an account either as a donor or as a collector.
2. Donors add their groceries along with expiry dates.
3. Review the recipe suggestions and schedule meals in the planner.
4. Post any food that cannot be used as a surplus listing.
5. Collectors claim the listing and collect the food from the pickup address.
6. The administrator verifies collector accounts and oversees the platform.

## Screenshots

Screenshots of the home page, user dashboard, meal planner and surplus listings page will be added here.

## Future Scope

- Map-based view of nearby surplus listings.
- Intelligent recipe recommendations using AI.
- Barcode scanning for faster grocery entry.
- A dedicated mobile application.

## Team

Names of the team members

Python Full Stack Development Course
Guided by: Name of the faculty
