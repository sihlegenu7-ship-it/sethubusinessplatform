# Sethu's Studio — Audit (2026-10-22)

Scope: whole repo at commit `e826c96`. Verification was run against **copies** of the SQLite DB in a temp folder. The real `backend/sethu_business_platform.db` was not modified.

## How it was verified

| Check | Result |
|---|---|
| `npm run build` (`vue-tsc -b && vite build`) | **Fails**: `src/router/index.ts(55,24) TS6133 'from' is declared but never read`. `vite build` alone succeeds; main chunk is 637 kB (all Vuetify components imported). |
| Backend start (uvicorn, Python 3.12.15 from `backend/.venv`) | Starts. Seeds services/looks. |
| `alembic upgrade head` on empty DB | Runs, but `alembic check` fails: model has `appointments.reference` + unique index, migrations don't. |
| Existing local DB | Same drift: no `reference` column, no `alembic_version` table (created outside Alembic). |
| Automated tests | None exist. pytest/httpx not installed. No linter configured. |
| Browser / mobile | Not run (no browser automation available). UI findings below are from code reading and are marked as such. |

API results against the existing DB (copy):

| Request | Result |
|---|---|
| `GET /api/health`, `/services`, `/looks` | 200 |
| `GET /api/appointments` | **500** `no such column: appointments.reference` |
| `POST /api/appointments` | **500** (same cause) → booking form cannot complete |
| `POST /api/appointments/lookup` | **500** (same cause) |
| `DELETE /api/services/{id}` | **500** (same cause; would succeed unauthenticated once fixed) |
| `POST /api/customers` | 201 — creates an orphan customer before the appointment call fails |

After adding the missing column to the copy, the same flows return 201/200, which also shows they are unauthenticated (see area 10).

## Feature assessment

| # | Area | Status | Evidence |
|---|---|---|---|
| 1 | Home & business info | **Partially implemented** | `HomeView.vue`: hero, 2 hard-coded featured images, CTA buttons. Shows backend health message to customers (dev artefact). No address, hours, contact or WhatsApp link anywhere in the app. |
| 2 | Services listing | **Working and verified** (API) / UI present, not browser-verified | `GET /api/services` 200 with 7 seeded services. `ServicesView.vue` has loading/error/empty states. Inactive services are not filtered out (`services.py` returns all). Only 2 services have images, and those are SVG placeholders. No service detail page. |
| 3 | Lookbook & images | **Working and verified** (API + assets) | `GET /api/looks` 200, 9 looks; all 9 JPEGs exist in `frontend/public/images/looks/`. Customer-facing copy still says "ready to be replaced with Sethu's real portfolio photos". Some look prices are well below the linked service price (e.g. "Basic installation" R250 vs Wig Installation R1 500): business decision needed. |
| 4 | "Book This Look" | **Partially implemented** | `LookbookView.vue` → `/book/:serviceId?look=<title>`. Booking page shows "Selected look" banner, but the look is **never saved**: not sent in notes or any field, so the admin can't see which look was chosen. |
| 5 | Booking form & confirmation | **Broken** | Submit fails with 500 on the current DB and on a fresh migrated DB. Also: no past-date/business-hours validation (server accepted 2020-01-01 03:00); client can set `status` (accepted `"completed"` on create); no double-booking check; default date uses UTC `toISOString()` (wrong day before 02:00 SAST); raw JSON error bodies shown to users; form not reset after success (resubmit = duplicate). |
| 6 | Customer & appointment records | **Partially implemented** | Every booking creates a new `Customer` row (no de-duplication by phone/email). Reference `APPT-YYYYMMDD-XXXX` generated without collision retry. Lookup does exact string match on phone (`082…` ≠ `+2782…`). Lookup flow verified working once schema is fixed. |
| 7 | Admin access & booking management | **Broken** | Login hard-codes `http://localhost:8002` (`adminStore.ts`), ignoring `VITE_API_BASE_URL`. Appointment list 500s (schema drift). Token is stored but never sent on API calls; route guard only checks that a token string exists (no expiry check). No filters, search, date view or customer contact info shown. |
| 8 | Products | **Missing** | No model, route, schema or view. Only `public/images/products/README.md`. |
| 9 | API integration & persistence | **Broken** | Schema drift above. Docs say Postgres; code defaults to SQLite; `backend/.env.example` points to Postgres, so following the README breaks startup data (seed failure is swallowed as a warning). Frontend `.env` targets port 8002; README documents 8000. |
| 10 | Auth, authorisation, data protection | **Broken (critical)** | JWT issued by `/api/admin/login` but **no endpoint verifies it**. Verified unauthenticated: `GET /api/customers` (all names, phones, emails), `GET /api/appointments` (same PII nested), `PUT /api/appointments/{id}`, `POST /api/services`; `DELETE /api/services` and look create/update are also open. Default admin password and default `SECRET_KEY` are active because no `backend/.env` exists (default login verified 200). Single shared password, compared non-constant-time, no rate limiting on login or lookup. Token in `localStorage`. POPIA exposure for customer contact data. |
| 11 | Error / loading / empty states | **Partially implemented** | Loading and empty states exist on Services, Lookbook, Admin. Errors surface raw response text (`{"detail":...}`). Admin `loading` never re-enters true on reload. No global 404 route. |
| 12 | Mobile & accessibility | **Present but not verified** | Vuetify grid is responsive inside pages, but `App.vue` app bar has a title and 5 text buttons with no mobile menu, which will very likely overflow at ~375 px. Public nav exposes "Admin". Images have alt text; form fields have labels. `v-chip text-color` prop is not valid in Vuetify 3. |
| 13 | Tests & deployment readiness | **Missing** | No backend or frontend tests, no CI, no lint config. Production build fails type-check. Uses deprecated `@app.on_event` and `datetime.utcnow()`. Vite binds `0.0.0.0` (exposed on LAN). Stale `README.md` ("bookings, lookbook, and auth are intentionally not implemented yet"); `backend/README.md` empty. Unused `HelloWorld.vue` and `pinia` dependency. |

## Local environment

- **Python:** `backend/.python-version` = 3.12; `backend/.venv` = Python 3.12.15 with deps installed (FastAPI 0.142.4, SQLAlchemy 2.1.4). A second `.venv` at the repo root is **Python 3.14** and is not referenced by anything. Make sure VS Code uses `backend\.venv\Scripts\python.exe`.
- **uv:** 0.12.23 available as `python -m uv` (not on PATH as `uv`).
- **Node:** v24.18.0; `frontend/node_modules` installed.
- **Env files:** `frontend/.env` exists (API URL → port 8002). **No `backend/.env`**, so the code defaults apply: SQLite at `backend/sethu_business_platform.db`, plus default secret key and admin password.
- **Ports in use on this machine (other projects):** 8000 and 5173. Free and already allowed by CORS: backend **8002**, frontend **5175**.

### Run commands (PowerShell, two terminals)

Terminal 1, backend:
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --app-dir src --host 127.0.0.1 --port 8002 --reload
```

Terminal 2, frontend:
```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5175 --strictPort
```

Open http://localhost:5175. Note that booking and admin will keep failing with 500 until backlog item P0-1 is done.

## Prioritised backlog

### P0 — Startup and broken functionality

**P0-1 Fix `appointments.reference` schema drift** — ✅ Migration `20261022_add_appointment_reference` added and tested on disposable DBs (2026-10-22). Still to do: apply it to the real DB (back up, stamp, upgrade). Found during testing: deleting a service that has bookings still returns 500 (`NOT NULL constraint failed: appointments.service_id`). ✅ Fixed 2026-10-22: `DELETE /api/services/{id}` now returns 409 when appointments or looks reference the service (deactivate with `is_active=false` instead) and 204 otherwise. Booking, admin list and lookup verified on migrated fresh and existing-schema copies; all still 500 on an unmigrated DB.
- Problem: Model has the column, migrations and the existing DB don't → bookings, admin list and lookup all 500.
- Solution: New Alembic revision adding `reference VARCHAR(50)` + unique index `ix_appointments_reference` (use `batch_alter_table` for SQLite). Backfill existing rows with generated references. For the existing un-versioned DB: back it up, `alembic stamp 20261008_add_lookbook`, then `alembic upgrade head`.
- Files: `backend/alembic/versions/<new>.py`, README.
- Depends on: none.
- Acceptance: `alembic check` reports no drift; `POST/GET /api/appointments` and `/lookup` return 2xx on both a fresh and the existing DB.
- Tests: migration test on empty SQLite; API test create → list → lookup.

**P0-2 Make `npm run build` pass**
- Problem: TS6133 in `router/index.ts`.
- Solution: Rename `from` to `_from` or drop the param; delete `HelloWorld.vue`.
- Acceptance: `npm run build` exits 0.

**P0-3 Single source for API URL and ports**
- Problem: `adminStore.ts` hard-codes `localhost:8002`; README says 8000.
- Solution: Route login through `services/api.ts` `request()`; document 8002/5175; add CORS origins via a `CORS_ORIGINS` setting instead of a hard-coded list.
- Files: `adminStore.ts`, `api.ts`, `config.py`, `main.py`, README, `.env.example` files.
- Acceptance: changing `VITE_API_BASE_URL` alone moves all calls.

**P0-4 Correct setup docs and env examples**
- Problem: README is stale and points to Postgres; following it breaks local startup.
- Solution: Make SQLite the documented default and Postgres optional; add `ADMIN_PASSWORD` to examples (placeholder only); document `alembic upgrade head` as a setup step; fill `backend/README.md`.
- Acceptance: a fresh clone following README reaches a working booking end to end.

### P1 — Data integrity, authentication, authorisation

**P1-1 Enforce admin auth on the API** (depends on P0-1) — ✅ Done 2026-10-22, together with the core of P1-3 (public `POST /api/bookings`) and part of P1-2 (constant-time password check; startup refused outside development when defaults are used). Login now uses `VITE_API_BASE_URL` (part of P0-3). Still open from P1-2: password hashing. Still open from P1-3: customer de-duplication.
- Problem: All write endpoints and all PII reads are public.
- Solution: `require_admin` dependency (decode JWT, check `admin` claim and expiry). Apply it to: customers (all), appointments list/get/put, services POST/PUT/DELETE, looks POST/PUT. Public endpoints stay: health, GET services/looks, POST booking, POST lookup. Frontend `request()` sends `Authorization: Bearer`, and on 401 logs out and redirects to login.
- Files: `auth/__init__.py`, all route modules, `api.ts`, `adminStore.ts`, `router/index.ts`.
- Acceptance: unauthenticated calls to protected routes return 401; admin UI still works after login.
- Tests: per-route 401 without token, 2xx with token, 401 with expired token.

**P1-2 Remove insecure defaults**
- Problem: Defaults for secret key and admin password are live.
- Solution: Refuse to start when `ENVIRONMENT != development` and either is default; store a password hash (bcrypt/argon2) instead of plain text; compare in constant time; replace `utcnow()`.
- Acceptance: startup fails in production mode with defaults.

**P1-3 Single public booking endpoint**
- Problem: Booking needs two public calls (create customer, then appointment). That leaves orphan customers and needs a public customers endpoint.
- Solution: `POST /api/bookings` that takes customer + service + date/time + notes + optional `look_id` in one transaction, matches an existing customer by normalised phone, ignores client `status`, and returns the reference.
- Files: new route/schema, `BookingView.vue`, `api.ts`.
- Acceptance: one request, one transaction; failure leaves no orphan rows.
- Tests: success, invalid service, duplicate customer reuse, rollback on error.

**P1-4 Booking validation rules** (depends on P1-3)
- Problem: Past dates, 03:00 bookings and overlapping slots are accepted.
- Solution: Reject past dates; enforce business hours (config); reject overlaps using service duration; normalise SA phone numbers to E.164; retry reference generation on collision.
- Acceptance: each invalid case returns 422 with a readable message.
- Tests: one per rule.

**P1-5 Rate-limit login and lookup**
- Solution: Simple in-process limiter (per IP), enough for a single-instance prototype.

### P2 — Customer booking workflow

**P2-1 Persist the selected look** (depends on P1-3): add nullable `appointments.look_id` (migration) and pass `look_id` instead of the title in the query string. Acceptance: admin sees the look on the booking. — ✅ Done 2026-10-22: migration `20261022_add_appointment_look`; `POST /api/bookings` accepts an optional `look_id` (404 for an unknown look; 422 if the look belongs to a different service); booking page shows the look's image and name; admin list shows the look. Found: creating a service with a duplicate name returns 500 instead of 409 (not fixed).

**P2-2 Booking UX fixes:** local (SAST) default date and `min` date, readable error mapping (`detail` → message), reset form or show a dedicated confirmation state with the reference and a copy button, client-side phone/email rules matching the backend.

**P2-3 Hide inactive services** from public lists and from booking (`is_active` filter on the public GET).

### P3 — Admin booking management

**P3-1 Admin bookings view:** show phone/email, reference, look and notes; filter by status/date; sort upcoming first; confirm before cancelling; fix `loading` state on reload.
**P3-2 Admin link out of public nav** (keep `/admin/login` reachable by URL).
**P3-3 (Optional) WhatsApp click-to-chat** from a booking (`wa.me/<number>`) to fit the single WhatsApp Business profile model. No API integration.

### P4 — Services and lookbook

**P4-1 Admin CRUD for services and looks** (APIs exist; no UI). **P4-2** Replace placeholder copy and SVG service images. **P4-3** Review look vs service pricing with Sethu.

### P5 — Products

**P5-1 Product catalogue:** `Product` model + migration, public list, admin CRUD, "Enquire on WhatsApp" button (no cart/payments unless you want them). Needs scope confirmation first; see open questions.

### P6 — UI polish, accessibility, responsiveness

Mobile nav drawer; business info (hours, location area, WhatsApp) on Home; remove health alert from Home; 404 route; Vuetify tree-shaking (`vite-plugin-vuetify`) to cut the 637 kB bundle; fix `v-chip` prop; axe/Lighthouse pass at 375 px.

### P7 — Engineering hygiene

pytest + httpx test suite with an in-memory SQLite fixture; Vitest for `api.ts`/store; ruff + eslint; a CI workflow running tests, `alembic check` and `npm run build`; replace `on_event` with lifespan; delete the stray root `.venv` (Python 3.14) after confirming nothing uses it; fix the malformed `.gitignore` line `.vscode/backend/*.db`.

## Booking 500 fix and contact rule (2026-10-22)

- Root cause of the live booking 500: the real DB had never been migrated, so `appointments.reference` and `look_id` were missing. A second cause stopped the page reading the error: unhandled 500s were built outside the CORS middleware, so they had no CORS headers. Fixed by a JSON error middleware inside CORS.
- Real DB: backed up (`backend/sethu_business_platform.backup-20261022-pre-migration.db`), stamped at `20261008_add_lookbook` (schema verified identical) and upgraded. Backed up again (`...-pre-phone-optional.db`) before `20261022_make_customer_phone_optional`. Now at head; all original rows preserved.
- Contact rule: bookings (and admin customer create/update) need a phone, an email or both. Blank values become NULL; formats are checked only when given; neither gives a 422 "Please enter either an email address or a phone number." The booking form enforces the same rule and shows readable error messages.

## WhatsApp booking confirmation (2026-10-22)

After a successful booking, a confirmation panel replaces the form. It shows the reference (with a Copy button), service, look, date, time and status, plus a "Share Booking on WhatsApp" link: a free `wa.me` click-to-chat link with a prefilled message. Set `VITE_STUDIO_WHATSAPP_NUMBER` in `frontend/.env` to send it straight to the studio's chat; if it's empty, the customer chooses the chat. Frontend only, no backend change.

## Demo deployment prep (2026-10-22)

`npm run build` now passes: the TS6133 error in `router/index.ts` is fixed, which closes P0-2 / item 6. Added `netlify.toml`, `render.yaml`, configurable `CORS_ORIGINS`, production startup checks (credential length; API docs off) and a Netlify build guard for `VITE_API_BASE_URL`. See `docs/DEPLOYMENT.md`. Nothing has been deployed yet.

## Open questions

1. Brief section 6 ("Product boundaries") was cut off after "Keep". Please send the rest.
2. Products: catalogue + WhatsApp enquiry only, or stock/orders/payments?
3. Is a single shared admin password acceptable, or do you want named admin accounts?
4. Are the lookbook "starting from" prices intentional?
