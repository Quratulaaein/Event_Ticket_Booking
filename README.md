# 🎟️ TicketNest – Event Ticket Booking System

A full-stack event ticket booking app built test-first for the **Incubyte TDD Kata**.
Users sign up, browse and search upcoming events, book tickets and cancel bookings.
Admins add, edit and delete events and add seats.

| Layer | Stack |
| --- | --- |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2, SQLite (file database), JWT auth |
| Frontend | React 18, React Router, Tailwind CSS 4, Vite |
| Tests | pytest + pytest-cov (backend), Vitest (frontend UI rules) |

## Features

**Users**
- Register and log in (JWT bearer tokens, passwords hashed with salted PBKDF2-SHA256)
- See all upcoming events, soonest first
- Search and filter by name, venue or city, category, date range and price range
- Book 1 to 10 tickets with a ticket picker; the **Book** button is disabled when an event is sold out or has started
- **My Bookings** page with a **Cancel** button on bookings that can still be cancelled

**Admins**
- Add, edit and delete events
- Add seats to an event

### Business rules (all enforced in the backend and covered by tests)
- **Unique event code:** creating or updating an event with an existing code returns `409` with a clear message.
- **Ticket count:** must be a whole number ≥ 1 and ≤ seats available. `0`, `-2`, `1.5`, `"2"` and `true` are all rejected, and seats never change on a failed request.
- **No past events:** an event whose start time has passed cannot be booked.
- **Booking record:** stores the user, event, tickets, total price (price at booking time × tickets), booking time and status (`confirmed` / `cancelled`). Later price changes don't affect old bookings.
- **Cancellation:** only the user who booked can cancel, only before the event starts, and never twice. Cancelling returns the tickets to the event.
- **No overselling:** seats are decremented with a single conditional `UPDATE … WHERE seats_available >= tickets`, so two simultaneous bookings can't both take the last seats.

## API

All endpoints except register and login need `Authorization: Bearer <token>`.
Interactive docs are at **http://localhost:8000/docs** once the backend is running.

| Method | Path | Who | Purpose |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | anyone | Create an account |
| POST | `/api/auth/login` | anyone | Get a JWT |
| GET | `/api/events` | user | Upcoming events |
| GET | `/api/events/search` | user | Filter by `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | `/api/events` | admin | Add an event |
| PUT | `/api/events/{id}` | admin | Update any event fields |
| DELETE | `/api/events/{id}` | admin | Delete an event |
| POST | `/api/events/{id}/book` | user | Book tickets, body `{ "tickets": 2 }` |
| POST | `/api/events/{id}/add-seats` | admin | Add seats, body `{ "seats": 50 }` |
| GET | `/api/bookings/me` | user | My bookings, newest first |
| POST | `/api/bookings/{id}/cancel` | booking owner | Cancel a booking |

**Who is an admin?** Any account registered with an email listed in the `ADMIN_EMAILS` environment variable (default `admin@example.com`). The seed script creates one for you.

## Run it locally

You need **Python 3.11+** and **Node.js 18+**.

### 1. Backend (http://localhost:8000)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed               # demo users + sample events (optional)
uvicorn app.main:app --reload --port 8000
```

Demo logins created by the seed script:

| Role | Email | Password |
| --- | --- | --- |
| Admin | admin@example.com | password123 |
| User | user@example.com | password123 |

Optional environment variables: `DATABASE_URL` (default `sqlite:///./app.db`, any SQLAlchemy URL such as PostgreSQL works), `JWT_SECRET`, `ADMIN_EMAILS` (comma separated).

### 2. Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api` to `http://localhost:8000`. Set `VITE_API_TARGET` to point it elsewhere.

### 3. Tests

```bash
cd backend && python -m pytest --cov=app        # 53 tests
cd frontend && npm test                          # 7 tests
```

The latest results are in **[docs/test-report.md](docs/test-report.md)** (53 + 7 passing, 99% backend coverage).

## Project structure

```
backend/
  app/
    main.py              # app factory, routers, error handler
    config.py            # settings from environment variables
    models.py            # User, Event, Booking (SQLAlchemy)
    schemas.py           # request/response validation (Pydantic)
    security.py          # password hashing + JWT
    deps.py              # DB session, current user, admin guard
    clock.py             # single source of "now"
    errors.py            # domain errors -> HTTP status codes
    services/            # business rules (EventService, BookingService)
    routers/             # thin HTTP layer
    seed.py              # demo data
  tests/                 # pytest suite, one isolated SQLite file per test
frontend/
  src/
    api/client.js        # fetch wrapper with JWT + readable errors
    auth/AuthContext.jsx
    lib/rules.js         # UI rules (Book/Cancel availability, prices) + tests
    components/          # EventCard, BookingModal, SearchFilters, EventForm…
    pages/               # Login, Register, Events, My Bookings, Admin
docs/
  test-report.md
  screenshots/
prompts/                 # AI chat history, unedited
```

### Design notes
- **Thin routers, fat services.** Routers only parse HTTP and call `EventService` / `BookingService`; services raise domain errors (`NotFoundError`, `ConflictError`, `ForbiddenError`, `BusinessRuleError`) that one handler maps to status codes. This keeps business rules testable and the HTTP layer boring.
- **App factory.** `create_app(database_url, admin_emails, jwt_secret)` lets every test build a fully isolated app with its own SQLite file.
- **Validation at the edge.** Pydantic `StrictInt` keeps `1.5`, `"2"` and `true` out of ticket counts before any business logic runs.

## Screenshots

| Events dashboard | Booking tickets |
| --- | --- |
| ![Events](docs/screenshots/events.png) | ![Booking](docs/screenshots/booking.png) |

| My bookings | Admin |
| --- | --- |
| ![My bookings](docs/screenshots/my-bookings.png) | ![Admin](docs/screenshots/admin.png) |

| Login |
| --- |
| ![Login](docs/screenshots/login.png) |

## TDD workflow

The commit history follows **Red → Green → Refactor**: each feature starts with a `test:` commit containing failing tests, followed by a `feat:` commit that makes them pass, with `refactor:` commits in between where the code needed tidying. Run `git log --oneline` to follow the journey.

## My AI Usage

### Tools I used
- **Claude (Anthropic)**, through the Claude Duet app. It was my only AI tool for this kata.

### How I used it
- **Planning:** I shared the kata PDF and asked Claude for a stack and a time plan. We chose FastAPI + SQLite + pytest for the backend and React + Tailwind + Vite for the frontend.
- **Tests first:** for each feature (auth, events, search, bookings, cancellation) Claude drafted the failing tests from the business rules, which were committed on their own before any implementation.
- **Implementation:** Claude wrote the implementation for each red step until the tests passed, including the service layer, the atomic seat update and the JWT/auth code.
- **Refactoring:** Claude suggested and applied refactors (moving imports, storing the hashing cost inside each password hash, disposing the database engine on shutdown) with the test suite kept green.
- **Frontend:** Claude generated the React components, the Tailwind styling and the small `rules.js` helpers with their Vitest tests.
- **Docs:** Claude drafted this README and generated the test report.

Every commit where AI helped has a `Co-authored-by: Claude <noreply@anthropic.com>` trailer. The full, unedited chat is in [`prompts/`](prompts/).

### Reflection
I'll be honest: Claude wrote most of the code in this repo. What I brought was the direction. I read the kata, chose the GitHub route, agreed on FastAPI and React with Claude, and kept the whole build test-first, so every feature started as a failing test written from the business rules. That mattered to me, because tests are how I can trust code I didn't type line by line, and the red commits show exactly what each step was meant to do.

What I'm taking away is how much the small details matter. The simple way to book seats passes the happy-path tests and still oversells when two people book at the same time, so booking is done with one conditional update in the database. I also ran the whole app myself, sorted out git and GitHub sign-in across two accounts, and took the screenshots, which is where most of my own snags were.

Next time I'd write more of the tests myself before bringing AI in, and use it more as a reviewer than a builder. Before the interview I'm going through the services and tests so I can explain every decision in my own words.
