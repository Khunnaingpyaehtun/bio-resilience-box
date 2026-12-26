import argparse, getpass, os
from pathlib import Path
p=argparse.ArgumentParser(description="Manage local prototype accounts")
p.add_argument("username")
p.add_argument("--role", choices=["medic","doctor","leader","patient"], required=True)
p.add_argument("--patient-id", help="Required for --role patient: the linked patient record UUID")
p.add_argument("--data-dir", default=str(Path(__file__).resolve().parent/"data"))
a=p.parse_args()
os.environ["BRB_DATA_DIR"]=str(Path(a.data_dir).resolve())
os.environ["BRB_DEMO"]="0"
from app import init_db, add_user
init_db()
pw=getpass.getpass("New password (12+ characters): ")
if pw!=getpass.getpass("Repeat password: ") or len(pw)<12:
    raise SystemExit("Mismatch or password too short")
add_user(a.username,a.role,pw,patient_id=a.patient_id if a.role=="patient" else None)
print("Account created. No existing account was overwritten.")
