FL-006: Project Setup and PostgreSQL Connection
21 December

Today I worked on FL-006, which is about creating a custom user model.

I went through the "Done when" section to understand what I needed to do in this task.

In this task, I need to use AbstractUser with only 4 statuses, and the team is using PostgreSQL.

Today I worked on the basic setup. I created the Django project, added an empty accounts app and connected it to PostgreSQL.

Things I learned today:

settings.py is used to add apps and set up the database.
manage.py is used to run commands like runserver and migrate.
.env is used to store the database password, and .gitignore helps keep it from being uploaded to GitHub.
The custom user model needs to be created before the first migration because changing it later can cause problems.

Next: Create the User model and set up email login.
