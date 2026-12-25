# FL-006: Custom User Model and Migration
22 December

Today I worked on the main part of FL-006, the custom user model, inside the team's Django project (the FL-001 setup).

I created the User model in the accounts app using AbstractUser. I removed the username, so users now log in with their email. I added the extra fields the task asks for: phone, consent_at, status and is_email_verified. Email and phone are unique, so two users cannot have the same one. Status has 4 choices (pending, active, rejected, suspended), and a new user starts as pending.

Because there is no username, I added a small UserManager with create_user(), which needs an email and a password. Email is saved in small letters, and an empty phone is saved as nothing, so many users can leave the phone empty.

I set AUTH_USER_MODEL in settings.py before the first migration, recreated my local database so the first migrate runs with the custom user, and created the migration file, which makes the user table in PostgreSQL.

Things I learned today:
- AbstractUser already gives password handling, login and the active, staff and superuser fields, so I only add what is new.
- Django's default create_user expects a username, so a custom user without one needs its own manager.
- A migration is the file that turns the model into a real table in the database.
- AUTH_USER_MODEL must be set before the first migrate, because changing the user model later is hard.

Next: Add the user admin page.
