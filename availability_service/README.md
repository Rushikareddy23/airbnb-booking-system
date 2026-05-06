# availability_service

A small Go (Gin) microservice that answers `is this listing available?` queries against the shared Postgres bookings table.

## Why a separate service?

For listing search, availability checks are by far the most-called endpoint and benefit from Go's lower latency and easier horizontal scaling than the Django monolith. The Django backend calls this service via HTTP and falls back to a direct DB query if the service is down.

## Run it locally

```bash
cd availability_service
go mod download
go run ./cmd
# → listening on :8081

# Test:
curl "http://localhost:8081/availability?listing_id=1&check_in=2026-07-01&check_out=2026-07-05"
```

## API

### GET /health
Returns `{"status":"ok"}`.

### GET /availability?listing_id=…&check_in=YYYY-MM-DD&check_out=YYYY-MM-DD
Returns:
```json
{
  "listing_id": 1,
  "check_in": "2026-07-01",
  "check_out": "2026-07-05",
  "available": true,
  "conflicts": 0
}
```

## Environment

| Var | Default |
|---|---|
| `DATABASE_URL` | `postgres://postgres:postgres@localhost:5432/airbnb?sslmode=disable` |
| `PORT` | `8081` |
