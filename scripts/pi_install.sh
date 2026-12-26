#!/usr/bin/env bash
# Install or update Bio-Resilience Box on a Raspberry Pi 5 (Raspberry Pi OS Bookworm, 64-bit).
#
# Run it from the unpacked project folder in your home directory:
#     sudo bash ~/bio-resilience-box/scripts/pi_install.sh
#
# What it does (safe to run again; it never deletes data or keys):
#   1. Checks the system and installs python3-venv, sqlite3 and rsync.
#   2. Creates the service user "brb" and the data folders /var/lib/brb and /var/lib/brb-demo.
#   3. Copies the app to /opt/bio-resilience-box (without any Windows .venv or local data).
#   4. Creates a Python virtual environment and installs requirements.txt.
#   5. Creates or upgrades the DEMO database (synthetic data) in /var/lib/brb-demo.
#   6. Installs the systemd service, starts it, and checks that it answers on port 8080.
set -euo pipefail

APP=/opt/bio-resilience-box
DEMO_DATA=/var/lib/brb-demo
REAL_DATA=/var/lib/brb
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

step() { printf '\n\033[1;34m== %s\033[0m\n' "$*"; }
fail() { printf '\n\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

step "1/6 Checking the system"
[ "$(id -u)" -eq 0 ] || fail "Run with sudo:  sudo bash $0"
[ -f "$SRC/app.py" ] && [ -f "$SRC/requirements.txt" ] || fail "Can't find app.py next to scripts/ (looked in $SRC)"
echo "Project source: $SRC"
echo "Architecture:   $(uname -m)"
grep -q 'VERSION_CODENAME' /etc/os-release && . /etc/os-release && echo "OS:             ${PRETTY_NAME:-unknown}"
apt-get update
apt-get install -y python3-venv python3-pip sqlite3 rsync
python3 - <<'PY' || fail "Python 3.11 or newer is required"
import sys
print("Python:        ", sys.version.split()[0])
sys.exit(0 if sys.version_info >= (3, 11) else 1)
PY

step "2/6 Service user and data folders"
if id brb >/dev/null 2>&1; then
  echo "User brb already exists"
else
  useradd --system --home "$REAL_DATA" --shell /usr/sbin/nologin brb
  echo "Created system user brb (no login)"
fi
mkdir -p "$REAL_DATA" "$DEMO_DATA"
chown brb:brb "$REAL_DATA" "$DEMO_DATA"
chmod 700 "$REAL_DATA" "$DEMO_DATA"
ls -ld "$REAL_DATA" "$DEMO_DATA"

step "3/6 Copying the app to $APP"
if systemctl is-active --quiet brb 2>/dev/null; then
  echo "Stopping the running service for the update"
  systemctl stop brb
fi
mkdir -p "$APP"
if [ "$SRC" != "$APP" ]; then
  rsync -a --delete \
    --exclude '.venv/' --exclude 'data/' --exclude 'demo-data/' \
    --exclude '__pycache__/' --exclude '*.pyc' \
    "$SRC/" "$APP/"
fi
chown -R root:root "$APP"
chmod -R u=rwX,go=rX "$APP"
# Files copied from Windows may have CRLF line endings: fix the ones the shell and systemd read.
sed -i 's/\r$//' "$APP"/scripts/*.sh "$APP"/scripts/brb.service
ls "$APP"

step "4/6 Python virtual environment"
[ -x "$APP/.venv/bin/python" ] || python3 -m venv "$APP/.venv"
"$APP/.venv/bin/pip" install --upgrade pip
"$APP/.venv/bin/pip" install -r "$APP/requirements.txt"
chmod -R u=rwX,go=rX "$APP/.venv"

step "5/6 Demo database (synthetic data only)"
cd "$APP"
sudo -u brb "$APP/.venv/bin/python" scripts/pi_init_db.py --data-dir "$DEMO_DATA" --demo

step "6/6 systemd service"
install -m 644 "$APP/scripts/brb.service" /etc/systemd/system/brb.service
systemctl daemon-reload
systemctl enable brb
systemctl restart brb
echo "Waiting for the app to answer on port 8080..."
ok=0
for _ in $(seq 1 20); do
  if python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/',timeout=2).status==200 else 1)" 2>/dev/null; then
    ok=1; break
  fi
  sleep 1
done
if [ "$ok" -ne 1 ]; then
  systemctl --no-pager status brb || true
  journalctl -u brb -n 40 --no-pager || true
  fail "The service did not answer on port 8080. See the log above."
fi

IPS="$(hostname -I 2>/dev/null || true)"
printf '\n\033[1;32mDone. Bio-Resilience Box is running in DEMO mode.\033[0m\n'
echo "Open from a phone or laptop on the same network:"
echo "    http://$(hostname).local:8080"
for ip in $IPS; do case "$ip" in *:*) ;; *) echo "    http://$ip:8080" ;; esac; done
echo "Demo logins: medic / doctor / leader / patient, password demo-pass-2026"
echo
echo "Useful commands:"
echo "    systemctl status brb        # is it running?"
echo "    journalctl -u brb -f        # live log"
echo "    sudo systemctl restart brb  # restart"
echo "Data and keys: $DEMO_DATA (demo), $REAL_DATA (real prototype, empty until you set it up)"
