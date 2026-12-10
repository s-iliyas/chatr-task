# TODO: Chartr Backend Assignment

## Done
- [x] DB settings fixed (flat `DATABASES` dict, Postgres)
- [x] `payments` added to `INSTALLED_APPS`
- [x] `AUTH_USER_MODEL`, JWT auth, DRF default `IsAuthenticated`
- [x] `accounts`: register, login, token refresh, `me`
- [x] Models + migrations for `routes`, `bookings`, `payments`
- [x] Admin registered in all apps
- [x] `import_routes` management command written
- [x] Dependencies in `requirements.txt`

## 1. Setup and verification
- [x] Postgres up (`cd deploy && docker compose up -d`)
- [x] `python manage.py check` passes (venv active)
- [x] `python manage.py migrate` succeeds
- [x] `python manage.py createsuperuser`
- [x] Run CSV import; verify counts (~200 routes, ~2.7k stops, ~236k fares)
- [x] Review models: unique constraints, indexes, `PROTECT` FKs
- [x] Payment model has status choices, `payment_reference`, `transaction_id`, `last_checked_at`
- [x] Decide and document how duplicate `route_id` (AC / non-AC) is handled
- [x] Decide and document fare rule (`bf` only, or `bf + tl`) and rupee-to-paise conversion

## 2. Catalog API (`routes`)
- [x] Serializers
- [x] Route list / search endpoint
- [x] Route detail with stops ordered by `sequence`
- [x] Fare lookup (route, boarding stop, destination stop)
- [x] Validate stops belong to the route and boarding comes before destination
- [x] `routes/urls.py` and include it in `core/urls.py`

## 3. Bookings API
- [x] Serializers
- [x] Create booking: validate journey, compute fare server-side (never trust the client), save PENDING for `request.user`
- [x] Return booking reference (non-guessable)
- [x] List own bookings
- [x] Booking detail (own only, 404 for other users) with latest payment status
- [x] `bookings/urls.py` and include it in `core/urls.py`
- [x] Fixed import errors (`uuid` in `bookings/models.py`, `FareLookupSerializer` in `bookings/serializers.py`); `manage.py check` passes
- [x] Removed duplicate `include("bookings.urls")` in `core/urls.py`
- [x] Removed unused `new_reference()`
- [ ] Remove unused imports in `bookings/serializers.py` (`secrets`, `IntegrityError`, `transaction`), or use them (still present)
- [ ] Re-verify create/list/detail with curl (booking create, list own only, other user's detail returns 404)

## 4. Payments
- [x] Mock API client module `payments/gateway.py` (`X-API-Key` header, timeout, `PaymentAPIError`)
- [x] Pay flow split into three endpoints in `payments/urls.py` (included in `core/urls.py`):
  - `POST /api/bookings/<ref>/pay/` creates the payment at the provider (status INITIATED)
  - `POST /api/bookings/<ref>/pay/upi/` submits the transaction (status PENDING)
  - `GET /api/bookings/<ref>/pay/status/` checks the provider on demand and returns booking + payment status
- [x] Only booking owner can pay; only PENDING bookings can be paid
- [x] Idempotent: repeat `pay/` and `pay/upi/` return the existing payment with 200, no second row
- [x] Provider errors mapped (409 -> 409, unreachable -> 503, other -> 502)
- [x] `PAYMENT_API_BASE_URL` and `PAYMENT_API_KEY` added to `core/settings.py` (from `.env`)
- [x] `create_payment(booking)` now sends `booking_id`, `route_code`, `boarding_stop_code`, `destination_stop_code`, `amount_paise`
- [x] `submit_transaction` sends `{"payment_method": "upi"}`
- [x] `# check: key name` comments removed
- [x] `STATUS_MAP` (lowercase provider -> uppercase model status) added in `gateway.py`; use it in the poller
- [x] Provider calls moved outside the DB lock; repeats rely on provider idempotency (document this decision in the report)
- [ ] Confirm `route_code` = `route.name` is accepted by the provider (AC / non-AC routes can share a name) with one real curl
- [ ] Test the repeat calls by hand (pay twice, pay/upi twice) and confirm a single Payment row
- [ ] Set `PAYMENT_API_BASE_URL` and `PAYMENT_API_KEY` in `.env` (settings default to empty strings, so a missing key fails with 401/connection errors)
- [ ] Try the three provider endpoints manually with curl / Swagger first
- [x] Provider 400 / 401 / 404 handled explicitly in `provider_error` (401 logged as misconfiguration, returned as 502)
- [ ] Test the full pay flow with curl: `pay/` -> `pay/upi/` -> `pay/status/`
- [ ] Decide and document why initiate and submit are separate endpoints (the assignment describes one "pay" step); make sure the README explains the order
- [ ] `pay/status/` calls `check_payment` inline (an extra provider call per request); confirm that is intended alongside the Celery poller
- [ ] `PayByUPIBookingView` inherits `PayBookingView` and overrides `post`; `payment_method` is hard-coded in two places. Tidy or leave

## 5. Scheduler (Celery + Beat)
_Poll `GET /v1/transactions/{transaction_id}`. Statuses: `pending` (keep polling), `succeeded`, `failed`. Provider can stay pending across several checks._
- [x] `core/celery.py` created and imported in `core/__init__.py`
- [x] Celery settings in `core/settings.py` (`CELERY_BROKER_URL`, `CELERY_BEAT_SCHEDULE`, every 30 s)
- [x] `payments/tasks.py`: `check_pending_payments` polls PENDING payments that have a `transaction_id`
- [x] `succeeded` -> payment SUCCEEDED, booking CONFIRMED
- [x] `failed` -> payment FAILED, booking FAILED
- [x] `pending` -> unchanged (only `last_checked_at` / `check_count` updated)
- [x] Terminal payments are never selected again
- [x] `select_for_update(skip_locked=True)` per payment
- [x] Per-payment error handling (one failure does not stop the batch)
- [x] Provider errors during polling leave the payment PENDING and retry next run
- [x] README documents the worker + beat command (`celery -A core worker -B -l info --pool=solo`)
- [ ] Redis running locally (`redis-cli ping` returns PONG)
- [ ] Verify worker and beat run end to end: book, pay, watch status go PENDING -> CONFIRMED / FAILED
- [ ] Decide what happens to a payment that stays pending forever, or whose transaction returns 404 at the provider (currently it is retried every 30 s indefinitely); document it or add a max age / `check_count` cap
- [ ] INITIATED is now a normal state (between `pay/` and `pay/upi/`). The poller ignores it by design; document that a user must call `pay/upi/` to move on, and decide whether abandoned INITIATED payments matter
- [ ] README only shows `-B` (single process). Also add separate `celery -A core worker` and `celery -A core beat` commands, as the assignment asks for scheduler startup commands

## 6. Tests
- [x] Fare calculation
- [x] Invalid stop order / stops not on route
- [x] Auth required on all endpoints
- [x] Booking ownership (user A cannot see user B's booking)
- [x] Pay flow with mocked provider
- [x] Poll task: succeeded, failed, pending
- [x] Idempotent pay
- [x] All tests pass: `python manage.py test`

## 7. Deliverables
- [ ] `.gitignore` (`.env`, `env/`, `__pycache__/`, `db.sqlite3`)
- [ ] `.env.example` with placeholders (no real key)
- [ ] Confirm API key is not in the repo
- [x] README drafted: setup, `.env` variables, migrate/import, run commands, API table, pay flow, test command
- [ ] README API table and pay flow are stale: still list one `pay/` endpoint. Add `pay/upi/` and `pay/status/` and rewrite the pay-flow steps
- [ ] README still needs: example `curl` requests (register, login, fare, book, pay, pay/upi, status, view), mock API configuration notes, and what the tests cover
- [ ] Project report: what was built, key decisions, assumptions, incomplete work
- [ ] Architecture note / diagram: Client, Django API, Postgres, Redis, Celery Beat/Worker, Mock Payment API
- [ ] Final end-to-end run: register, login, fare, book, pay, poll, confirmed
- [ ] Package the submission (exclude secrets, venv, CSVs)
