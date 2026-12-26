# Prototype verification

## Passed in the available Python 3.12 environment

- Eight automated FastAPI integration tests (unittest): public/role permissions; patient and visit persistence; encrypted-at-rest payload; optimistic edit conflicts; inventory transaction and negative stock prevention; water/environment validation; authenticated encrypted export and import preview/commit/conflict handling; Ollama unavailable behavior; mocked successful Ollama request contract; session logout.
- JavaScript syntax validation: node --check web/app.js.
- Python source compilation.
- Local HTTP smoke test using a running Uvicorn server: status, static HTML, login, authenticated dashboard.

## Not verified

- Browser-based UI rendering and click-flow smoke test: Chromium executable not installed in this workspace. Responsive CSS and optional tests/ui_smoke.py are provided; run it on a machine with working Chromium.
- Real Ollama model inference or Burmese model quality: user must install/download model and run scripts/check-ollama.py. Mocked AI tests are not real inference.
- Raspberry Pi performance, hardware sensors, hotspot clients, local TLS certificates, and production security. No actual clinical outcomes or field validation.

No fake live sensor feed, model response or cloud synchronization is claimed. Only synthetic demonstration records are included.

## Re-verified 2026-12-26 (Windows 10, Python 3.14.7, project on exFAT drive)

- `python -m unittest discover -s tests -v`: 8/8 passed.
- `node --check web/app.js`: passed.
- Live demo server: status, index, static CSS, login and dashboard returned expected responses.
- `tests/ui_smoke.py` with Playwright Chromium: passed (login, register patient, all module pages, mobile viewport without overflow, no page errors).
- Known issue: Python 3.12.0 on an exFAT drive fails static/file responses (CPython `os.fstat` bug, WinError 87). Use 3.12.1+.

## Community Health Hub add-on, verified 2026-12-26 (Windows 10, Python 3.14.7)

- `python -m unittest discover -s tests -v`: **20/20 passed** (8 existing + 12 new in tests/test_community.py covering spec acceptance tests T01–T05, T07–T15 and T19, plus message rules and reopen auditing).
- `node --check web/app.js` and `node --check web/community.js`: passed.
- `python tests/ui_smoke.py`: passed. It now also covers the public Health Hub (6 articles, report with Burmese text, BP section auto-opening, permission refusal, receipt), the shared-device check (unsent draft cleared on staff sign-in), and a staff review in Community reports.
- Upgrade check on a copy of an existing seeded demo store: the new `health_report_requests` table and `report_hmac.key` were created on start, existing data was untouched, and a submission was saved and listed.
- Not tested: T06 (Wi-Fi loss) only at the code level (timeout/5xx keeps the same request ID and shows the "could not confirm" message), T17 (WAN down), T20 (backup/restore and consent review), real-device usability, and Burmese translation review.

## Patient role, verified 2026-12-26

- `python -m unittest discover -s tests -v`: **23/23 passed** (adds tests/test_patient_role.py: patient sees only their own record and visits without staff-only fields; gets 403 on all staff routes, including records, dashboard, reports, handover and AI; staff create and remove patient logins, and removal ends the session).
- `python tests/ui_smoke.py`: passed. Adds patient sign-in, the "My health record" page and a check that the sidebar shows only My health record and the Wellness library.
- Upgrade check on a copy of an existing seeded demo store: the `accounts.patient_id` column was added and the demo `patient` login works.

## Pi 5 database setup, verified 2026-12-26 (on Windows; not yet run on a Pi)

- `python -m unittest discover -s tests -v`: **26/26 passed**. Adds tests/test_store_setup.py: a store created with db/schema.sql first then starts the app (key generated, WAL mode, patient_id column); a store that already has records and has lost its key still refuses to start and never gets a replacement key.
- `scripts/pi_init_db.py` run on fresh real and demo folders, and run twice on the same folder (idempotent): integrity ok, WAL mode, expected tables and row counts.
- Not tested: running on Raspberry Pi OS / ARM64, the systemd unit, Linux file permissions (chmod has no effect on Windows), and the hotspot or captive portal (not built yet).
