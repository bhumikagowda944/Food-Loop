# 🌱 Food Loop

Food Loop connects people, restaurants, and stores with surplus food to neighbors who can use it, so good food gets eaten instead of thrown away.

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Overview](#api-overview)
- [Testing](#testing)
- [Deployment](#deployment)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Features

- Post surplus food with photos, quantity, allergens, and pickup window
- Browse listings by distance, category, or dietary need
- Claim items and chat with the giver
- Push and email notifications for new nearby listings
- Ratings and reviews to build trust
- Impact dashboard showing meals saved and CO2 avoided

## How It Works

1. A giver posts a listing.
2. Nearby users get notified.
3. A receiver claims the item.
4. They arrange pickup through in-app chat.
5. Both sides confirm the handoff and leave feedback.

## Tech Stack

| Layer     | Technology            |
|-----------|-----------------------|
| Frontend  | React / React Native  |
| Backend   | Node.js, Express      |
| Database  | PostgreSQL + PostGIS  |
| Auth      | JWT                   |
| Storage   | AWS S3 (images)       |
| Hosting   | Vercel + Render       |

## Project Structure

    food-loop/
    ├── client/        # Frontend app
    ├── server/        # API and business logic
    ├── docs/          # Design notes and screenshots
    ├── .env.example
    └── README.md

## Getting Started

### Prerequisites

- Node.js 18+
- PostgreSQL 14+
- npm or yarn

### Installation

    git clone https://github.com/your-username/food-loop.git
    cd food-loop
    npm install
    cp .env.example .env
    npm run db:migrate

### Run Locally

    npm run dev

Frontend: http://localhost:3000
API: http://localhost:5000

## Environment Variables

| Variable        | Description                    |
|-----------------|--------------------------------|
| DATABASE_URL    | PostgreSQL connection string   |
| JWT_SECRET      | Secret for signing tokens      |
| S3_BUCKET       | Bucket name for image uploads  |
| MAPS_API_KEY    | Maps and geocoding key         |

## API Overview

| Method | Endpoint             | Description          |
|--------|----------------------|----------------------|
| POST   | /api/auth/register   | Create an account    |
| POST   | /api/auth/login      | Log in               |
| GET    | /api/listings        | Get nearby listings  |
| POST   | /api/listings        | Create a listing     |
| POST   | /api/listings/:id/claim | Claim a listing   |

## Testing

    npm test

## Deployment

1. Set production environment variables.
2. Run `npm run build`.
3. Deploy `client/` and `server/` to your host.
4. Run migrations: `npm run db:migrate`.

## Roadmap

- [ ] Recurring donations for businesses
- [ ] Volunteer delivery option
- [ ] Multi-language support
- [ ] Community pickup points

## Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push: `git push origin feature/your-feature`
5. Open a pull request

## License

Released under the MIT License.

## Contact

Questions? Open an issue or email you@example.com.
