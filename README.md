# Bio-Resilience Box

Offline-first community health hackathon prototype for Raspberry Pi and laptops.

A self-contained FastAPI / SQLite web application with a responsive, dependency-free local frontend. No cloud account, app store or JavaScript build step is required. It runs on a laptop or on a Raspberry Pi 5 that serves its own open Wi-Fi hotspot with a captive portal. The staff interface is available in English, Thai, Karen and Myanmar. All demonstration records are synthetic. **Unvalidated prototype, not a clinical medical device. Do not enter real patient data.**

## 1. Quick start (macOS / Linux / Raspberry Pi OS)

Setup needs internet once to install Python packages and optionally download the Ollama model. After that the core application works on the local network. Use Python 3.11 or newer (tested with 3.12 and 3.14; the Pi installer requires 3.11+).

The source is in a private GitHub repository. With access:

    git clone https://github.com/Khunnaingpyaehtun/bio-resilience-box.git
    cd bio-resilience-box
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python run.py --demo

Open **http://127.0.0.1:8080**. Click a demo role to fill the sign-in form.

| Username | Password | Permission |
| --- | --- | --- |
| medic | demo-pass-2026 | Patient care, inventory, handover, environment, wellness |
| doctor | demo-pass-2026 | Patient care, inventory, handover, environment, wellness |
| leader | demo-pass-2026 | Inventory, environment, wellness; no patient records or handover |
| patient | demo-pass-2026 | Own read-only health record and the Wellness centre |
| Community member | No login | Public Health Hub and Wellness centre |

Demo mode writes synthetic data into demo-data/. On restarting the server, saved records remain. Sessions are in memory; sign in again after a restart. To reset the demo, stop the server, move or delete ONLY the demo-data directory, then run the demo launcher again.

## 2. Windows (PowerShell)

    git clone https://github.com/Khunnaingpyaehtun/bio-resilience-box.git
    cd bio-resilience-box
    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe run.py --demo

Avoid Python 3.12.0 on Windows if the project is on an exFAT/FAT32 drive (e.g. a USB stick): its `os.fstat` bug makes every page and asset return HTTP 500. Use Python 3.12.1+ or 3.13/3.14 (`py -3.14 -m venv .venv`).

## 3. Ollama: manual CLI setup

Install official Ollama CLI for your OS: https://ollama.com/download

Start service if not already running:

    ollama serve

In a second terminal:

    ollama pull llama3.2:3b
    ollama list
    ollama run llama3.2:3b

Exit interactive chat with /bye. Leave the service running. On Pi 5 with 8GB RAM, start with the 3B model and measure real latency/memory; for a smaller experiment use llama3.2:1b. Burmese is not an officially supported Llama 3.2 language; evaluate local language quality before use.

Linux/macOS, with the app virtual environment active:

    ollama pull llama3.2:1b
    export OLLAMA_MODEL=llama3.2:1b
    python scripts/check-ollama.py
    python run.py --demo

Or use included opt-in download script:

    bash scripts/setup-ollama.sh llama3.2:3b

Windows PowerShell:

    ollama pull llama3.2:3b
    $env:OLLAMA_MODEL="llama3.2:3b"
    .\.venv\Scripts\python.exe scripts\check-ollama.py
    .\.venv\Scripts\python.exe run.py --demo

The application uses Ollama HTTP API on 127.0.0.1:11434. OLLAMA_URL can be changed to another loopback address/port, not a remote service. Configure OLLAMA_MODEL before launching. Do not expose Ollama to the camp network. Model weights are NOT bundled.

In Doctor Handover, click **Check model** and **Generate administrative summary**. The backend sends only aggregate counts and low-stock supply names, not patient identities, notes, symptoms or vitals. The output is an unverified draft; it never changes medical priority, data or inventory. Without Ollama, the app reports unavailable and manual workflow remains available.

API: https://docs.ollama.com/api/chat and https://docs.ollama.com/api/tags
Models: https://ollama.com/library/llama3.2

## 4. Raspberry Pi 5 and Wi-Fi hotspot

Full step-by-step guide (OS, SQLite database, service on boot, hotspot, backups, updates): **docs/PI5_SETUP.md**.

- One-command installer: `sudo bash scripts/pi_install.sh`. It installs the app to `/opt/bio-resilience-box`, creates the demo store in `/var/lib/brb-demo` and enables the `brb` systemd service on port 8080, so the app starts on every boot.
- Open Wi-Fi hotspot with captive portal: `sudo bash /opt/bio-resilience-box/scripts/pi_hotspot.sh --country TH`. It creates the open network **"Health Hub"** at `10.42.0.1`, also started on every boot. Phones that join see "Sign in to network" and land on the Health Hub.
- On the hotspot, open **http://10.42.0.1** (plain `http://`; `https://` addresses can't be redirected). The hotspot gives no internet access.
- On the wired/home network, open `http://PI_IP:8080` (for example `http://192.168.1.60:8080`).
- Shut down with `sudo shutdown -h now` before removing power, so the database isn't damaged mid-write.

Database files: `db/schema.sql` (tables) and `scripts/pi_init_db.py` (creates/checks the store and keys). Service file: `scripts/brb.service`.

To run demo mode on an existing local network instead, with synthetic data only:

    python run.py --demo --host 0.0.0.0 --port 8080

Do not port-forward demo mode to the internet; demo passwords are public. The hotspot is open and unencrypted, so treat it as a test network until real accounts, HTTPS and SSH keys are in place.

Non-demo mode is still an unvalidated prototype and does not seed any data. Provision a local staff account:

    python manage.py staff1 --role medic
    python manage.py visiting1 --role doctor
    python manage.py leader1 --role leader
    python run.py

Unseeded mode is separated from demo mode. LAN hosting in this mode requires TLS paths:

    python run.py --host 0.0.0.0 --port 8443 --tls-cert /path/to/cert.pem --tls-key /path/to/key.pem

Configure a suitable certificate trusted by client devices first. Do not bypass browser certificate warnings. This does not make the app clinically deployable.

## 5. Main modules

- Patient Care: create aliases, record symptoms, staff-assigned review priority, vitals as user-entered text, follow-up dates and append-only visits. No automated triage.
- Medical Inventory: add stock, edit batch and expiry, record positive/negative movements, reject negative stock, calculate estimated restock from manually entered historical usage and time to delivery.
- Doctor Handover: optional local AI summary; choose patient records; export an encrypted .brb package; preview import then accept new records, skip duplicates and protect conflicting records. Package uses scrypt + AES-GCM. Explicit manual transfer, not automatic cross-device sync. Share password separately.
- Environmental Health: manual temperature/humidity observations, measured arsenic/pH/conductivity test records and unknown/restricted status. No sensor simulation, live data feed, water safety certification or diagnosis. Conductivity and pH do not measure arsenic.
- Wellness centre (Health Awareness Flashcards): 36 draft tips in six topics (rest and sleep, movement and comfort, emotional wellbeing, food and nutrition, water and hygiene, continuity of care), each in English and Myanmar with a headline, short message, a "Try this" action and a source (WHO, CDC or UNICEF). One card is shown at a time and changes every 9 seconds, in random order across all topics: every tip appears once per round, with no two tips from the same topic back to back. Hovering or focusing the card holds it; arrow keys and swipes move between tips. Content lives in `web/wellness-tips.json` and loads offline. Marked as draft until reviewed by a qualified health professional. No diagnosis, medication advice or detox claims.

- Community Health Hub (add-on): public, no sign-in, Burmese first with English switch. Six draft awareness articles, a self-report form (multi-select concerns, optional onset/severity/urgent concern, optional measured reading, 500-character message, explicit permission) and a help page that only shows locally configured contacts (none by default; edit `HELP_CONTACTS` in community_content.py). Reports are saved as encrypted `health_report` records with an idempotent `request_id`; the person gets a neutral `BRB-…` receipt only. Staff (medic/doctor) review them under **Community reports**: status NEW → IN_REVIEW → FOLLOW_UP_PLANNED → CLOSED, manual patient link, optional visit created from a report and labelled self-reported/unverified. Leaders cannot see reports. Reports are never sent to Ollama or included in handover packages. No triage, diagnosis or emergency dispatch.

- Patient role: a medic or doctor can give a patient their own read-only login from the patient's details (or `python manage.py <username> --role patient --patient-id <uuid>`). A patient sees only **My health record** (own name/code, age group, next follow-up, visit dates, recorded symptoms and measurements) and the **Wellness library**. Staff-only fields (review priority, staff notes) are hidden. Patient sessions end after 30 minutes; removing the login signs the patient out. Demo login: `patient` / `demo-pass-2026` (linked to Learner A-014).

- Interface and languages: a globe menu beside the user avatar (and on the sign-in page) switches between ENG, ไทย (Thai), ကညီ (Karen) and မြန်မာ (Myanmar). Translations are in `web/i18n-dict.js`, applied live by `web/i18n-runtime.js`; dates follow the chosen locale. User-entered data (names, item names, notes) is not translated. Urgent and permission notices stay in English in Thai and Karen until those translations are reviewed. All translations need review by native speakers before field use.
- Layout: one-blue visual style, a sidebar that collapses to icons with tooltips, plain-text status labels, and "Stock at a glance" charts in compact cards.

Static local CSS/JavaScript and bundled fonts (Hanken Grotesk, Inter in `web/fonts`), no CDN. The page's Content Security Policy blocks inline styles and remote assets.

## 6. Demo flow

1. Start demo mode using synthetic accounts only.
2. Disconnect WAN but remain on local Wi-Fi.
3. Medic creates a synthetic patient and visit, then explicitly sets follow-up date.
4. Record stock-out; view updated quantities and restock plan.
5. Sign in as doctor; view the same local records and prepare handover; optionally generate AI summary if installed.
6. Export encrypted handover containing sample patient records, preview and import same package (unchanged), then change a sample local record and preview the original again (conflict).
7. Log sample environment observation and water test.
8. Sign out; open the public Health Hub, read an article and submit a synthetic report; sign in as medic and review it under Community reports.
9. Sign out; open public Health Hub or sign in as leader to show patient-access restrictions.

## 7. Data, security and field readiness

Record payloads use application-level Fernet encryption; SQLite also contains plaintext type, revision, timestamp, audit and account metadata. Key is stored in local data directory and must be protected separately. This encryption does not protect against someone with access to running server/key. No external security audit.

Database schema: see db/schema.sql (tables accounts, records, audit, meta, health_report_requests). Community reports also use a separate key, `report_hmac.key`, for the duplicate-check fingerprint; back it up with records.key.

Database and key are created on first run. Shut down app before copying the full data directory to a protected encrypted backup. Keep original key; no replacement key is created over an existing keyless database. Test restoration in a separate disposable directory. Do not copy demo data into another mode.

Staff access enforced server-side. Passwords salted and scrypt-hashed. Session tokens not stored in browser local storage; expire after 8 hours. Logout invalidates session. Revision checks reject stale edits. Audit entries note actor, operation, record ID and time, not full medical notes.

Before field deployment: review consent, retention, data minimization, device seizure risk, access administration, security, clinical protocol, translation and content. Review conflicts manually; skipped records are not synchronized. Implement validated sensor integration if needed. Current app does not include automatic sync, HTTPS on the hotspot, full EHR interoperability, record-deletion workflow, admin-facing audit UI or medical-device certification.

## 8. Tests

    python -m unittest discover -s tests -v
    for f in web/*.js; do node --check "$f"; done

29 tests cover the API, roles, encryption, handover, the Health Hub, the patient role, store setup and the captive-portal redirect. Tests use temporary synthetic data and no real Ollama installation. AI request contract tested with mocked HTTP response, not real model output. Real inference test: run scripts/check-ollama.py after model installation.

Optional UI smoke test requires Playwright with functioning Chromium:

    python -m pip install playwright
    python -m playwright install chromium
    python tests/ui_smoke.py

See TEST_REPORT.md for verified results and limitations.

## 9. Files

- app.py — FastAPI, encrypted SQLite, roles, handover, Ollama
- run.py — server launcher, demo/normal mode, TLS
- manage.py — create local staff account
- requirements.txt
- web/index.html, styles.css, app.js — responsive local UI
- web/charts.js — "Stock at a glance" charts
- web/wellness.js, wellness-tips.json — Wellness centre flashcard carousel and its content
- web/i18n-dict.js, i18n-runtime.js — Thai, Karen and Myanmar interface translations
- web/fonts/ — bundled fonts
- web/community.js — public Health Hub and staff Community reports inbox
- community_content.py — Health Hub articles, report options, help contacts (draft content)
- db/schema.sql — SQLite schema for inspection or manual setup
- scripts/pi_install.sh, pi_init_db.py, brb.service — Pi 5 installer, database setup, systemd unit
- scripts/pi_hotspot.sh — open Wi-Fi hotspot with captive portal
- scripts/setup-ollama.sh, check-ollama.py
- tests/test_api.py, test_community.py (spec acceptance tests), test_patient_role.py, test_store_setup.py, test_portal.py, ui_smoke.py
- docs/PI5_SETUP.md, README.md and TEST_REPORT.md

## မြန်မာလို အသုံးပြုနည်း

Zip ဖိုင်ဖြည်ပြီး Python virtual environment ဖန်တီးပါ။ Requirements install လုပ်ပြီး python run.py --demo ဖြင့် စပါ။ Browser မှာ localhost:8080 ဖွင့်ပါ။ medic၊ doctor၊ leader အတွက် ကွဲပြားသော login roles ပါဝင်သည်။ Demo လူနာဒေတာများသည် စမ်းသပ်ရန် ဖန်တီးထားသော synthetic data များသာဖြစ်သည်။ စခန်းအစစ်တွင် လူနာမှတ်တမ်းထည့်ရန် မသင့်သေးပါ။

Ollama ကို ကိုယ်တိုင် CLI ဖြင့် install လုပ်ပြီး model pull လုပ်ပါ။ မထည့်ထားသေးလည်း core features များသုံးနိုင်သည်။ AI summary ကို အမှန်တကယ် Ollama response ရမှသာ ပြမည်။ Raspberry Pi ပေါ်တွင် sudo bash scripts/pi_hotspot.sh ဖြင့် "Health Hub" Wi-Fi hotspot ကို ဖွင့်နိုင်သည်။ Hotspot နှင့် ချိတ်ပြီးနောက် browser တွင် http://10.42.0.1 ကို ဖွင့်ပါ။ Hardware sensors ကို live ချိတ်ထားခြင်း မရှိသေးပါ။
