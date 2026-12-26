#!/usr/bin/env bash
# Turn the Pi's Wi-Fi into an open "Health Hub" hotspot with a captive portal.
# Anyone who joins is sent to the Bio-Resilience Box community Health Hub.
#
# Install (after scripts/pi_install.sh):
#     sudo bash /opt/bio-resilience-box/scripts/pi_hotspot.sh --country TH
# Options:
#     --country XX   Wi-Fi country code (TH, MM, ...). Needed once if not set yet.
#     --ssid NAME    Network name (default "Health Hub").
#     --force        Continue even if your SSH session runs over Wi-Fi (it will drop).
#     --remove       Undo everything this script set up.
#
# What it sets up (local only, no internet is shared):
#   - NetworkManager hotspot on wlan0, address 10.42.0.1, open (no password).
#   - DNS: every name a phone asks for resolves to the Pi (dnsmasq run by NetworkManager).
#   - Firewall (nftables table "brb_portal"): port 80 -> app on 8080, DNS forced to the Pi,
#     no forwarding between the hotspot and any other network.
#   - The app (brb.service) gets BRB_PORTAL_URL, so phones' "is there internet?" checks are
#     redirected to the Health Hub and the phone shows "Sign in to network".
set -euo pipefail

SSID="Health Hub"; COUNTRY=""; FORCE=0; REMOVE=0
IFACE=wlan0; ADDR=10.42.0.1; CON=brb-hotspot; PORT=8080
PORTAL="http://$ADDR/?hub=1"
DNSMASQ_CONF=/etc/NetworkManager/dnsmasq-shared.d/brb-portal.conf
NFT_FILE=/etc/brb/portal.nft
FW_UNIT=/etc/systemd/system/brb-portal.service
DROPIN=/etc/systemd/system/brb.service.d/portal.conf

step() { printf '\n\033[1;34m== %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33mWARNING: %s\033[0m\n' "$*"; }
fail() { printf '\n\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --country) COUNTRY="${2:-}"; shift 2 ;;
    --ssid)    SSID="${2:-}"; shift 2 ;;
    --force)   FORCE=1; shift ;;
    --remove)  REMOVE=1; shift ;;
    *) fail "Unknown option: $1" ;;
  esac
done
[ "$(id -u)" -eq 0 ] || fail "Run with sudo:  sudo bash $0"

if [ "$REMOVE" -eq 1 ]; then
  step "Removing the hotspot and captive portal"
  nmcli connection delete "$CON" 2>/dev/null && echo "Deleted hotspot profile $CON" || echo "No hotspot profile"
  systemctl disable --now brb-portal 2>/dev/null || true
  rm -f "$DNSMASQ_CONF" "$NFT_FILE" "$FW_UNIT" "$DROPIN"
  rmdir /etc/brb /etc/systemd/system/brb.service.d 2>/dev/null || true
  systemctl daemon-reload
  systemctl restart brb 2>/dev/null || true
  echo "Done. wlan0 is free again; reconnect it to a Wi-Fi network with: sudo nmtui"
  exit 0
fi

step "1/6 Checking the system"
command -v nmcli >/dev/null || fail "NetworkManager (nmcli) not found. Use Raspberry Pi OS Bookworm or newer."
systemctl is-active --quiet NetworkManager || fail "NetworkManager is not running."
ip link show "$IFACE" >/dev/null 2>&1 || fail "No $IFACE Wi-Fi interface found."
systemctl cat brb >/dev/null 2>&1 || fail "brb.service not installed. Run scripts/pi_install.sh first."
[ -n "$SSID" ] && [ "${#SSID}" -le 32 ] || fail "SSID must be 1-32 characters."

missing=()
command -v nft >/dev/null     || missing+=(nftables)
command -v iw >/dev/null      || missing+=(iw)
command -v dnsmasq >/dev/null || missing+=(dnsmasq-base)
if [ "${#missing[@]}" -gt 0 ]; then
  echo "Installing: ${missing[*]}"
  apt-get update && apt-get install -y "${missing[@]}"
fi
NFT="$(command -v nft)"

# Is the SSH session (or the Pi's internet) using wlan0? The hotspot takes wlan0 over.
WLAN_IP="$(ip -4 -o addr show "$IFACE" 2>/dev/null | awk '{print $4}' | cut -d/ -f1 | head -1 || true)"
WLAN_IPS="$(ip -o addr show "$IFACE" 2>/dev/null | awk '{print $4}' | cut -d/ -f1 || true)"
WLAN_CON="$(nmcli -t -f DEVICE,CONNECTION device 2>/dev/null | awk -F: -v d="$IFACE" '$1==d{print $2}' || true)"
SSH_OVER_WIFI=0
if [ -n "$WLAN_IP" ] && [ "$WLAN_IP" != "$ADDR" ]; then
  # Local addresses of established SSH sessions (IPv4 or IPv6), compared with wlan0's addresses.
  SSH_LOCAL="$(ss -Htn state established '( sport = :22 )' 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i ~ /:22$/){print $i; break}}' | sed -E 's/:22$//; s/[][]//g; s/%.*//; s/^::ffff://' || true)"
  for a in $WLAN_IPS; do
    if printf '%s\n' "$SSH_LOCAL" | grep -qxF "$a"; then SSH_OVER_WIFI=1; fi
  done
  # If wlan0 is the only connected interface besides loopback, assume SSH uses it.
  OTHER_UP="$(nmcli -t -f DEVICE,TYPE,STATE device 2>/dev/null | awk -F: -v d="$IFACE" '$1!=d && $2!="loopback" && $3=="connected"' || true)"
  [ -z "$OTHER_UP" ] && SSH_OVER_WIFI=1
fi
if [ -n "$WLAN_CON" ] && [ "$WLAN_CON" != "$CON" ] && [ "$WLAN_CON" != "--" ]; then
  warn "wlan0 is connected to \"$WLAN_CON\" ($WLAN_IP). The hotspot replaces that Wi-Fi connection."
fi
if [ "$SSH_OVER_WIFI" -eq 1 ] && [ "$FORCE" -ne 1 ]; then
  fail "Your SSH session runs over Wi-Fi ($WLAN_IP). Starting the hotspot will cut it.
Options:
  - Plug in an Ethernet cable, SSH to the Ethernet address, and run this again; or
  - Run again with --force. After about 15 seconds, join the \"$SSID\" Wi-Fi from your
    laptop and reconnect with:  ssh $(logname 2>/dev/null || echo USER)@$ADDR"
fi

step "2/6 Wi-Fi country"
CURRENT="$(iw reg get 2>/dev/null | awk '/^global/{g=1} g&&/^country/{sub(":","",$2); print $2; exit}' || true)"
if [ -n "$COUNTRY" ]; then
  COUNTRY="$(echo "$COUNTRY" | tr '[:lower:]' '[:upper:]')"
  [[ "$COUNTRY" =~ ^[A-Z]{2}$ ]] || fail "Country must be a 2-letter code, e.g. TH or MM."
  if command -v raspi-config >/dev/null; then raspi-config nonint do_wifi_country "$COUNTRY"; else iw reg set "$COUNTRY"; fi
  echo "Wi-Fi country set to $COUNTRY"
elif [ -z "$CURRENT" ] || [ "$CURRENT" = "00" ]; then
  fail "The Wi-Fi country is not set. Run again with --country XX (for example --country TH)."
else
  echo "Wi-Fi country: $CURRENT"
fi
rfkill unblock wifi 2>/dev/null || true

step "3/6 DNS: every name points to the Pi"
mkdir -p "$(dirname "$DNSMASQ_CONF")"
cat > "$DNSMASQ_CONF" <<EOF
# Bio-Resilience Box captive portal (written by scripts/pi_hotspot.sh).
# NetworkManager's hotspot dnsmasq answers every DNS name with the Pi's address.
address=/#/$ADDR
EOF
cat "$DNSMASQ_CONF"

step "4/6 Firewall: port 80 to the app, no internet sharing"
mkdir -p "$(dirname "$NFT_FILE")"
cat > "$NFT_FILE" <<EOF
# Bio-Resilience Box captive portal (written by scripts/pi_hotspot.sh).
table inet brb_portal
delete table inet brb_portal
table inet brb_portal {
  chain prerouting {
    type nat hook prerouting priority dstnat; policy accept;
    iifname "$IFACE" tcp dport 80 counter redirect to :$PORT
    iifname "$IFACE" udp dport 53 counter redirect to :53
    iifname "$IFACE" tcp dport 53 counter redirect to :53
  }
  chain forward {
    type filter hook forward priority filter; policy accept;
    iifname "$IFACE" counter drop
    oifname "$IFACE" counter drop
  }
}
EOF
"$NFT" -c -f "$NFT_FILE" || fail "nftables rejected $NFT_FILE"
cat > "$FW_UNIT" <<EOF
[Unit]
Description=Bio-Resilience Box captive-portal firewall rules
After=network-pre.target nftables.service
Before=network.target NetworkManager.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=$NFT -f $NFT_FILE
ExecStop=$NFT delete table inet brb_portal

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable brb-portal
systemctl restart brb-portal
"$NFT" list table inet brb_portal

step "5/6 App: redirect phones' connectivity checks to the Health Hub"
mkdir -p "$(dirname "$DROPIN")"
cat > "$DROPIN" <<EOF
[Service]
Environment=BRB_PORTAL_URL=$PORTAL
EOF
systemctl daemon-reload
systemctl restart brb
ok=0
for _ in $(seq 1 20); do
  code="$(python3 - <<PY 2>/dev/null || true
import http.client
c=http.client.HTTPConnection("127.0.0.1",$PORT,timeout=2)
c.request("GET","/generate_204",headers={"Host":"connectivitycheck.gstatic.com"})
r=c.getresponse(); print(r.status, r.getheader("Location"))
PY
)"
  if [ "$code" = "302 $PORTAL" ]; then ok=1; break; fi
  sleep 1
done
[ "$ok" -eq 1 ] || { journalctl -u brb -n 30 --no-pager || true; fail "The app did not redirect a test connectivity check (got: ${code:-no answer})."; }
echo "Connectivity check -> 302 $PORTAL  (OK)"

step "6/6 Hotspot \"$SSID\" (open, no password)"
nmcli connection delete "$CON" >/dev/null 2>&1 || true
nmcli connection add type wifi ifname "$IFACE" con-name "$CON" autoconnect yes ssid "$SSID" \
  connection.autoconnect-priority 100 \
  802-11-wireless.mode ap 802-11-wireless.band bg 802-11-wireless.channel 6 \
  802-11-wireless.powersave 2 \
  ipv4.method shared ipv4.addresses "$ADDR/24" ipv6.method disabled >/dev/null
echo "Created hotspot profile $CON (starts automatically on boot)"

finish() {
  printf '\n\033[1;32mHotspot ready.\033[0m\n'
  echo "  Wi-Fi name: $SSID   (open, no password, no internet)"
  echo "  Join it with a phone: it should show \"Sign in to network\" and open the Health Hub."
  echo "  If it doesn't, open  http://$ADDR  in the browser."
  echo "  Staff sign in at     http://$ADDR"
  echo "  SSH over the hotspot: ssh $(logname 2>/dev/null || echo USER)@$ADDR"
  echo "  Undo everything:     sudo bash $0 --remove"
}

if [ "$SSH_OVER_WIFI" -eq 1 ]; then
  finish
  echo
  warn "Starting the hotspot in 10 seconds. This SSH session will drop now."
  systemd-run --quiet --unit=brb-hotspot-up --on-active=10 "$(command -v nmcli)" connection up "$CON"
  exit 0
fi

nmcli connection up "$CON"
sleep 2
nmcli -f GENERAL.STATE,IP4.ADDRESS device show "$IFACE" || true
finish
