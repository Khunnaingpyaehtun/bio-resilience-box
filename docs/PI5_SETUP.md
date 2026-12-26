# Raspberry Pi 5 setup: database and local server

This guide turns a Raspberry Pi 5 into the Bio-Resilience Box server.

- **Part 1:** prepare the Pi.
- **Part 2:** create the SQLite database.
- **Part 3:** run the app as a service that starts on boot.
- **Part 4:** turn the Pi's Wi-Fi into an open hotspot with a captive portal.

Use **synthetic data only**. This is an unvalidated prototype.

In this guide, commands for the **Pi** start with `pi$`. Commands for the **Windows laptop** start with `win$`, typed in Git Bash. Don't type the prompt itself.

---

## Quick install (Pi already running Raspberry Pi OS)

If the Pi already boots Raspberry Pi OS 64-bit (from SD or NVMe) and you can SSH in, skip Part 1 Steps 1–2. The examples use the user `clone` on the host `Clone`; replace them with yours.

1. **On the laptop**, in Git Bash, pack and copy the project:
   ```bash
   win$ cd /d
   win$ tar --exclude=.venv --exclude=data --exclude=demo-data --exclude=__pycache__ -czf brb.tgz bio-resilience-box
   win$ scp brb.tgz clone@Clone.local:~
   ```
   If `Clone.local` isn't found, run `hostname -I` on the Pi and use that IP instead.
2. **On the Pi** (internet needed for this step only), unpack and run the installer:
   ```bash
   pi$ cd ~ && tar -xzf brb.tgz
   pi$ sudo bash ~/bio-resilience-box/scripts/pi_install.sh
   ```
   The installer does Steps 3–7 and 11 below. It installs the packages, creates the `brb` user and data folders, copies the app to `/opt`, sets up Python, creates the demo database and starts the service. It ends by printing the address to open.
3. **Open** `http://Clone.local:8080` on a phone or laptop on the same network and sign in as `medic` / `demo-pass-2026`.

**To update later**, repeat steps 1 and 2. The installer replaces the app in `/opt` but never touches the data or keys in `/var/lib`.

---

## Part 1: Prepare the Pi

### What you need
- Raspberry Pi 5, an official 27 W USB-C power supply, and a 32 GB or larger microSD card (A2 class).
- Internet **during setup only**, through an Ethernet cable or a temporary Wi-Fi network.
- The Windows laptop that holds the project folder `D:\bio-resilience-box`.

### Step 1. Flash Raspberry Pi OS
1. Install **Raspberry Pi Imager** on the laptop.
2. Choose **Raspberry Pi 5**, then **Raspberry Pi OS (64-bit)**. The Lite edition is enough.
3. Click **Edit settings** and set:
   - **Hostname:** `brb`
   - **Username and password:** your own, for example `admin`
   - **Wi-Fi country:** your country, for example `MM` or `TH`. The hotspot in Part 4 needs this.
   - **Wi-Fi network:** only if you have no Ethernet. It's used only for downloading.
   - **Services:** turn on SSH with password authentication.
4. Write the card, put it in the Pi and power on. The first boot takes about 2 minutes.

### Step 2. Connect from the laptop
```bash
win$ ssh admin@brb.local
```
If `brb.local` isn't found, look up the Pi's IP address in your router and use `ssh admin@<ip>`.

### Step 3. Update and install packages
```bash
pi$ sudo apt update && sudo apt full-upgrade -y
pi$ sudo apt install -y python3-venv python3-pip sqlite3 rsync
pi$ python3 --version      # expect Python 3.11 or newer
pi$ sqlite3 --version
```

### Step 4. Copy the project to the Pi
On the laptop, in Git Bash. These commands leave out the Windows virtual environment and any local data:
```bash
win$ cd /d
win$ tar --exclude=.venv --exclude=data --exclude=demo-data --exclude=__pycache__ \
         -czf brb.tgz bio-resilience-box
win$ scp brb.tgz admin@brb.local:~
```
On the Pi:
```bash
pi$ sudo tar -xzf ~/brb.tgz -C /opt
pi$ ls /opt/bio-resilience-box        # app.py, run.py, db/, web/ ...
```

### Step 5. Create a service user and the data folders
The app runs as its own user, `brb`, with no login. Patient data lives in `/var/lib/brb` (real prototype) or `/var/lib/brb-demo` (synthetic demo). Only `brb` can read either folder.
```bash
pi$ sudo useradd --system --home /var/lib/brb --shell /usr/sbin/nologin brb
pi$ sudo mkdir -p /var/lib/brb /var/lib/brb-demo
pi$ sudo chown brb:brb /var/lib/brb /var/lib/brb-demo
pi$ sudo chmod 700 /var/lib/brb /var/lib/brb-demo
```

### Step 6. Install Python dependencies
```bash
pi$ cd /opt/bio-resilience-box
pi$ sudo python3 -m venv .venv
pi$ sudo .venv/bin/pip install --upgrade pip
pi$ sudo .venv/bin/pip install -r requirements.txt
```
This installs FastAPI, Uvicorn, cryptography and httpx. Ready-made ARM64 packages exist for all of them, so nothing has to be compiled.

---

## Part 2: Create the SQLite database

The database is a single file, `brb.sqlite`. It has 5 tables:

| Table | Holds |
|---|---|
| `accounts` | Staff and patient logins: username, role (`medic`, `doctor`, `leader` or `patient`), password hash, and `patient_id` for patient logins |
| `records` | Every patient, visit, stock item, stock movement, water test, environment reading and community health report. The content is **encrypted** |
| `audit` | Who did what, when. No medical content |
| `meta` | The store's mode (demo or prototype) and whether it has been seeded |
| `health_report_requests` | The duplicate check for public self-reports. No symptoms or messages |

The full SQL is in [`db/schema.sql`](../db/schema.sql).

> **Why SQL alone isn't enough:** each record's content is encrypted with the key file `records.key`. You can create the **tables** with SQL. Patients, visits and reports must be added **through the app**, so they are encrypted with that key. Never `INSERT` records by hand.

### Step 7. Create the database (pick ONE option)

**Option A (recommended):** the setup script applies `schema.sql`, creates both key files, sets permissions and prints a check.

For the **demo** store (synthetic: 10 patients, stock with a 30-day history, 3 sample reports, demo logins):
```bash
pi$ cd /opt/bio-resilience-box
pi$ sudo -u brb .venv/bin/python scripts/pi_init_db.py --data-dir /var/lib/brb-demo --demo
```
For the **real prototype** store (empty, no logins yet):
```bash
pi$ sudo -u brb .venv/bin/python scripts/pi_init_db.py --data-dir /var/lib/brb
```
The demo run should print something like this:
```
journal_mode: wal | integrity: ok
  accounts                     4 rows   (username, role, salt, password, patient_id)
  audit                        3 rows   (...)
  health_report_requests       3 rows   (...)
  meta                         3 rows   (key, value)
  records                    151 rows   (id, kind, revision, updated, payload)
  records by kind: {'environment': 1, 'health_report': 3, 'movements': 123, 'patients': 10, ...}
  accounts by role: {'doctor': 1, 'leader': 1, 'medic': 1, 'patient': 1}
Keys present: ['records.key', 'report_hmac.key'] -> back these up with brb.sqlite.
```

**Option B (manual SQL):** create the tables with the `sqlite3` tool, then let the app create the keys on its first start:
```bash
pi$ sudo -u brb sqlite3 /var/lib/brb/brb.sqlite < /opt/bio-resilience-box/db/schema.sql
```

### Step 8. Check the database
```bash
pi$ sudo -u brb sqlite3 /var/lib/brb-demo/brb.sqlite ".tables"
pi$ sudo -u brb sqlite3 /var/lib/brb-demo/brb.sqlite ".schema accounts"
pi$ sudo -u brb sqlite3 /var/lib/brb-demo/brb.sqlite "PRAGMA journal_mode; PRAGMA integrity_check;"
pi$ sudo -u brb sqlite3 /var/lib/brb-demo/brb.sqlite "SELECT kind, COUNT(*) FROM records GROUP BY kind;"
pi$ sudo ls -l /var/lib/brb-demo      # brb.sqlite, records.key, report_hmac.key, owned by brb, mode -rw-------
```
`journal_mode` should be `wal`. WAL mode lets many phones read while one report is being saved.

### Step 9. Create logins (real prototype store only)
The demo store already has `medic`, `doctor`, `leader` and `patient`, all with the password `demo-pass-2026`. For the real store, create staff accounts. Each command asks for a password of 12 or more characters:
```bash
pi$ cd /opt/bio-resilience-box
pi$ sudo -u brb .venv/bin/python manage.py medic1 --role medic  --data-dir /var/lib/brb
pi$ sudo -u brb .venv/bin/python manage.py doctor1 --role doctor --data-dir /var/lib/brb
pi$ sudo -u brb .venv/bin/python manage.py leader1 --role leader --data-dir /var/lib/brb
```
Patient logins are easiest from the app. A medic opens a patient and uses **Create login**.

---

## Part 3: Run the app

### Step 10. Test run
```bash
pi$ cd /opt/bio-resilience-box
pi$ sudo -u brb .venv/bin/python run.py --demo --host 0.0.0.0 --port 8080 --data-dir /var/lib/brb-demo
```
On a phone or laptop on the **same network**, open `http://brb.local:8080`, or `http://<pi-ip>:8080` (`hostname -I` shows the IP). Sign in as `medic` / `demo-pass-2026`. Stop the server with **Ctrl+C**.

### Step 11. Start automatically on boot (systemd)
```bash
pi$ sudo cp /opt/bio-resilience-box/scripts/brb.service /etc/systemd/system/brb.service
pi$ sudo systemctl daemon-reload
pi$ sudo systemctl enable --now brb
pi$ systemctl status brb          # should show "active (running)"
pi$ journalctl -u brb -f          # live log (Ctrl+C to leave)
```
The service runs **demo mode** on port 8080. For the real prototype, edit `ExecStart` in `/etc/systemd/system/brb.service`. The comment in the file shows the line to use. The app refuses non-demo network access without HTTPS: that needs a certificate the phones trust, which Part 4 covers.

Useful commands: `sudo systemctl restart brb`, `sudo systemctl stop brb`.

### Step 12. Backups and demo reset
**Back up** the database and both keys together. Without `records.key` the records can't be read.
```bash
pi$ sudo mkdir -p /root/brb-backups
pi$ sudo -u brb sqlite3 /var/lib/brb/brb.sqlite ".backup /var/lib/brb/backup.sqlite"
pi$ sudo tar -czf /root/brb-backups/brb-$(date +%F).tgz -C /var/lib/brb backup.sqlite records.key report_hmac.key
pi$ sudo rm /var/lib/brb/backup.sqlite
```
Copy the backup file off the Pi to an encrypted USB drive. Test a restore in an empty folder now and then.

**Reset the demo** to fresh synthetic data:
```bash
pi$ sudo systemctl stop brb
pi$ sudo rm -rf /var/lib/brb-demo/*
pi$ sudo -u brb /opt/bio-resilience-box/.venv/bin/python /opt/bio-resilience-box/scripts/pi_init_db.py --data-dir /var/lib/brb-demo --demo
pi$ sudo systemctl start brb
```

### Updating the app later
Pack and copy the new project as in Quick install step 1, then on the Pi:
```bash
pi$ cd ~ && tar -xzf brb.tgz && sudo bash ~/bio-resilience-box/scripts/pi_install.sh
```
The installer stops the service, replaces the app in `/opt`, updates the Python packages and starts it again. The data and keys in `/var/lib` aren't touched, and the app upgrades the database tables itself on start. The hotspot settings stay in place.

### Shutting down and powering on
Shut down before removing power, so the database isn't cut off mid-write:
```bash
pi$ sudo shutdown -h now
```
Wait for the green light to stop flashing, then unplug. On power-on, the app, the portal firewall and the hotspot all start by themselves (about 30–60 seconds). To check:
```bash
pi$ systemctl is-active brb brb-portal ollama   # "active" for each (ollama only if installed)
pi$ nmcli -t -f NAME,DEVICE connection show --active   # brb-hotspot on wlan0
```

---

## Part 4: Wi-Fi hotspot and captive portal

Someone joins the Pi's open Wi-Fi, **"Health Hub"**, and their phone shows the community Health Hub straight away. The hotspot is local only: it gives no internet access.

### Before you start
- The app is installed and running (Part 3, or the Quick install).
- **Check how you're connected over SSH.** The hotspot takes over the Pi's Wi-Fi (`wlan0`). If you SSH in over Wi-Fi, the session drops when the hotspot starts. Either plug in an Ethernet cable and SSH to that address, or use `--force` and reconnect through the hotspot (see below).
- Know your 2-letter Wi-Fi country code, for example `TH` or `MM`.

### Step 13. Start the hotspot
```bash
pi$ sudo bash /opt/bio-resilience-box/scripts/pi_hotspot.sh --country TH
```
The script does six things:
1. Checks that NetworkManager and `wlan0` are present, and installs `nftables`, `iw` and `dnsmasq-base` if missing.
2. Sets the Wi-Fi country.
3. Makes every web address a phone asks for point to the Pi (`/etc/NetworkManager/dnsmasq-shared.d/brb-portal.conf`).
4. Adds firewall rules: port 80 goes to the app on 8080, DNS is forced to the Pi, and nothing is forwarded to other networks (`/etc/brb/portal.nft`, loaded at boot by `brb-portal.service`).
5. Tells the app to send phones' "is there internet?" checks to `http://10.42.0.1/?hub=1`, using a drop-in at `/etc/systemd/system/brb.service.d/portal.conf`. It then tests that redirect.
6. Creates the open hotspot `brb-hotspot` on `10.42.0.1`, which starts on every boot.

To use another network name, add `--ssid "Clinic Wi-Fi"`.

**If your SSH session is over Wi-Fi**, the script stops and explains. Run it again with `--force`. About 10 seconds after it finishes, the hotspot starts and your session drops. Join **Health Hub** from the laptop and reconnect with `ssh clone@10.42.0.1`.

### Step 14. Test with a phone
1. Join the Wi-Fi **Health Hub**. No password.
2. Android shows a **"Sign in to Wi-Fi network"** notification, and iPhone opens a **sign-in window** by itself. Both show the Health Hub.
3. If nothing pops up, open `http://10.42.0.1` in the browser. Typing any plain `http://` address also lands on the Hub.
4. Staff sign in at `http://10.42.0.1` with the demo logins.

### Limits
- Phones show the portal in their own **sign-in window**, not the default browser. To keep using the Hub in a normal browser, open `http://10.42.0.1`. A website can't force the default browser to open.
- `https://` addresses can't be redirected. They show a connection error instead of the portal.
- Phones may say "No internet" and may switch to mobile data. On Android, tap **"Use this network as is"** or **"Stay connected"**.
- **For testing only:** the hotspot is open and unencrypted, and the app runs in demo mode with published passwords. Anyone in range can sign in as `medic` and read whatever is sent through the report form, and the Pi's SSH login is reachable from the hotspot. Don't let real community members send real reports until real accounts, HTTPS and SSH keys are in place.
- The portal runs over plain HTTP, which is fine for the public Hub and demo mode. Staff sign-in with real data needs HTTPS, and this must be decided before field use.

### Useful commands
```bash
pi$ nmcli connection show --active             # brb-hotspot should be listed on wlan0
pi$ sudo nft list table inet brb_portal        # firewall rules
pi$ journalctl -u NetworkManager -n 50         # hotspot or DHCP problems
pi$ sudo nmcli connection down brb-hotspot     # stop the hotspot for now (back on next boot)
pi$ sudo bash /opt/bio-resilience-box/scripts/pi_hotspot.sh --remove   # undo everything
```
After `--remove`, connect `wlan0` to a normal Wi-Fi network again with `sudo nmtui`.
