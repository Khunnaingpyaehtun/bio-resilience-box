"""Local development launcher. Demo and unseeded data directories are isolated."""
import argparse, os
from pathlib import Path
parser = argparse.ArgumentParser()
parser.add_argument("--demo", action="store_true", help="Use synthetic sample records and demo accounts")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, default=8080)
parser.add_argument("--data-dir")
parser.add_argument("--tls-cert")
parser.add_argument("--tls-key")
args = parser.parse_args()
if bool(args.tls_cert) != bool(args.tls_key):
    parser.error("Provide both --tls-cert and --tls-key")
root = Path(__file__).resolve().parent
os.environ["BRB_DATA_DIR"] = str(Path(args.data_dir).resolve() if args.data_dir else root / ("demo-data" if args.demo else "data"))
os.environ["BRB_DEMO"] = "1" if args.demo else "0"
if args.host not in ("127.0.0.1", "localhost", "::1") and not args.tls_cert and not args.demo:
    parser.error("Use TLS for non-demo LAN hosting.")
if args.demo:
    print("SYNTHETIC DEMO ONLY. medic / doctor / leader; password: demo-pass-2026", flush=True)
if not args.demo:
    print("Unvalidated prototype. Add users with manage.py. Do not enter real patient records.", flush=True)
import uvicorn
uvicorn.run("app:app", host=args.host, port=args.port, ssl_certfile=args.tls_cert, ssl_keyfile=args.tls_key, access_log=False)
