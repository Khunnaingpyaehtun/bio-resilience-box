"""Patient role: own record and visits only (synthetic data)."""
import os, tempfile, unittest
from pathlib import Path
os.environ.setdefault("BRB_DATA_DIR",tempfile.mkdtemp()); os.environ["BRB_DEMO"]="1"
import app as brb
from fastapi.testclient import TestClient

class PatientRoleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        brb.DATA=Path(cls.temp.name); brb.FERNET=None; brb.HMAC_KEY=None; brb.SESSIONS.clear(); brb.LOGIN_FAILURES.clear()
        cls.client=TestClient(brb.app); cls.client.__enter__()
        cls.h={r:cls.login(r) for r in ("medic","leader","patient")}
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None); brb.FERNET=None; brb.HMAC_KEY=None; cls.temp.cleanup()
    @classmethod
    def login(cls,user,pw="demo-pass-2026"):
        r=cls.client.post("/api/login",json={"username":user,"password":pw}); assert r.status_code==200,r.text
        return {"Authorization":"Bearer "+r.json()["token"]}
    def get(self,path,who): return self.client.get("/api"+path,headers=self.h[who] if isinstance(who,str) else who)

    def test_own_history_only(self):
        d=self.get("/me/history","patient").json()
        self.assertEqual(d["alias"],"Learner A-014"); self.assertEqual(len(d["visits"]),1)
        self.assertNotIn("priority",d); self.assertNotIn("notes",d["visits"][0])
        self.assertNotIn("Resident",str(d))
    def test_patient_blocked_from_staff_data(self):
        for path in ("/records/patients","/records/visits","/records/stock","/records/water","/dashboard","/staff/health-reports","/ai/status"):
            self.assertEqual(self.get(path,"patient").status_code,403,path)
        self.assertEqual(self.client.post("/api/handover/export",headers=self.h["patient"],json={"passphrase":"example-passphrase"}).status_code,403)
        self.assertEqual(self.client.post("/api/records/visits",headers=self.h["patient"],json={}).status_code,403)
        self.assertEqual(self.get("/me/history","medic").status_code,403)
    def test_staff_create_and_remove_patient_login(self):
        pats=self.get("/records/patients","medic").json()
        target=next(p for p in pats if p["data"]["alias"]=="Resident B-028")
        url=f"/api/patients/{target['id']}/account"
        self.assertEqual(self.client.post(url,headers=self.h["leader"],json={"username":"pt-b028","password":"synthetic-pass-01"}).status_code,403)
        self.assertEqual(self.client.post(url,headers=self.h["medic"],json={"username":"pt-b028","password":"short"}).status_code,422)
        self.assertEqual(self.client.post(url,headers=self.h["medic"],json={"username":"pt-b028","password":"synthetic-pass-01"}).status_code,201)
        self.assertEqual(self.client.post(url,headers=self.h["medic"],json={"username":"pt-b028b","password":"synthetic-pass-01"}).status_code,409)
        self.assertEqual(self.get(url[4:],"medic").json()["username"],"pt-b028")
        h=self.login("pt-b028","synthetic-pass-01")
        self.assertEqual(self.get("/me/history",h).json()["alias"],"Resident B-028")
        self.assertEqual(self.client.delete(url,headers=self.h["medic"]).status_code,200)
        self.assertEqual(self.get("/me/history",h).status_code,401)  # session ended with the login
        self.assertEqual(self.client.post("/api/login",json={"username":"pt-b028","password":"synthetic-pass-01"}).status_code,401)

    def test_stock_history_chart_data(self):
        h=self.get("/stock/history?days=30","leader").json()
        self.assertTrue(h["synthetic"]); self.assertEqual(len(h["dates"]),30); self.assertEqual(len(h["series"]),4)
        for s in h["series"]:
            self.assertEqual(s["values"][-1],s["quantity"])   # today's point equals the register
            self.assertTrue(all(v>=0 for v in s["values"]))
        self.assertEqual(self.get("/stock/history","patient").status_code,403)
        self.assertEqual(self.get("/stock/history?days=500","leader").status_code,422)

if __name__=="__main__": unittest.main(verbosity=2)
