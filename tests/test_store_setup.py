"""Database setup safety: schema.sql-first stores start; stores with records never get a new key."""
import os, sqlite3, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def run_app_init(data):
    env={**os.environ,"BRB_DATA_DIR":str(data),"BRB_DEMO":"0"}
    return subprocess.run([sys.executable,"-c","import app;app.init_db()"],cwd=ROOT,env=env,capture_output=True,text=True)

class StoreSetupTest(unittest.TestCase):
    def test_schema_sql_then_app(self):
        with tempfile.TemporaryDirectory() as d:
            c=sqlite3.connect(Path(d)/"brb.sqlite"); c.executescript((ROOT/"db"/"schema.sql").read_text(encoding="utf-8")); c.close()
            r=run_app_init(d); self.assertEqual(r.returncode,0,r.stderr)
            self.assertTrue((Path(d)/"records.key").exists())
            c=sqlite3.connect(Path(d)/"brb.sqlite")
            self.assertEqual(c.execute("PRAGMA journal_mode").fetchone()[0],"wal")
            self.assertIn("patient_id",[x[1] for x in c.execute("PRAGMA table_info(accounts)")]); c.close()
    def test_missing_key_with_records_refuses(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_app_init(d).returncode,0)
            c=sqlite3.connect(Path(d)/"brb.sqlite"); c.execute("INSERT INTO records VALUES('x','patients',1,'t',x'00')"); c.commit(); c.close()
            (Path(d)/"records.key").unlink()
            r=run_app_init(d); self.assertNotEqual(r.returncode,0); self.assertIn("Database key missing",r.stderr)
            self.assertFalse((Path(d)/"records.key").exists())

if __name__=="__main__": unittest.main(verbosity=2)
