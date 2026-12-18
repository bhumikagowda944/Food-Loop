# 🍲 FoodLoop – Cook Smart, Waste Less, Share More

> A Django web app where groceries get used before they expire, and extra food reaches people who need it.

---

## 💡 Why I Built This

At home, we often find vegetables or milk that expired before we could use them. At the same time, many people go hungry. I wanted to build one app that solves both problems:

- **Before food goes bad** → plan a meal with it.
- **If it can't be used** → give it to someone who can.

That idea became **FoodLoop**.

---

## 🔁 How It Works

```
Add groceries → Get expiry alerts → Cook suggested recipes
                                          ↓
                          Still extra? Post it as surplus
                                          ↓
                    NGO / Volunteer claims it → Picks it up
```

---

## 👤 Who Can Use It

**🧑‍🍳 Donor (normal user)**
Adds groceries, plans weekly meals, and posts surplus food.

**🤝 Collector (NGO or volunteer)**
Browses available food, claims it, and marks it collected.

**🛡️ Admin**
Checks and approves collectors, and manages users and listings.

---

## ✨ What's Inside

### Kitchen Side
- 🥕 Keep a list of groceries with quantity and expiry date
- ⏰ See alerts for items that will expire soon
- 📖 Get recipe ideas from the ingredients you already have
- 📅 Plan the week's meals and create a shopping list

### Sharing Side
- 📦 Post surplus food with quantity, pickup address and best-before time
- 🔎 Collectors can browse and claim food near them
- 🚦 Every listing moves through: **Available → Claimed → Collected**
- 🔔 Notifications keep donors and collectors updated

---

## 🛠️ Technologies Used

| Part | What I used |
|------|-------------|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Django |
| Database | SQLite for development, MySQL for production |
| Tools | Git, GitHub, VS Code |

---

## 📂 Code Layout

```
foodloop/
├── manage.py
├── requirements.txt
├── foodloop/      → settings and main URLs
├── accounts/      → sign up, login, roles
├── groceries/     → grocery items and expiry tracking
├── meals/         → recipes and meal planner
├── surplus/       → surplus listings and claims
├── templates/     → HTML files
└── static/        → CSS, JS, images
```

---

## 🗃️ Data I Store

| Model | Fields |
|-------|--------|
| User | name, email, password, role, location |
| GroceryItem | user, name, quantity, expiry_date |
| Recipe | title, ingredients, instructions |
| MealPlan | user, recipe, date, meal_type |
| SurplusListing | donor, food_name, quantity, pickup_address, best_before, status |
| Claim | listing, collector, claimed_at, collected_at |

---

## ▶️ Try It Yourself

You need Python and Git installed.

```bash
# get the code
git clone https://github.com/<your-username>/foodloop.git
cd foodloop

# set up a virtual environment
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate

# install packages
pip install -r requirements.txt

# create the database and an admin login
python manage.py migrate
python manage.py createsuperuser

# start the app
python manage.py runserver
```

Then open **http://127.0.0.1:8000/** in your browser.

---

## 🧭 Quick Walkthrough

1. Sign up as a **Donor** or **Collector**.
2. As a donor, add your groceries and their expiry dates.
3. Pick meals from the recipe suggestions.
4. Post any extra food as surplus.
5. As a collector, claim the listing and pick up the food.

---

## 🖼️ Screenshots

_Add your own screenshots here: home page, dashboard, meal planner, listings page._

---

## 🚀 What I Want to Add Next

- [ ] Map to see nearby listings
- [ ] AI-based recipe suggestions
- [ ] Barcode scanning to add groceries
- [ ] Mobile app

---

## 🙋 About Me

**Your Name**
Python Full Stack Development Course

📧 your-email@example.com
🔗 GitHub: [@your-username](https://github.com/your-username)
