# Food Loop

### Reducing Food Waste. Sharing Food. Building a Better Community.

Food Loop is a Django-based web application planned to help people
manage groceries before they expire and connect surplus food with people
who need it.

The goal is to reduce avoidable food waste, encourage responsible
grocery management, and make community food sharing easier.

> **Project status:** Planning and initial setup. Features and technical
> details below describe the intended project and will be updated as
> development progresses.

## Project Objectives

-   Help users keep track of groceries and their expiry dates.
-   Encourage people to use food before it expires.
-   Give people a way to offer surplus food to others.
-   Help connect food donors with people who can use the food.
-   Promote more sustainable food habits.

## Planned Features

### User accounts

-   User registration and login.
-   Personal dashboard.

### Grocery management

-   Add, view, update, and remove grocery items.
-   Record purchase and expiry dates.
-   Identify items approaching expiry and items that have expired.

### Food sharing

-   Post details of surplus food available to share.
-   Browse available food offers.
-   Allow interested users to contact or request food, subject to the
    final workflow.

### Expiry awareness

-   Highlight groceries that are nearing their expiry dates.
-   Explore reminders to help users use food in time.

## Planned Technology Stack

  Technology       Intended use
  ---------------- --------------------------------------------------------
  Python           Backend programming language
  Django           Web application framework
  HTML             Page structure
  CSS              Styling
  JavaScript       Browser-side interactivity, if needed
  SQLite           Initial development database, subject to project setup
  Git and GitHub   Version control and source-code hosting

The final technology stack will be confirmed during implementation.

## Planned Architecture

Food Loop will use Django's Model-View-Template (MVT) pattern:

-   **Models:** Define and manage application data.
-   **Views:** Handle requests and application logic.
-   **Templates:** Render the user interface.
-   **URL configuration:** Connect URLs to the appropriate views.

## Proposed Project Structure

The structure below is an initial proposal and may change as the
application is built.

``` text
food-loop/
├── manage.py
├── requirements.txt
├── README.md
├── foodloop/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── users/
├── groceries/
├── food_sharing/
├── templates/
└── static/
    ├── css/
    ├── js/
    └── images/
```

## Getting Started

The setup instructions will be completed and verified once the Django
project and its dependencies have been created.

### Prerequisites

-   Python 3
-   pip
-   Git (optional)

### Planned local setup

After the project files and `requirements.txt` are available, the
expected setup will be similar to:

``` bash
git clone <YOUR_REPOSITORY_URL>
cd food-loop

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open `http://127.0.0.1:8000/` in a browser.

> These are standard Django development commands. Confirm the repository
> URL, dependencies, and project configuration before using them.

## Screenshots and Demo

Screenshots and a demo link will be added after the user interface has
been implemented.

## Future Improvements

Potential improvements include:

-   Grocery expiry notifications.
-   Location-aware food sharing.
-   Food donation and collection tracking.
-   Food waste reduction statistics.
-   Additional community features.

## Contributing

This project is currently under development. Contribution guidelines
will be added when the development workflow is established.

## License

No license has been selected yet. License information will be added when
one is chosen.

## Author

**Afnan**

**Food Loop** --- Built with the goal of reducing food waste and helping
surplus food reach people who need it.
