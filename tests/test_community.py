"""Acceptance tests for the Community Health Awareness & Self-Reporting module (synthetic data only)."""
import os, tempfile, unittest, uuid
from pathlib import Path
os.environ.setdefault("BRB_DATA_DIR",tempfile.mkdtemp()); os.environ["BRB_DEMO"]="1"
import app as brb
from fastapi.testclient import TestClient

MM_MESSAGE="ဒီမနက်ကတည်းက ခေါင်းမူးနေပါတယ်။ TEST-SYNTH-MSG"
def report(**kw):
    base={"request_id":str(uuid.uuid4()),"reporting_for":"self","age_group":"Adult","concerns":["HEADACHE","DIZZINESS"],
          "onset":"today","perceived_severity":"moderate","urgent_concern":"unsure","measurements":None,
          "extra_message":MM_MESSAGE,"clinic_reference":"REF-SYNTH-77","permission_to_share":True,"permission_notice_version":"1.0"}
    base.update(kw); return base

class CommunityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()  # own store, so other test modules cannot affect counts
        brb.DATA=Path(cls.temp.name); brb.FERNET=None; brb.HMAC_KEY=None; brb.SESSIONS.clear(); brb.REPORT_RATE.clear()
        cls.client=TestClient(brb.app); cls.client.__enter__()
        cls.h={}
        for role in ("medic","doctor","leader"):
            r=cls.client.post("/api/login",json={"username":role,"password":"demo-pass-2026"}); assert r.status_code==200,r.text
            cls.h[role]={"Authorization":"Bearer "+r.json()["token"]}
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None); brb.FERNET=None; brb.HMAC_KEY=None; cls.temp.cleanup()
    def submit(self,body): return self.client.post("/api/community/health-reports",json=body)
    def staff(self,method,path,role="medic",**kw): return self.client.request(method,"/api/staff"+path,headers=self.h[role],**kw)

    def test_T01_public_portal(self):
        a=self.client.get("/api/community/awareness").json()
        self.assertEqual(len(a["articles"]),6)
        self.assertEqual(a["status"],"draft")
        o=self.client.get("/api/community/report-options").json()
        self.assertEqual(sum(len(g["options"]) for g in o["groups"]),28)
        h=self.client.get("/api/community/help").json()
        self.assertFalse(h["configured"]); self.assertIn("en",h["fallback"])
        for body in (a,o,h): self.assertNotIn("Learner A-014",str(body))
    def test_T02_T15_multiselect_unicode_encrypted(self):
        r=self.submit(report()); self.assertEqual(r.status_code,201,r.text)
        ref=r.json()["report_reference"]; self.assertTrue(ref.startswith("BRB-") and len(ref)>=16)
        self.assertEqual(set(r.json()),{"accepted","report_reference","status","duplicate"})
        items=self.staff("GET","/health-reports").json()["items"]
        rid=next(x["id"] for x in items if x["report_reference"]==ref)
        d=self.staff("GET","/health-reports/"+rid).json()["data"]["original"]
        self.assertEqual(d["concerns"],["HEADACHE","DIZZINESS"]); self.assertEqual(d["extra_message"],MM_MESSAGE)
        with brb.db() as c:
            raw=c.execute("SELECT payload FROM records WHERE id=?",(rid,)).fetchone()[0]
            req=c.execute("SELECT * FROM health_report_requests WHERE report_id=?",(rid,)).fetchone()
        for secret in (MM_MESSAGE.encode(),b"TEST-SYNTH-MSG",b"HEADACHE",b"REF-SYNTH-77"):
            self.assertNotIn(secret,raw); self.assertNotIn(secret,"|".join(map(str,tuple(req))).encode())
    def test_T03_bp_concern_without_measurement(self):
        r=self.submit(report(concerns=["BP_HIGH_CONCERN"],measurements=None)); self.assertEqual(r.status_code,201,r.text)
    def test_T04_incomplete_bp(self):
        self.assertEqual(self.submit(report(measurements={"systolic":130})).status_code,422)
        self.assertEqual(self.submit(report(measurements={"systolic":130,"diastolic":85,"source":"self"})).status_code,201)
        self.assertEqual(self.submit(report(measurements={"temperature":36.8,"measured_at":"2026-12-26T05:00:00"})).status_code,422)
    def test_T05_permission_required(self):
        before=self.staff("GET","/health-reports").json()["total"]
        self.assertEqual(self.submit(report(permission_to_share=False)).status_code,422)
        body=report(); body.pop("permission_to_share")
        self.assertEqual(self.submit(body).status_code,422)
        self.assertEqual(self.staff("GET","/health-reports").json()["total"],before)
    def test_T06_message_rules(self):
        self.assertEqual(self.submit(report(concerns=["OTHER"],extra_message="")).status_code,422)
        self.assertEqual(self.submit(report(concerns=[],extra_message="")).status_code,422)
        self.assertEqual(self.submit(report(concerns=["OTHER"],extra_message="Synthetic other concern")).status_code,201)
    def test_T07_T08_idempotency(self):
        body=report(); first=self.submit(body); self.assertEqual(first.status_code,201)
        again=self.submit(body); self.assertEqual(again.status_code,200)
        self.assertEqual(again.json()["report_reference"],first.json()["report_reference"])
        with brb.db() as c:
            n=c.execute("SELECT COUNT(*) FROM health_report_requests WHERE request_id=?",(body["request_id"],)).fetchone()[0]
        self.assertEqual(n,1)
        self.assertEqual(self.submit({**body,"extra_message":"changed"}).status_code,409)
    def test_T09_T10_access(self):
        self.assertIn(self.client.get("/api/community/health-reports").status_code,(404,405))
        self.assertEqual(self.client.get("/api/staff/health-reports").status_code,401)
        self.assertEqual(self.staff("GET","/health-reports","leader").status_code,403)
        self.assertEqual(self.client.get("/api/records/health_report",headers=self.h["medic"]).status_code,404)
    def test_T11_T12_inbox_and_strict_schema(self):
        self.assertEqual(self.submit(report(patient_id=str(uuid.uuid4()))).status_code,422)
        self.assertEqual(self.submit(report(status="CLOSED")).status_code,422)
        inbox=self.staff("GET","/health-reports?status=NEW","doctor").json()
        self.assertGreaterEqual(inbox["new_count"],3)  # three seeded synthetic reports
        self.assertTrue(all(x["status"]=="NEW" for x in inbox["items"]))
        self.assertEqual(self.staff("GET","/health-reports?limit=500").status_code,422)
    def test_T13_review_link_visit(self):
        rid=next(x for x in self.staff("GET","/health-reports").json()["items"])["id"]
        r=self.staff("GET","/health-reports/"+rid).json(); original=r["data"]["original"]
        self.assertEqual(self.staff("PATCH",f"/health-reports/{rid}/review",json={"revision":r["revision"],"status":"CLOSED"}).status_code,422)
        rv=self.staff("PATCH",f"/health-reports/{rid}/review",json={"revision":r["revision"],"status":"IN_REVIEW","staff_notes":"Synthetic review"})
        self.assertEqual(rv.status_code,200,rv.text); rev=rv.json()["revision"]
        self.assertEqual(self.staff("PATCH",f"/health-reports/{rid}/review",json={"revision":r["revision"],"status":"IN_REVIEW"}).status_code,409)
        self.assertEqual(self.staff("POST",f"/health-reports/{rid}/link",json={"revision":rev,"patient_id":str(uuid.uuid4())}).status_code,404)
        pid=self.client.get("/api/records/patients",headers=self.h["medic"]).json()[0]["id"]
        self.assertEqual(self.staff("POST",f"/health-reports/{rid}/create-visit",json={"revision":rev,"date":"2026-12-26"}).status_code,422)
        lk=self.staff("POST",f"/health-reports/{rid}/link",json={"revision":rev,"patient_id":pid}); self.assertEqual(lk.status_code,200,lk.text)
        v=self.staff("POST",f"/health-reports/{rid}/create-visit",json={"revision":lk.json()["revision"],"date":"2026-12-26"})
        self.assertEqual(v.status_code,201,v.text); self.assertIn("unverified",v.json()["data"]["symptoms"])
        after=self.staff("GET","/health-reports/"+rid).json()
        self.assertEqual(after["data"]["original"],original)
        self.assertEqual(after["data"]["review"]["linked_visit_id"],v.json()["id"])
        self.assertEqual(self.staff("POST",f"/health-reports/{rid}/create-visit",json={"revision":after["revision"],"date":"2026-12-26"}).status_code,409)
        cl=self.staff("PATCH",f"/health-reports/{rid}/review",json={"revision":after["revision"],"status":"CLOSED","staff_notes":"Closed: synthetic"})
        self.assertEqual(cl.status_code,200,cl.text)
        ro=self.staff("PATCH",f"/health-reports/{rid}/review",json={"revision":cl.json()["revision"],"status":"IN_REVIEW","staff_notes":"Reopened: synthetic"})
        self.assertEqual(ro.status_code,200,ro.text)
        with brb.db() as c:
            actions={r[0] for r in c.execute("SELECT action FROM audit WHERE record_id=?",(rid,))}
        self.assertTrue({"review","link","create-visit","reopen"}<=actions)
    def test_T14_oversized_and_html(self):
        self.assertEqual(self.submit(report(extra_message="x"*501)).status_code,422)
        self.assertEqual(self.submit(report(extra_message="bad\x00char")).status_code,422)
        self.assertEqual(self.submit(report(clinic_reference="<script>")).status_code,422)
        r=self.client.post("/api/community/health-reports",content="x",headers={"content-type":"text/plain"}); self.assertEqual(r.status_code,415)
    def test_T19_regression_and_handover(self):
        d=self.client.get("/api/dashboard",headers=self.h["medic"]).json()
        self.assertEqual(d["patient_count"],10); self.assertIn("new_reports",d)
        self.assertIsNone(self.client.get("/api/dashboard",headers=self.h["leader"]).json().get("new_reports"))
        pkg=self.client.post("/api/handover/export",headers=self.h["doctor"],json={"passphrase":"example-passphrase","include_stock":True}).json()
        imp=self.client.post("/api/handover/import",headers=self.h["doctor"],json={"passphrase":"example-passphrase","package":pkg}).json()
        self.assertEqual(imp["conflicts"],0)  # health reports are never in the package; only stock/movements
        self.assertEqual(sorted(brb.HANDOVER),["movements","patients","stock","visits"])

if __name__=="__main__": unittest.main(verbosity=2)
