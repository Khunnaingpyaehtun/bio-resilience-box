-- Bio-Resilience Box: SQLite schema (matches app.py init_db()).
--
-- Raspberry Pi 5 (recommended: run scripts/pi_init_db.py, which applies this file AND creates the key):
--   sudo -u brb sqlite3 /var/lib/brb/brb.sqlite < db/schema.sql
-- The file is idempotent (IF NOT EXISTS): safe to run again on an existing store.
-- The app also creates/upgrades these tables on start. On an EMPTY store created by this file the
-- app generates records.key on first start; on a store that already holds records, the original
-- records.key must be present (the app refuses to start rather than create an unusable new key).
--
-- IMPORTANT: records.payload is Fernet-encrypted JSON using DATA/records.key.
-- Plain SQL cannot create readable records. Insert patients, visits and health reports
-- through the app (UI/API) or the demo seed (BRB_DEMO=1), never with INSERT statements.

PRAGMA foreign_keys = OFF;
-- WAL lets many phones read while one report is being written; the setting is stored in the file.
PRAGMA journal_mode = WAL;

-- Accounts. Password = scrypt(password, salt).
-- role 'patient' is linked to exactly one patient record and can read only that record's
-- history (GET /api/me/history) plus the wellness library.
CREATE TABLE IF NOT EXISTS accounts(
  username   TEXT PRIMARY KEY,
  role       TEXT NOT NULL,          -- medic | doctor | leader | patient
  salt       BLOB NOT NULL,
  password   BLOB NOT NULL,
  patient_id TEXT                    -- records.id of the linked patient; only for role='patient'
);
CREATE UNIQUE INDEX IF NOT EXISTS accounts_patient ON accounts(patient_id) WHERE patient_id IS NOT NULL;

-- Generic encrypted record store. kind is one of:
--   patients, visits, stock, movements, water, environment, health_report
CREATE TABLE IF NOT EXISTS records(
  id       TEXT PRIMARY KEY,         -- random UUID v4
  kind     TEXT NOT NULL,
  revision INTEGER NOT NULL,         -- optimistic edit-conflict check
  updated  TEXT NOT NULL,            -- UTC ISO-8601
  payload  BLOB NOT NULL             -- Fernet(JSON); see field list in README
);
CREATE INDEX IF NOT EXISTS records_kind ON records(kind);

-- Append-only audit trail (no record contents, no IP addresses).
CREATE TABLE IF NOT EXISTS audit(
  id        INTEGER PRIMARY KEY,
  time      TEXT,
  actor     TEXT,                    -- staff username, or 'community' for public reports
  action    TEXT,                    -- login, create, edit, adjust, export, import, view, review, reopen, link, unlink, create-visit, view-own, create-login, remove-login
  kind      TEXT,
  record_id TEXT
);

-- Store metadata: mode = demo | prototype (stores cannot be mixed), seeded = yes.
CREATE TABLE IF NOT EXISTS meta(
  key   TEXT PRIMARY KEY,
  value TEXT
);

-- Community self-report idempotency (non-clinical). One row per public submission.
-- No names, messages, symptoms or clinic references are stored here.
-- payload_fingerprint = HMAC-SHA256(DATA/report_hmac.key, canonical validated submission).
CREATE TABLE IF NOT EXISTS health_report_requests(
  request_id          TEXT PRIMARY KEY,      -- client-generated UUID, reused on retry
  report_id           TEXT NOT NULL UNIQUE,  -- records.id of the health_report
  payload_fingerprint TEXT NOT NULL,
  created_at          TEXT NOT NULL
);
