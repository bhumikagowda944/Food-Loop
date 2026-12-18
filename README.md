
1. 🌍 FoodLoop Introduction

FoodLoop is a web-based food donation and management platform developed as a team project to reduce food wastage and support people in need.

Every day, restaurants, hotels, supermarkets and households waste large amounts of food, while many people struggle to access sufficient meals.

FoodLoop aims to bridge this gap by connecting food donors, NGOs and food receivers through a centralized digital platform.

Our platform helps users donate surplus food, discover available donations, schedule food pickups and manage donation activities efficiently.

Our mission is to create a community where surplus food is shared instead of wasted.

2. 📑 Table of Contents

1. Problem Statement
2. Solution Overview
3. How It Works
4. Account Verification Flow
5. Donation Flow
6. Planner Flow
7. Example
8. Business Rules
9. Users and Roles
10. Features
11. Donation Status Lifecycle
12. Pages
13. System Architecture
14. API Overview
15. Database Design
16. Tech Stack
17. Project Structure
18. Get Started
19. Environment Variables
20. Teams and Responsibilities
21. Roadmap
22. Risks and Safety
23. Contribution
24. License

3. 🚨 Problem Statement

Food wastage is a major social and environmental problem.

- Restaurants and hotels throw away surplus food.
- Supermarkets discard food nearing its expiry date.
- NGOs struggle to find available food donations.
- People in need may not know where free food is available.
- There is no centralized system to manage food donations and pickups.

Problem: There is a need for a reliable platform that connects food donors with people and organizations that need food.

4. 💡 Solution Overview

FoodLoop provides a centralized platform to manage food donations and reduce food waste.

Our solution allows:

- Donors to register and upload available food details.
- NGOs to discover and request food donations.
- Receivers to find available food.
- Users to schedule food pickups.
- Admins to monitor donations and users.
- The system to track donation status.

5. 🔄 How It Works

1. Users create an account.
2. Users verify their account.
3. Donors log in and add food details.
4. Available donations are displayed.
5. NGOs or receivers browse food listings.
6. Interested receivers submit requests.
7. Donors approve or reject requests.
8. Pickup is scheduled.
9. Food is collected.
10. Donation status is updated to completed.

6. 🔐 Account Verification Flow

Account verification helps maintain trust and security.

Steps:

1. User registers with basic details.
2. User provides email and contact information.
3. System sends an OTP or verification link.
4. User completes verification.
5. Admin reviews organization accounts where required.
6. Verified users can access their permitted features.

Account statuses:

- Pending
- Verified
- Rejected
- Suspended

7. 🍱 Donation Flow

The donation process allows donors to share surplus food.

Steps:

1. Donor logs into FoodLoop.
2. Selects Add Donation.
3. Enters food name and description.
4. Adds quantity and food category.
5. Uploads food images.
6. Provides preparation and expiry information.
7. Adds pickup location.
8. Publishes the donation.
9. Receiver requests the donation.
10. Donor confirms the request.
11. Pickup is completed.

8. 📅 Planner Flow

The planner module helps coordinate food collection.

Steps:

1. Receiver selects an available donation.
2. Receiver checks the pickup location.
3. Receiver chooses an available pickup time.
4. Pickup request is submitted.
5. Donor confirms the schedule.
6. Both parties receive pickup details.
7. Food is collected.
8. Planner updates the pickup status.

Planner features:

- Pickup scheduling.
- Available time slots.
- Pickup reminders.
- Donation calendar.
- Pickup status tracking.

9. 📝 Example

Example: Restaurant Food Donation

A restaurant has 30 surplus food packets after lunch.

1. Restaurant logs into FoodLoop.
2. Adds 30 food packets as a donation.
3. An NGO discovers the available donation.
4. NGO requests all 30 packets.
5. Restaurant approves the request.
6. NGO schedules a pickup.
7. NGO collects the food.
8. Donation is marked as completed.

Result: Surplus food is distributed instead of being wasted.

10. 📋 Business Rules

- Only registered users can access protected features.
- Donors must provide accurate food information.
- Food quantity must be greater than zero.
- Expired food cannot be listed for donation.
- Food must be safe and suitable for consumption.
- Receivers cannot request more food than the available quantity.
- Donors must confirm donation requests.
- Pickup must happen within the specified availability period.
- Completed donations cannot be requested again.
- Admins can suspend accounts that violate platform rules.

11. 👥 Users and Roles

User Role| Responsibilities
Admin| Manage users, donations and reports
Donor| Add and manage food donations
NGO| Find and request food donations
Receiver| Browse and collect available food
Planner| Coordinate pickup schedules

12. ⭐ Features

User Features

- Registration and login.
- Profile management.
- Account verification.
- Password management.

Donor Features

- Add food donations.
- Upload food images.
- Manage donation listings.
- Approve or reject requests.

Receiver Features

- Browse available food.
- Search donations.
- Request food.
- Track donation status.

Planner Features

- Schedule pickups.
- Manage pickup dates.
- View upcoming collections.
- Track pickup progress.

Admin Features

- Manage users.
- Verify accounts.
- Monitor donations.
- View reports and statistics.

13. 🔁 Donation Status Lifecycle

Each donation moves through different stages.

Created
   |
   v
Available
   |
   v
Requested
   |
   v
Approved
   |
   v
Pickup Scheduled
   |
   v
Collected
   |
   v
Completed

Other possible statuses:

- Rejected
- Cancelled
- Expired

14. 📄 Pages

The FoodLoop application includes the following planned pages:

Page| Purpose
Home| Introduce FoodLoop
Register| Create an account
Login| User authentication
Dashboard| Display user activities
Food Listings| Show available donations
Add Donation| Upload food details
Donation Details| View donation information
Planner| Manage pickups
My Donations| Track donations
Profile| Manage user information
Admin Dashboard| Manage the platform
Reports| Display donation statistics

15. 🏗️ System Architecture

FoodLoop follows a three-layer architecture.

1. Presentation Layer

- HTML
- CSS
- JavaScript
- User interface

2. Application Layer

- Python
- Flask
- Business logic
- API handling
- Authentication

3. Database Layer

- MySQL
- User information
- Donation records
- Pickup schedules

        USERS
          |
          v
    FRONTEND (HTML/CSS/JS)
          |
          v
      BACKEND (FLASK)
          |
     -------------
     |           |
     v           v
 AUTHENTICATION  DONATION
     |           |
     -------------
          |
          v
      MYSQL DATABASE
          |
          v
      ADMIN REPORTS

16. 🔌 API Overview

The backend can provide REST APIs for different operations.

Method| Endpoint| Purpose
POST| /api/register| Register user
POST| /api/login| User login
POST| /api/verify| Verify account
GET| /api/donations| Get donations
POST| /api/donations| Add donation
GET| /api/donations/id| Get donation details
PUT| /api/donations/id| Update donation
POST| /api/requests| Request donation
GET| /api/requests| View requests
POST| /api/planner| Schedule pickup
GET| /api/planner| View pickup schedules
GET| /api/admin/reports| View reports

These are proposed API endpoints for development.

17. 🗄️ Database Design

The application can use the following database tables.

Users Table

- user_id
- name
- email
- password
- phone
- role
- verification_status

Donations Table

- donation_id
- donor_id
- food_name
- description
- quantity
- food_category
- expiry_date
- pickup_location
- donation_status

Requests Table

- request_id
- donation_id
- receiver_id
- requested_quantity
- request_status

Planner Table

- planner_id
- request_id
- pickup_date
- pickup_time
- pickup_status

Feedback Table

- feedback_id
- user_id
- rating
- comments

18. 🛠️ Tech Stack

Technology| Purpose
HTML| Structure
CSS| Styling
JavaScript| Frontend functionality
Python| Backend programming
Flask| Backend framework
MySQL| Database management
Git| Version control
GitHub| Team collaboration
VS Code| Code editor

19. 📂 Project Structure

FoodLoop/
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── donations.html
│   ├── planner.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── backend/
│   ├── app.py
│   ├── routes.py
│   ├── database.py
│   ├── models.py
│   └── authentication.py
│
├── database/
│   └── foodloop.sql
│
├── uploads/
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md

20. 🚀 Get Started

Follow these steps to run FoodLoop locally.

Step 1: Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

Step 2: Open the project

cd FoodLoop

Step 3: Create a virtual environment

python -m venv venv

Step 4: Activate the environment

Windows:

venv\Scripts\activate

Step 5: Install dependencies

pip install -r requirements.txt

Step 6: Configure environment variables

Create a ".env" file using ".env.example" as a template.

Step 7: Set up the database

Create the MySQL database and import the provided SQL file.

Step 8: Run the application

python backend/app.py

Step 9: Open the application

Visit the local URL displayed in your terminal, usually:

http://127.0.0.1:5000

21. 🔑 Environment Variables

The application can use the following environment variables.

SECRET_KEY=your_secret_key
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_database_password
DATABASE_NAME=foodloop

Important: Never upload your actual passwords, secret keys or private credentials to GitHub.

22. 👨‍💻 Teams and Responsibilities

Our project is developed collaboratively by a team.

Team Role| Responsibility
Team Leader| Project coordination
Frontend Developer| UI design and webpages
Backend Developer| Python and Flask development
Database Developer| MySQL and database design
Testing Team| Testing and bug fixing
Documentation Team| README and project documentation

Team members can share responsibilities depending on team size.

23. 🗺️ Roadmap

Phase 1 – Planning

- Identify the problem.
- Finalize project requirements.
- Design the system architecture.

Phase 2 – UI Development

- Design homepage.
- Create login and registration pages.
- Build dashboards.

Phase 3 – Backend Development

- Develop authentication.
- Implement donation management.
- Develop pickup scheduling.

Phase 4 – Database Integration

- Create database tables.
- Connect backend with MySQL.
- Test database operations.

Phase 5 – Testing

- Test user registration.
- Test donation requests.
- Test pickup scheduling.
- Fix errors and bugs.

Phase 6 – Deployment

- Deploy the application.
- Update documentation.
- Present the final project.

24. ⚠️ Risks and Safety

FoodLoop focuses on responsible food donation.

Important safety considerations:

- Only suitable and safe food should be donated.
- Expired food must not be distributed.
- Food preparation and storage information should be provided.
- Food handling and transportation must follow applicable food safety guidelines.
- User information must be protected.
- Passwords must be securely hashed.
- Only authorized users should access administrative features.
- Suspicious donations should be reported and reviewed.

25. 🤝 Contribution

FoodLoop is a collaborative team project.

Team members can contribute by:

1. Forking the repository.
2. Creating a new branch.
3. Developing assigned features.
4. Testing their changes.
5. Committing their code.
6. Creating a pull request.
7. Reviewing and merging approved changes.

Example:

git checkout -b feature/donation-module
git add .
git commit -m "Added donation module"
git push origin feature/donation-module

We welcome ideas and improvements that help make FoodLoop better.

26. 📜 License

This project is developed for educational purposes and social impact.
