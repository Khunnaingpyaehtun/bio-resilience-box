"""Create or upgrade the Bio-Resilience Box SQLite store and verify it.

Usage (on the Pi, as the service user):
    sudo -u brb /opt/bio-resilience-box/.venv/bin/python scripts/pi_init_db.py --data-dir /var/lib/brb
    sudo -u brb /opt/bio-resilience-box/.venv/bin/python scripts/pi_init_db.py --data-dir /var/lib/brb-demo --demo

What it does:
  1. Creates the data folder (owner-only permissions) and the encryption keys if missing.
  2. Applies db/schema.sql (idempotent) and runs the app's own init/upgrade.
  3. Prints the tables, columns and row counts so you can check the result.
It never deletes or overwrites data or keys.
"""
import argparse, os, sqlite3, sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--data-dir",required=True,help="e.g. /var/lib/brb (real prototype) or /var/lib/brb-demo (demo)")
ap.add_argument("--demo",action="store_true",help="Seed synthetic demo data and demo accounts")
a=ap.parse_args()
data=Path(a.data_dir).resolve()
data.mkdir(parents=True,exist_ok=True)
os.chmod(data,0o700)
os.environ["BRB_DATA_DIR"]=str(data); os.environ["BRB_DEMO"]="1" if a.demo else "0"
sys.path.insert(0,str(root))

db=data/"brb.sqlite"
conn=sqlite3.connect(db)
conn.executescript((root/"db"/"schema.sql").read_text(encoding="utf-8"))
conn.close()

import app            # noqa: E402  (reads BRB_DATA_DIR at import)
app.init_db()         # creates records.key if safe, migrates columns, seeds demo data if --demo
app.report_hmac_key() # creates report_hmac.key
for f in ("brb.sqlite","records.key","report_hmac.key"):
    if (data/f).exists(): os.chmod(data/f,0o600)

conn=sqlite3.connect(db)
print(f"Store: {db}")
print("journal_mode:",conn.execute("PRAGMA journal_mode").fetchone()[0],
      "| integrity:",conn.execute("PRAGMA integrity_check").fetchone()[0])
for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    cols=", ".join(r[1] for r in conn.execute(f"PRAGMA table_info({name})"))
    n=conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(f"  {name:<24} {n:>5} rows   ({cols})")
print("  records by kind:",dict(conn.execute("SELECT kind,COUNT(*) FROM records GROUP BY kind").fetchall()))
print("  accounts by role:",dict(conn.execute("SELECT role,COUNT(*) FROM accounts GROUP BY role").fetchall()))
mode=conn.execute("SELECT value FROM meta WHERE key='mode'").fetchone()
print("  mode:",mode[0] if mode else "-")
conn.close()
print("Keys present:",[f for f in ("records.key","report_hmac.key") if (data/f).exists()],"-> back these up with brb.sqlite.")
if not a.demo: print("Next: create staff accounts with  python manage.py <name> --role medic --data-dir",data)
