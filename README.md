# Airbnb-Style Booking Management System

A fullstack short-term-rental platform with search, availability, booking workflow, host/guest dashboards, and a separate Go microservice for high-throughput availability checks.

> Built as a UCM coursework project. Demonstrates fullstack engineering across Python (Django REST), Go (Gin), React + TypeScript, and PostgreSQL — with classic Repository / Factory / Observer design patterns.

## Architecture

```
┌─────────────────┐                ┌──────────────────────┐
│  React + TS UI  │ ─── /api ────► │  Django REST API     │
│  (Vite, :5174)  │ ◄────────────  │  (Gunicorn, :8000)   │
└─────────────────┘                └──────────┬───────────┘
                                              │ (high-throughput
                                              │  availability calls)
                                              ▼
                                   ┌──────────────────────┐
                                   │  Go (Gin) service    │
                                   │  availability_service│
                                   │  :8081               │
                                   └──────────┬───────────┘
                                              │
                                       ┌──────┴──────┐
                                       │  PostgreSQL │
                                       │  16         │
                                       └─────────────┘
```

The Django backend handles listings, bookings, reviews, users, and authentication. When a booking is created, Django calls the Go availability service (a small read-only HTTP service over the same Postgres) to confirm there's no date conflict. If the Go service is unavailable, Django falls back to a direct DB query — graceful degradation.

## Design patterns

| Pattern | Where | Why |
|---|---|---|
| Repository | `apps/listings/repositories.py` | Search filters live in one place; views and services don't touch the ORM directly |
| Factory + Strategy | `apps/bookings/factory.py` | Pick the right `BookingStrategy` (instant-book vs. request-to-book) based on listing price |
| Observer | `apps/bookings/events.py` + `observers.py` | Side effects of booking events (payment record, confirmation email, refund) are decoupled from the business logic |
| Service Layer | `apps/bookings/services.py` | All booking state transitions go through `BookingService` |

## Run it locally

### Prerequisites

- Python 3.11+, Node.js 20+, Go 1.22+
- Docker (only for Postgres) — or install Postgres natively
- [Poetry](https://python-poetry.org/)

### 1. Start Postgres

```bash
docker compose up -d db
```

### 2. Run the Django backend

```bash
cd backend
poetry install
poetry run python manage.py makemigrations
poetry run python manage.py migrate
poetry run python manage.py seed_demo
poetry run python manage.py runserver
# → http://localhost:8000/api/docs/
```

### 3. Run the Go availability service

```bash
cd availability_service
go mod download
go run ./cmd
# → :8081
```

### 4. Run the frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5174
```

### Demo logins

```
guest@example.com / guest1234   (book a stay)
host@example.com  / host1234    (approve bookings)
admin@example.com / admin1234   (everything)
```

## Domain model

| Entity | Notes |
|---|---|
| `User` | Custom user with role: admin / host / guest |
| `Listing` | Property with images and amenities |
| `Booking` | Reservation with status (pending / confirmed / cancelled / completed) |
| `Payment` | Created by Observer when booking is confirmed |
| `Review` | Tied to a completed booking |

## Booking flow

1. Guest searches listings (Django via Repository pattern)
2. Guest picks dates — Django calls Go availability service (`GET /availability`)
3. Django's `BookingService.create_booking` orchestrates:
   - Locks listing row (no race conditions)
   - Picks `BookingStrategy` via `BookingFactory` (instant-book vs. request-to-book)
   - Persists booking
   - Publishes `booking.created` and (if auto-confirmed) `booking.confirmed` events
4. Observers react: create `Payment` record, log "send email", etc.

## Tests

```bash
cd backend
poetry run pytest
```

Covers `BookingFactory`, `BookingService.create_booking` (overlap detection, capacity rejection, instant-vs-pending), and the Repository query helpers.

## Tech stack

| Layer | Tool |
|---|---|
| Backend (HTTP API) | Python 3.11, Django 5, DRF, SimpleJWT, drf-spectacular |
| Backend (microservice) | Go 1.22, Gin, pgx |
| Frontend | React 18, TypeScript 5, Vite, Tailwind, React Query, Zustand, react-router |
| Database | PostgreSQL 16 |
| Tests | Pytest, factory-boy |

## License

MIT
