# Food-Loop
Food Loop – Group Project
expiry alerts.

It brings food planning and food sharing together in one platform.

Food Loop

> Plan more. Waste less. Share more.

Food Loop is a food-management and sharing platform designed to help households, communities, restaurants, and food organizations reduce waste. It helps users plan meals, track available food, receive expiry reminders, and share surplus food with people nearby.

Table of Contents
• About the Project
• The Problem
• Our Solution
• Core Features
• How Food Loop Works
• Suggested Technology Stack
• System Architecture
• Project Structure
• Getting Started
• Environment Variables
• Database Design
• API Structure
• Development Roadmap
• Testing
• Security and Privacy
• Contributing
• License

About the Project

Food Loop turns food management into a simple loop:

``text
Plan -> Buy -> Track -> Use -> Share -> Repeat
`

The platform gives users a clear view of the food they already have, helps them plan how to use it, and provides a safe way to share anything they cannot consume.

Mission

To make responsible food use easy, practical, and accessible for everyone.

Vision

A future where usable food reaches people instead of landfills.

The Problem

Food is often wasted because people:

• Buy items they already have.
• Forget expiry dates.
• Plan meals without checking available ingredients.
• Prepare or purchase more food than they need.
• Have no simple way to share surplus food locally.

At the same time, many people and community organizations need access to affordable or donated food.

Our Solution

Food Loop brings planning, tracking, reminders, and sharing into one platform.

Users can:

• Maintain a digital food inventory.
• See which items should be used first.
• Create meal plans from available ingredients.
• Receive expiry alerts.
• publish surplus food for local collection.
• Request or reserve shared food.
• Track how much food and money they save.

Core Features
Smart Food Inventory

Users can add food manually, scan a barcode, or upload a receipt. Each item can include:

• Name and category
• Quantity and unit
• Purchase and expiry dates
• Storage location
• Ownership type
• Optional photo and notes

Expiry Reminders

The platform highlights items that are:

• Fresh
• Expiring soon
• Expired
• Donated, reserved, or collected

Users can receive in-app, email, or push notifications before food expires.

Meal Planning

Users can create daily or weekly meal plans based on:

• Food already available
• Dietary preferences
• Number of servings
• Preparation time
• Expiring ingredients

Surplus Food Sharing

Users can list safe, usable food they no longer need. A listing can include:

• Item description and quantity
• Collection area
• Available collection window
• Allergy information
• Storage instructions
• Photo and collection notes

Community Network

Individuals, restaurants, grocery stores, charities, and community groups can participate in local sharing loops.

Impact Dashboard

Users can view estimates of:

• Food rescued
• Meals shared
• Money saved
• Waste avoided
• Community contributions

How Food Loop Works
Create an account and select an individual or organization profile.
Add food items to the digital inventory.
Review recommendations based on expiry dates and available quantities.
Plan meals around food that should be used first.
Share surplus items that cannot be consumed in time.
Reserve and collect food through an agreed collection process.
View the impact created by reducing waste and supporting the community.

Suggested Technology Stack

The stack can be changed according to the team's skills and deployment requirements.

| Layer | Suggested Technology | Purpose |
|---|---|---|
| Frontend | React or Next.js | Responsive web interface |
| Mobile | React Native or Flutter | Android and iOS applications |
| Backend | Node.js with Express or NestJS | API and business logic |
| Database | PostgreSQL | Relational application data |
| Authentication | JWT, OAuth, or managed authentication | Secure access |
| File storage | Cloud object storage | Food and profile images |
| Maps | Google Maps or OpenStreetMap | Location and collection points |
| Notifications | Firebase Cloud Messaging | Push notifications |
| Testing | Jest, Vitest, and Playwright | Unit and end-to-end tests |
| Deployment | Docker and a cloud platform | Consistent deployment |

System Architecture

`text
Web or Mobile Client
        |
        v
     REST API
        |
        +-------------------+
        |                   |
        v                   v
 Authentication        Notification Service
        |
        v
 Business Logic
        |
        +-------------------+
        |                   |
        v                   v
   PostgreSQL          File Storage
`

Keep the first version as a modular monolith rather than immediately using microservices. This reduces complexity while allowing individual modules to be separated later if needed.

Suggested backend modules:

• Authentication
• User profiles
• Food inventory
• Meal planning
• Sharing listings
• Reservations
• Notifications
• Impact reporting
• Administration

Project Structure

The following structure assumes a single repository containing a web application, backend API, and shared packages:

`text
food-loop/
├── apps/
│   ├── web/
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   ├── pages/
│   │   │   ├── services/
│   │   │   └── styles/
│   │   └── package.json
│   └── api/
│       ├── src/
│       │   ├── config/
│       │   ├── controllers/
│       │   ├── middleware/
│       │   ├── modules/
│       │   ├── routes/
│       │   ├── services/
│       │   └── utils/
│       ├── tests/
│       └── package.json
├── packages/
│   ├── shared-types/
│   ├── validation/
│   └── ui/
├── database/
│   ├── migrations/
│   └── seed/
├── docs/
├── .env.example
├── docker-compose.yml
├── package.json
└── README.md
`

Getting Started
Prerequisites

Install the following software:

• Node.js 20 or newer
• npm 10 or newer
• PostgreSQL 15 or newer
• Git
• Docker and Docker Compose, if using containers

Installation

Clone the repository:

`bash
git clone https://github.com/your-organization/food-loop.git
cd food-loop
`

Install dependencies:

`bash
npm install
`

Create the local environment file:

`bash
cp .env.example .env
`

Start the local database:

`bash
docker compose up -d database
`

Run database migrations:

`bash
npm run db:migrate
`

Add development data:

`bash
npm run db:seed
`

Start the development applications:

`bash
npm run dev
`

The web application will usually be available at:

`text
http://localhost:3000
`

The API will usually be available at:

`text
http://localhost:4000
`

> Update these commands and URLs when the final framework and repository scripts are confirmed.

Environment Variables

Create a .env file using the following example:

`dotenv
NODEENV=development

WEBURL=http://localhost:3000
APIURL=http://localhost:4000
APIPORT=4000

DATABASEURL=postgresql://foodloop:password@localhost:5432/foodloop

JWTSECRET=replace-with-a-long-random-secret
JWTEXPIRESIN=7d

STORAGEBUCKET=
STORAGEREGION=
STORAGEACCESSKEY=
STORAGESECRETKEY=

MAPSAPIKEY=

EMAILFROM=
EMAILSERVICEAPIKEY=

PUSHNOTIFICATIONKEY=
`

Never commit real credentials or production secrets to the repository.

Database Design

A simple initial data model can contain the following entities:

| Entity | Purpose |
|---|---|
| users | Authentication and account status |
| profiles | User or organization information |
| fooditems | Items stored in a user's inventory |
| mealplans | Planned meals and dates |
| mealingredients | Food items assigned to meals |
| sharinglistings | Surplus food offered to others |
| reservations | Requests and collection status |
| notifications | Alerts and reminders |
| impactrecords | Food saved, shared, or consumed |
| reports | Safety or conduct reports |

Important relationships:

`text
User 1 ---> many Food Items
User 1 ---> many Meal Plans
User 1 ---> many Sharing Listings
Sharing Listing 1 ---> many Reservations
User 1 ---> many Notifications
`

Store precise locations carefully. Public API responses should expose an approximate area rather than a private home address until a collection is confirmed.

API Structure

A versioned REST API could use these endpoints:

`text
POST   /api/v1/auth/register
POST   /api/v1/auth/login
GET    /api/v1/profile
PATCH  /api/v1/profile

GET    /api/v1/food-items
POST   /api/v1/food-items
GET    /api/v1/food-items/:id
PATCH  /api/v1/food-items/:id
DELETE /api/v1/food-items/:id

GET    /api/v1/meal-plans
POST   /api/v1/meal-plans
PATCH  /api/v1/meal-plans/:id
DELETE /api/v1/meal-plans/:id

GET    /api/v1/listings
POST   /api/v1/listings
GET    /api/v1/listings/:id
PATCH  /api/v1/listings/:id
DELETE /api/v1/listings/:id

POST   /api/v1/listings/:id/reservations
PATCH  /api/v1/reservations/:id
GET    /api/v1/notifications
GET    /api/v1/impact
`

A standard API response can follow this structure:

`json
{
  "success": true,
  "data": {},
  "message": "Request completed successfully"
}
`

A standard error response can use:

`json
{
  "success": false,
  "error": {
    "code": "VALIDATIONERROR",
    "message": "The submitted data is invalid",
    "details": []
  }
}
`

Minimum Viable Product

The first release should focus on validating the core idea.

Include
• Account registration and login
• User profiles
• Manual inventory management
• Expiry tracking
• Basic notifications
• Surplus food listings
• Search by approximate location
• Reservation and collection status
• Simple impact statistics
• Basic moderation tools

Add Later
• Barcode and receipt scanning
• Recipe recommendations
• AI-assisted meal planning
• Organization dashboards
• Real-time messaging
• Trust scores and verification
• Multilingual support
• Advanced impact analytics

Development Roadmap
Phase 1: Foundation
• Confirm user requirements.
• Create wireframes and user journeys.
• Set up the repository and development environment.
• Design the database.
• Implement authentication and profiles.

Phase 2: Food Management
• Build food inventory operations.
• Add expiry status calculations.
• Create reminder rules.
• Build the inventory dashboard.

Phase 3: Sharing Loop
• Create sharing listings.
• Add location-based discovery.
• Implement reservations.
• Add collection confirmation and listing history.

Phase 4: Planning and Impact
• Create meal-planning tools.
• Add use-first recommendations.
• Calculate food saved and shared.
• Build the impact dashboard.

Phase 5: Quality and Release
• Complete accessibility checks.
• Test security and privacy controls.
• Improve performance.
• Conduct user testing.
• Prepare production deployment.

Testing

Run all tests:

`bash
npm test
`

Run tests in watch mode:

`bash
npm run test:watch
`

Run end-to-end tests:

`bash
npm run test:e2e
`

Run formatting and quality checks:

`bash
npm run lint
npm run format:check
npm run typecheck
`

Tests should cover:

• Authentication and authorization
• Inventory creation and updates
• Expiry calculations
• Listing visibility
• Reservation conflicts
• Notification rules
• Private location handling
• Impact calculations

Security and Privacy

Food Loop may process personal details, location information, and food-safety data. The project should:

• Hash passwords with a proven password-hashing algorithm.
• Validate and sanitize all user input.
• Apply rate limits to authentication and public endpoints.
• Use role-based authorization.
• Protect private addresses and contact details.
• Store only the data required by the service.
• Encrypt network traffic with HTTPS.
• Maintain audit records for important actions.
• Provide account deletion and data-export options.
• Establish reporting and moderation procedures.

Food Safety

Food Loop connects people but should not guarantee the condition or safety of food provided by users.

Every sharing flow should:

• Require accurate ingredient and allergy information.
• Display storage and collection instructions.
• Prevent listings for prohibited or unsafe items.
• Allow recipients to inspect food before accepting it.
• Provide reporting and removal tools.
• Follow applicable local food-sharing regulations.

Accessibility

The user experience should aim to meet WCAG 2.2 AA guidelines.

Important practices include:

• Keyboard-accessible navigation
• Sufficient color contrast
• Clear form labels and error messages
• Alternative text for meaningful images
• Visible keyboard focus indicators
• Screen-reader-friendly status updates
• Simple language and consistent navigation

Contributing
Fork the repository.
Create a feature branch:

`bash
git checkout -b feature/short-feature-name
`

Make focused changes and add tests.
Run the quality checks.
Commit using a clear message:

`bash
git commit -m "feat: add expiry reminder settings"
`

Push the branch:

`bash
git push origin feature/short-feature-name
`

Open a pull request describing the problem, solution, and testing completed.

Suggested commit prefixes:

| Prefix | Use |
|---|---|
| feat | New feature |
| fix | Bug fix |
| docs | Documentation |
| test | Test changes |
| refactor | Internal code improvement |
| chore` | Maintenance |

Definition of Done

A task is complete when:

• Its acceptance criteria are satisfied.
• Relevant tests pass.
• Formatting and type checks pass.
• Security and privacy concerns are reviewed.
• Documentation is updated.
• Another team member has reviewed the change.
• The feature works on supported screen sizes.

License

Choose a license before public release. The MIT License is suitable for an open-source project that permits broad reuse. Replace this section with the selected license text.

Food Loop - Plan more. Waste less. Share more.
