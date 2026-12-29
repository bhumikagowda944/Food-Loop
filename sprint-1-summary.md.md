# Sprint 1 Summary: Sai Harshitha I

## What I did

| Task | Work done |
|---|---|
| README | Worked on the FoodLoop README.md, covering the problem, the solution, MealMind, the Surplus Food Connector, features, pages and roadmap. |
| Schema | Worked on Schema.md, which lists the Django models, fields, constraints and indexes for the six apps. |
| FL-027 | Prepared the cook interview for the planner and interviewed a cook at a mess. Wrote the 10 questions, recorded the answers and noted the points that change our plan in `docs/research/planner.md`. |
| FL-016 | Dishes and recipes list (CSV). Created `docs/data/dishes.csv` with 30 common dishes and the grams or ml of each ingredient per portion. Every ingredient name was checked against `ingredients.csv`. |
| Project setup | Cloned the project branch and installed PostgreSQL to run the project on my laptop. |

## What I learned

- **Git and GitHub:** how to clone a branch, work on a task branch named like `FL-xxx-short-name`, make commits, open a pull request and get a teammate's approval. A commit hash identifies each commit.
- **Django project structure:** the project has six apps (accounts, kitchen, planner, donations, claims and core), and each has its own models.
- **Database design:** how models are linked with foreign keys, and how check and unique constraints keep the data correct, for example one claim per receiver per donation.
- **User research:** asking a real cook showed me how kitchens plan their quantities. They begin with the expected number of customers and look mainly at last week's demand, and this can differ from what we assumed.
- **Working with data (FL-016):** a dish list must use the same names as the ingredient list, so I checked every name before saving the file.
- **Team rules:** file names use only letters, numbers, - and _. We never commit .env, and nobody merges their own pull request.
