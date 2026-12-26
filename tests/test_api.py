import base64, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import httpx
temp=tempfile.TemporaryDirectory()
os.environ["BRB_DATA_DIR"]=temp.name
os.environ["BRB_DEMO"]="1"
import app as brb

class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(brb.app)
        cls.client.__enter__()
        cls.headers={}
        for role in ("medic","doctor","leader"):
            r=cls.client.post("/api/login",json={"username":role,"password":"demo-pass-2026"})
            assert r.status_code==200,r.text
            cls.headers[role]={"Authorization":"Bearer "+r.json()["token"]}
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)
        temp.cleanup()
    def call(self,method,path,role="medic",**kw):
        return self.client.request(method,"/api"+path,headers=self.headers[role],**kw)
    def test_01_public_and_permissions(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(self.client.get("/assets/app.js").status_code,200)
        self.assertEqual(self.client.get("/api/records/patients").status_code,401)
        self.assertEqual(self.call("GET","/records/patients","leader").status_code,403)
        self.assertEqual(self.call("GET","/records/stock","leader").status_code,200)
        self.assertEqual(self.call("GET","/dashboard","leader").json().get("recent_patients"),None)
        self.assertEqual(self.call("POST","/handover/export","leader",json={"passphrase":"example-passphrase"}).status_code,403)
    def test_02_patient_and_visit(self):
        r=self.call("POST","/records/patients",json={"alias":"TEST-SYNTH-101","age_group":"Unknown","priority":"Not reviewed"});self.assertEqual(r.status_code,201,r.text)
        p=r.json()
        v=self.call("POST","/records/visits",json={"patient_id":p["id"],"date":"2026-12-26","vitals":"Synthetic data","symptoms":"Demo"});self.assertEqual(v.status_code,201,v.text)
        data=p["data"];data["priority"]="Routine"
        self.assertEqual(self.call("PUT","/records/patients/"+p["id"],json={"revision":1,"data":data}).status_code,200)
        self.assertEqual(self.call("PUT","/records/patients/"+p["id"],json={"revision":1,"data":data}).status_code,409)
        with brb.db() as c:
            raw=c.execute("SELECT payload FROM records WHERE id=?",(p["id"],)).fetchone()[0]
        self.assertNotIn(b"TEST-SYNTH-101",raw)
        self.assertEqual(self.call("GET","/records/patients","doctor").status_code,200)
    def test_03_stock_transaction(self):
        p=self.call("POST","/records/stock",json={"name":"Test supplies","quantity":4,"minimum":2}).json()
        self.assertEqual(self.call("POST","/stock/"+p["id"]+"/adjust",json={"revision":1,"delta":-9}).status_code,422)
        r=self.call("POST","/stock/"+p["id"]+"/adjust",json={"revision":1,"delta":-2,"note":"Demo issue"});self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()["data"]["quantity"],2)
        self.assertTrue(any(x["data"]["stock_id"]==p["id"] for x in self.call("GET","/records/movements").json()))
        self.assertEqual(self.call("POST","/stock/"+p["id"]+"/adjust",json={"revision":1,"delta":4}).status_code,409)
    def test_04_water_environment(self):
        self.assertEqual(self.call("POST","/records/water","leader",json={"source":"Test","date":"2026-12-26","arsenic":12,"ph":7}).status_code,201)
        self.assertEqual(self.call("POST","/records/environment","leader",json={"location":"Test","temperature":30,"humidity":101}).status_code,422)
        self.assertEqual(self.call("POST","/records/environment","leader",json={"location":"Test","temperature":30,"humidity":80}).status_code,201)
    def test_05_encrypted_handover(self):
        r=self.call("POST","/records/patients",json={"alias":"EXPORT-SYNTH-101"}).json()
        pw="example-passphrase"
        pkg=self.call("POST","/handover/export",json={"passphrase":pw,"patient_ids":[r["id"]],"include_stock":False}).json()
        self.assertEqual(pkg["format"],"brb-handover-1")
        self.assertNotIn(b"EXPORT-SYNTH-101",base64.b64decode(pkg["ciphertext"]))
        self.assertEqual(self.call("POST","/handover/import",json={"passphrase":"different-passphrase","package":pkg}).status_code,422)
        data={"passphrase":pw,"package":pkg,"commit":False}
        self.assertEqual(self.call("POST","/handover/import",json=data).json()["unchanged"],1)
        changed=dict(r["data"]);changed["notes"]="New local record"
        self.assertEqual(self.call("PUT","/records/patients/"+r["id"],json={"revision":1,"data":changed}).status_code,200)
        self.assertEqual(self.call("POST","/handover/import",json={**data,"commit":True}).json()["conflicts"],1)
        with brb.db() as c:c.execute("DELETE FROM records WHERE id=?",(r["id"],))
        self.assertEqual(self.call("POST","/handover/import",json=data).json()["new"],1)
        self.assertFalse(any(x["id"]==r["id"] for x in self.call("GET","/records/patients").json()))
        self.assertEqual(self.call("POST","/handover/import",json={**data,"commit":True}).json()["new"],1)
    def test_06_ai_fails_without_ollama(self):
        with patch.object(brb.httpx,"get",side_effect=httpx.ConnectError("not running")),patch.object(brb.httpx,"post",side_effect=httpx.ConnectError("not running")):
            self.assertFalse(self.call("GET","/ai/status").json()["reachable"])
            self.assertEqual(self.call("POST","/ai/summary").status_code,503)
    def test_07_ai_request_contract(self):
        class Response:
            def raise_for_status(self): pass
            def json(self): return {"message":{"content":"TEST ONLY: administrative draft"}}
        with patch.object(brb.httpx,"post",return_value=Response()) as m:
            r=self.call("POST","/ai/summary")
            self.assertEqual(r.status_code,200,r.text)
            sent=str(m.call_args.kwargs["json"])
            self.assertNotIn("EXPORT-SYNTH-101",sent)
            self.assertNotIn("Synthetic data",sent)
            self.assertFalse(m.call_args.kwargs["json"]["stream"])
    def test_08_no_expired_sessions_access(self):
        r=self.client.post("/api/login",json={"username":"medic","password":"demo-pass-2026"}).json()
        header={"Authorization":"Bearer "+r["token"]}
        self.assertEqual(self.client.post("/api/logout",headers=header).status_code,200)
        self.assertEqual(self.client.get("/api/records/patients",headers=header).status_code,401)

if __name__=="__main__": unittest.main(verbosity=2)
