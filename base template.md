# FoodLoop Base Template and Site Styles (Base_Template.md)

**Stack:** Django 5.2 (LTS) templates, Bootstrap 5.3.3, one custom stylesheet.
**Task:** `templates/base.html` with Bootstrap 5, navbar (role menu placeholder), messages and footer. `static/css/site.css` with our colours and font. Works at 360 px wide. One sample page uses it.

This page is the reference for the shared page layout, and it holds the complete code of every file in the task (see [Full Code](#full-code)). Every page in every app extends `base.html`, so read this before you build a page.

---

## Files in This Task

| File | Purpose |
|---|---|
| `templates/base.html` | The shared page shell: head, navbar, messages, content area, footer, scripts |
| `static/css/site.css` | FoodLoop colours, Inter font, Bootstrap overrides, shared classes |
| `templates/sample.html` | One example page that extends `base.html` (copy it to start a new page) |
| `core/views.py` and `config/urls.py` | A small `sample` view and the `/sample/` URL to show the page |

---

## How Pages Use the Base

```mermaid
flowchart TD
    base["templates/base.html<br/>head, navbar, messages, footer, scripts"]
    css["static/css/site.css<br/>colours, font, overrides"]
    bs["Bootstrap 5.3.3 (CDN)<br/>CSS and JS bundle"]
    font["Inter (Google Fonts)"]
    sample["templates/sample.html"]
    app["App templates<br/>accounts, kitchen, planner,<br/>donations, claims"]
    bs --> base
    font --> base
    css --> base
    base --> sample
    base --> app
```

A page only writes the parts that change:

```html
{% extends "base.html" %}

{% block title %}My groceries · Food Loop{% endblock %}

{% block content %}
  <h1>My groceries</h1>
  ...
{% endblock %}
```

---

## Template Blocks

| Block | Where | Use it for |
|---|---|---|
| `title` | `<title>` | Page title. Format: `Page name · Food Loop` |
| `extra_head` | End of `<head>` | A page-only stylesheet (for example Leaflet CSS on map pages) |
| `nav_links` | Navbar left side | Replace the main links for a role (for example the volunteer menu) |
| `content` | Inside `<main class="container">` | The page itself |
| `extra_js` | Before `</body>` | A page-only script (for example Chart.js or Leaflet) |

Rules:
- Messages, the navbar and the footer come from the base. Do not repeat them in a page.
- Keep page content inside `{% block content %}`. Anything outside a block is ignored by Django.
- Do not add a second `<main>`, `<html>` or `<body>`.

---

## Page Structure

`<body>` is a flex column with `min-vh-100`, so the footer stays at the bottom on short pages.

| Part | Element | Notes |
|---|---|---|
| Navbar | `<nav class="navbar navbar-expand-md fl-navbar">` | Collapses into a menu button below 768 px |
| Main | `<main class="container py-4 py-md-5 flex-grow-1">` | Holds messages, then `content` |
| Footer | `<footer class="fl-footer py-4">` | Tagline on the left, year on the right; stacks on phones |

### Navbar

| Area | Content | Status |
|---|---|---|
| Brand | Leaf logo and "Food Loop", links to `/` | Done |
| Main links | Dashboard, My groceries, Share food, Browse offers | Links are `#` until the pages exist |
| Account area (signed in) | Dropdown with the username, a role menu placeholder and Sign out | Placeholder |
| Account area (signed out) | Sign in link | Link is `#` |
| Mobile | Toggler button, `aria-controls="mainNav"`, collapses all links | Done |

### Role Menu Placeholder

The dropdown reserves the place for role-based items. The real roles come from `accounts.UserRole`:

| Role value | Who |
|---|---|
| `food_business` | Restaurants, dhabas, cafes and other daily food businesses (MealMind and donations) |
| `event_donor` | Caterers and event hosts |
| `receiver` | NGOs, shelters and community kitchens |
| `volunteer` | Pickup volunteers |
| `admin` | Platform admins |

What is done and what is left:

| Item | Status |
|---|---|
| Dropdown opens, closes and works on a phone | Done |
| Placeholder item and Sign out link | Done (links are `#`) |
| Show different items per role | Later task |
| Role switch for users with more than one role | Later task |

> **Note for the next task:** a template cannot call `user.has_role("receiver")` because Django templates do not pass arguments to methods. The role task should add a template filter in `core/templatetags/` and then use `{% if user|has_role:"receiver" %}` in `base.html`. `user.is_staff` already works in templates today.

### Messages

Django messages show above the page content as dismissible Bootstrap alerts.

| Django level (`message.tags`) | Bootstrap class | Looks like |
|---|---|---|
| `success` | `alert-success` | Green |
| `info` | `alert-info` | Blue |
| `warning` | `alert-warning` | Amber |
| `error` | `alert-danger` | Red (Django's `error` is mapped to Bootstrap's `danger`) |
| `debug` or no tag | `alert-info` | Fallback |

In a view:

```python
from django.contrib import messages

messages.success(request, "Your offer is posted.")
messages.error(request, "That email code has expired.")
```

The `django.contrib.messages` app and its context processor must be on in `settings.py` (they are by default).

---

## Design Tokens (`static/css/site.css`)

> The colours below come from the Food Loop UI reference design. If `docs/design.md` lists different hex codes, change them in the `:root` block of `site.css` only. Nothing else needs to change.

### Colours

| Token | Value | Used for |
|---|---|---|
| `--fl-green-900` | `#155530` | Dark green: hover, dark cards, active text |
| `--fl-green-700` | `#1f6b47` | Primary buttons, links, focus ring |
| `--fl-green-100` | `#e3efe5` | Active nav item, "Fresh" badge |
| `--fl-bg` | `#f5f7f2` | Page background |
| `--fl-ink` | `#14231a` | Body text |
| `--fl-muted` | `#4f6156` | Secondary text |
| `--fl-border` | `#dfe6df` | Card and navbar borders |
| `--fl-amber-bg` / `--fl-amber-ink` | `#feecd3` / `#8a4b0b` | "Expires soon" badge |
| `--fl-red-bg` / `--fl-red-ink` | `#fde4e4` / `#9b1c1c` | "Expired" badge |

### Font

| Item | Value |
|---|---|
| Family | Inter (400, 500, 600, 700) from Google Fonts |
| Fallback | `system-ui, -apple-system, "Segoe UI", sans-serif` |
| Headings | Weight 700, slight negative letter spacing |

### Bootstrap Overrides

`site.css` loads after Bootstrap and changes Bootstrap's own variables, so normal Bootstrap classes pick up our look:

| Change | How |
|---|---|
| Body font, colour and background | `--bs-body-font-family`, `--bs-body-color`, `--bs-body-bg` |
| Primary colour (links, `btn-primary`) | `--bs-primary`, `--bs-link-color` and the `.btn-primary` variables |
| Outline buttons | `.btn-outline-primary` uses a soft grey-green border and green hover |
| Corners | `--bs-border-radius` set to 0.625 rem, large radius 1 rem |
| Focus ring | Green ring on inputs, buttons and nav links (keyboard visible) |

### Shared Classes

| Class | What it gives you |
|---|---|
| `.fl-card` | White card with border and large radius |
| `.fl-card-dark` | Dark green card with white text (the "Too much food?" card) |
| `.fl-stat` | Large number for dashboard stat cards |
| `.fl-badge` + `.fl-badge-expired` / `-soon` / `-fresh` | Status pills used for stock and expiry |
| `.fl-navbar`, `.fl-footer` | Navbar and footer styling (used by `base.html`) |

Badge meaning is fixed across the app: red = expired, amber = expiring in the next 2 to 3 days, green = fresh.

---

## Working at 360 px Wide

| Rule | How it is done |
|---|---|
| Correct scaling on phones | `<meta name="viewport" content="width=device-width, initial-scale=1">` |
| No sideways scrolling | Bootstrap `container`, `row` and `col` grid; content wraps |
| Navbar | `navbar-expand-md` collapses into a menu button below 768 px |
| Tap targets | Buttons, inputs and nav links are at least 44 px tall (inputs 48 px) |
| Smaller text on phones | Under 576 px: `h1` is 1.625 rem, stat numbers 1.625 rem, container padding 1 rem |
| Footer | Stacks into two lines on phones, sits side by side from 576 px |
| Wide tables | Wrap them in `<div class="table-responsive">` so only the table scrolls |

---

## Sample Page (`templates/sample.html`)

A dashboard-style page built only from the base, Bootstrap grid and the shared classes. It shows:

| Part | Shows |
|---|---|
| Heading row | Title, subtitle and an "+ Add grocery" button that wraps on small screens |
| Stat cards | Four cards in a `row g-3`, 2 per row on phones, 4 per row on large screens |
| "Use these first" card | List rows with a status badge and a Share button |
| "Too much food?" card | `fl-card-dark` with a call to action |

It has placeholder data only. Real pages will replace it with data from views.

### Showing it in the project

`core/views.py`:

```python
from django.shortcuts import render


def sample(request):
    return render(request, "sample.html")
```

`config/urls.py`:

```python
from core import views as core_views

urlpatterns = [
    # ...
    path("sample/", core_views.sample, name="sample"),
]
```

`config/settings/base.py` (check these are set):

```python
TEMPLATES = [{
    # ...
    "DIRS": [BASE_DIR / "templates"],
}]
STATICFILES_DIRS = [BASE_DIR / "static"]
```

Open `http://127.0.0.1:8000/sample/`.

---

## Third-Party Files Loaded

| What | Version | Where from |
|---|---|---|
| Bootstrap CSS and JS bundle | 5.3.3 | jsDelivr CDN |
| Inter font | Google Fonts | `fonts.googleapis.com` |

Bootstrap versions are pinned, so a new Bootstrap release cannot change the look by itself. The JS bundle is needed for the navbar toggler, the dropdown and dismissible alerts.

---

## Testing Checklist

Run `python manage.py runserver`, open `/sample/`, press F12 and turn on device mode.

| Check | Expected |
|---|---|
| Width 360 px | No sideways scroll; all text readable |
| Navbar at 360 px | Menu button shows; tapping opens the links and the account dropdown |
| Navbar at 1024 px | Links sit in one row; account dropdown on the right |
| Messages | Add `messages.success(request, "Test")` to the view; a green alert appears and the close button works |
| Message colours | Check `success`, `warning`, `error` and `info` |
| Footer | Stays at the bottom on a short page; wraps on phones |
| Keyboard | Tab reaches every link and button; the focus ring is visible |
| Font | DevTools shows `Inter` as the used font |
| Colours | Primary buttons are `#1f6b47`; page background is `#f5f7f2` |
| Console | No errors |

Then run the team checks: `ruff check .`, `ruff format --check .`, `python manage.py test`.

---

## Acceptance Criteria

- [x] `templates/base.html` uses Bootstrap 5 and defines `title`, `extra_head`, `nav_links`, `content` and `extra_js` blocks
- [x] Navbar with brand, main links, collapse on phones and a role menu placeholder
- [x] Django messages shown as dismissible alerts
- [x] Footer that stays at the bottom
- [x] `static/css/site.css` with FoodLoop colours and the Inter font
- [x] Works at 360 px wide
- [x] `templates/sample.html` extends the base
- [ ] Real navbar links (`{% url %}`) once pages exist (later tasks)
- [ ] Role-based menu items and role switch (later task)

---

## Notes for Other Tasks

| Topic | Guidance |
|---|---|
| New page | Copy `sample.html`, keep the `extends` line and put content in `{% block content %}` |
| Forms | Use Bootstrap form classes (`form-control`, `form-select`, `form-label`). The shared `templates/includes/form.html` belongs to another task |
| Maps and charts | Load Leaflet or Chart.js in `extra_head` and `extra_js`, never in `base.html` |
| New colours | Add a token to `:root` in `site.css`, do not hard-code hex codes in templates |
| Images | Always add `alt` text (the README requires it) |
| Times | Use the shared template filters from `core` so times show in Asia/Kolkata |

---

## Known Limits

- Navbar links are placeholders (`#`) until the other pages exist.
- The role menu shows no real role items yet.
- Bootstrap and the font load from CDNs, so the page needs internet access. Self-hosting them is possible later if the team wants it.
- The colours are taken from the UI reference and should be checked against `docs/design.md`.

---

## Full Code

Copy each block into the file named in its heading.

### `templates/base.html`

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Food Loop{% endblock %}</title>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
  <link rel="stylesheet" href="{% static 'css/site.css' %}">
  {% block extra_head %}{% endblock %}
</head>
<body class="d-flex flex-column min-vh-100">

  <nav class="navbar navbar-expand-md fl-navbar">
    <div class="container">
      <a class="navbar-brand" href="/">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#1f6b47" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19C4 10 9 4 20 4c0 11-6 16-15 15z"/><path d="M5 19c3-5 6-8 10-10"/></svg>
        Food Loop
      </a>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav"
              aria-controls="mainNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="mainNav">
        <ul class="navbar-nav me-auto mb-2 mb-md-0 gap-md-1">
          {% block nav_links %}
          <li class="nav-item"><a class="nav-link" href="#">Dashboard</a></li>
          <li class="nav-item"><a class="nav-link" href="#">My groceries</a></li>
          <li class="nav-item"><a class="nav-link" href="#">Share food</a></li>
          <li class="nav-item"><a class="nav-link" href="#">Browse offers</a></li>
          {% endblock %}
        </ul>

        {# ROLE MENU PLACEHOLDER: replace the checks below with your real roles #}
        <ul class="navbar-nav">
          {% if user.is_authenticated %}
          <li class="nav-item dropdown">
            <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
              {{ user.get_username }}
            </a>
            <ul class="dropdown-menu dropdown-menu-end">
              {# Roles live in accounts.UserRole (food_business, event_donor, receiver, volunteer, admin). #}
              {# Templates cannot call user.has_role('x') with an argument, so a later task adds a #}
              {# template filter in core/templatetags and these become {% if user|has_role:"receiver" %}. #}
              {# Role switch (users with more than one role) also goes here. #}
              <li><a class="dropdown-item" href="#">Role menu item (placeholder)</a></li>
              <li><hr class="dropdown-divider"></li>
              <li><a class="dropdown-item" href="#">Sign out</a></li>
            </ul>
          </li>
          {% else %}
          <li class="nav-item"><a class="nav-link" href="#">Sign in</a></li>
          {% endif %}
        </ul>
      </div>
    </div>
  </nav>

  <main class="container py-4 py-md-5 flex-grow-1">
    {% if messages %}
      {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags|default:'info' }}{% endif %} alert-dismissible fade show" role="alert">
        {{ message }}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>
      {% endfor %}
    {% endif %}

    {% block content %}{% endblock %}
  </main>

  <footer class="fl-footer py-4">
    <div class="container d-flex flex-column flex-sm-row justify-content-between gap-2">
      <span>Reducing food waste. Sharing food. Building a better community.</span>
      <span>&copy; {% now "Y" %} Food Loop</span>
    </div>
  </footer>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
  {% block extra_js %}{% endblock %}
</body>
</html>
```

### `static/css/site.css`

```css
/* Food Loop site styles. Loaded after Bootstrap so these override it. */

:root {
  --fl-green-900: #155530;
  --fl-green-700: #1f6b47;
  --fl-green-100: #e3efe5;
  --fl-bg: #f5f7f2;
  --fl-ink: #14231a;
  --fl-muted: #4f6156;
  --fl-border: #dfe6df;
  --fl-amber-bg: #feecd3;
  --fl-amber-ink: #8a4b0b;
  --fl-red-bg: #fde4e4;
  --fl-red-ink: #9b1c1c;

  /* Point Bootstrap at our palette and font */
  --bs-body-font-family: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --bs-body-color: var(--fl-ink);
  --bs-body-bg: var(--fl-bg);
  --bs-primary: var(--fl-green-700);
  --bs-primary-rgb: 31, 107, 71;
  --bs-link-color: var(--fl-green-700);
  --bs-link-hover-color: var(--fl-green-900);
  --bs-border-color: var(--fl-border);
  --bs-border-radius: 0.625rem;
  --bs-border-radius-lg: 1rem;
}

body { -webkit-font-smoothing: antialiased; }
h1, h2, h3, .navbar-brand { font-weight: 700; letter-spacing: -0.01em; }
.text-muted, .text-body-secondary { color: var(--fl-muted) !important; }

/* Buttons */
.btn { font-weight: 600; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; }
.btn-primary {
  --bs-btn-bg: var(--fl-green-700);
  --bs-btn-border-color: var(--fl-green-700);
  --bs-btn-hover-bg: var(--fl-green-900);
  --bs-btn-hover-border-color: var(--fl-green-900);
  --bs-btn-active-bg: var(--fl-green-900);
  --bs-btn-active-border-color: var(--fl-green-900);
  --bs-btn-disabled-bg: var(--fl-green-700);
  --bs-btn-disabled-border-color: var(--fl-green-700);
}
.btn-outline-primary {
  --bs-btn-color: var(--fl-green-900);
  --bs-btn-border-color: #b9c7bd;
  --bs-btn-hover-bg: var(--fl-green-100);
  --bs-btn-hover-color: var(--fl-green-900);
  --bs-btn-hover-border-color: #b9c7bd;
  --bs-btn-active-bg: var(--fl-green-100);
  --bs-btn-active-color: var(--fl-green-900);
}
.form-control, .form-select { min-height: 48px; border-color: #9fb5a6; }
.form-control:focus, .form-select:focus, .btn:focus-visible, .nav-link:focus-visible {
  border-color: var(--fl-green-700);
  box-shadow: 0 0 0 0.25rem rgba(31, 107, 71, 0.25);
}

/* Navbar */
.fl-navbar { background: #fff; border-bottom: 1px solid var(--fl-border); }
.fl-navbar .navbar-brand { display: inline-flex; align-items: center; gap: .5rem; color: var(--fl-ink); }
.fl-navbar .nav-link { color: #3f5246; min-height: 44px; display: flex; align-items: center; border-radius: .625rem; padding-inline: .875rem; }
.fl-navbar .nav-link:hover { background: var(--fl-green-100); }
.fl-navbar .nav-link.active { background: var(--fl-green-100); color: var(--fl-green-900); font-weight: 600; }
.fl-navbar .dropdown-item { min-height: 44px; display: flex; align-items: center; }

/* Cards */
.fl-card { background: #fff; border: 1px solid var(--fl-border); border-radius: 1rem; padding: 1.25rem; }
.fl-card-dark { background: var(--fl-green-900); border-color: var(--fl-green-900); color: #fff; }
.fl-stat { font-size: 2rem; font-weight: 700; line-height: 1.1; }

/* Status badges */
.fl-badge { display: inline-block; padding: .25rem .75rem; border-radius: 1rem; font-size: .75rem; font-weight: 600; }
.fl-badge-expired { background: var(--fl-red-bg); color: var(--fl-red-ink); }
.fl-badge-soon { background: var(--fl-amber-bg); color: var(--fl-amber-ink); }
.fl-badge-fresh { background: var(--fl-green-100); color: var(--fl-green-900); }

/* Sticky footer */
.fl-footer { border-top: 1px solid var(--fl-border); background: #fff; color: var(--fl-muted); font-size: .875rem; }

/* Narrow phones (360 px) */
@media (max-width: 575.98px) {
  h1 { font-size: 1.625rem; }
  main.container { padding-inline: 1rem; }
  .fl-stat { font-size: 1.625rem; }
}
```

### `templates/sample.html`

```html
{% extends "base.html" %}

{% block title %}Dashboard · Food Loop{% endblock %}

{% block content %}
<div class="d-flex flex-wrap justify-content-between align-items-start gap-3 mb-4">
  <div>
    <h1 class="mb-1">Good morning</h1>
    <p class="text-muted mb-0">Here is what needs your attention today.</p>
  </div>
  <a href="#" class="btn btn-primary">+ Add grocery</a>
</div>

<div class="row g-3 mb-4">
  <div class="col-6 col-lg-3"><div class="fl-card"><div class="text-muted small">Items tracked</div><div class="fl-stat">24</div></div></div>
  <div class="col-6 col-lg-3"><div class="fl-card"><div class="text-muted small">Expiring in 3 days</div><div class="fl-stat" style="color:var(--fl-amber-ink)">5</div></div></div>
  <div class="col-6 col-lg-3"><div class="fl-card"><div class="text-muted small">Expired</div><div class="fl-stat" style="color:var(--fl-red-ink)">2</div></div></div>
  <div class="col-6 col-lg-3"><div class="fl-card"><div class="text-muted small">Shared this month</div><div class="fl-stat" style="color:var(--fl-green-900)">7</div></div></div>
</div>

<div class="row g-3">
  <div class="col-lg-8">
    <section class="fl-card">
      <h2 class="h5 mb-3">Use these first</h2>
      <ul class="list-unstyled mb-0">
        <li class="d-flex justify-content-between align-items-center gap-3 py-3 border-top">
          <div><div class="fw-semibold">Baby spinach</div><span class="fl-badge fl-badge-expired mt-1">Expired</span></div>
          <a href="#" class="btn btn-outline-primary">Share</a>
        </li>
        <li class="d-flex justify-content-between align-items-center gap-3 py-3 border-top">
          <div><div class="fw-semibold">Greek yogurt</div><span class="fl-badge fl-badge-soon mt-1">Expires in 2 days</span></div>
          <a href="#" class="btn btn-outline-primary">Share</a>
        </li>
        <li class="d-flex justify-content-between align-items-center gap-3 py-3 border-top">
          <div><div class="fw-semibold">Sourdough loaf</div><span class="fl-badge fl-badge-fresh mt-1">Fresh</span></div>
          <a href="#" class="btn btn-outline-primary">Share</a>
        </li>
      </ul>
    </section>
  </div>
  <div class="col-lg-4">
    <section class="fl-card fl-card-dark">
      <h2 class="h5">Too much food?</h2>
      <p>Offer surplus to neighbours before it goes to waste.</p>
      <a href="#" class="btn btn-light">Post a food offer</a>
    </section>
  </div>
</div>
{% endblock %}
```

### Sample view and URL (optional, to open the page in the running project)

```python
# core/views.py
from django.shortcuts import render


def sample(request):
    return render(request, "sample.html")
```

```python
# config/urls.py
from core import views as core_views

urlpatterns = [
    # ...
    path("sample/", core_views.sample, name="sample"),
]
```
