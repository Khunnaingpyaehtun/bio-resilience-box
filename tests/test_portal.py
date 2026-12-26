"""Captive-portal redirect for the Pi hotspot (BRB_PORTAL_URL)."""
import os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("BRB_DATA_DIR",tempfile.mkdtemp())
import app as brb
from fastapi.testclient import TestClient

class PortalTest(unittest.TestCase):
    def setUp(self):
        self.saved=brb.PORTAL_URL; brb.PORTAL_URL="http://10.42.0.1/?hub=1"
        self.client=TestClient(brb.app)
    def tearDown(self): brb.PORTAL_URL=self.saved

    def get(self,host,path="/"):
        return self.client.get(path,headers={"host":host},follow_redirects=False)

    def test_phone_connectivity_checks_redirect(self):
        for host,path in [("connectivitycheck.gstatic.com","/generate_204"),("captive.apple.com","/hotspot-detect.html"),
                          ("www.msftconnecttest.com","/connecttest.txt"),("example.com:80","/anything"),("detectportal.firefox.com.","/success.txt")]:
            r=self.get(host,path)
            self.assertEqual(r.status_code,302,host); self.assertEqual(r.headers["location"],"http://10.42.0.1/?hub=1")
            self.assertEqual(r.headers["cache-control"],"no-store")

    def test_own_addresses_served(self):
        for host in ["10.42.0.1","10.42.0.1:8080","192.168.1.60:8080","localhost:8080","clone.local:8080","Clone.local","[::1]:8080",brb.socket.gethostname()]:
            r=self.get(host); self.assertEqual(r.status_code,200,host); self.assertIn("<html",r.text.lower())

    def test_off_by_default(self):
        brb.PORTAL_URL=""
        self.assertFalse(brb.portal_redirect_needed("captive.apple.com"))
        self.assertEqual(self.get("captive.apple.com").status_code,200)

if __name__=="__main__": unittest.main(verbosity=2)
