import json
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request

class WebSmokeTests(unittest.TestCase):
    def test_dashboard_assets_and_authorized_real_run(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.abspath("src")
        proc = subprocess.Popen([sys.executable, "-m", "realityshift.cli", "serve", "--port", str(port)],
                                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base = f"http://127.0.0.1:{port}"
        try:
            page = None
            for _ in range(60):
                try:
                    page = urllib.request.urlopen(base + "/", timeout=1).read().decode()
                    break
                except Exception:
                    if proc.poll() is not None:
                        self.fail("dashboard server exited before becoming ready")
                    time.sleep(0.1)
            self.assertIsNotNone(page)
            self.assertIn("window.RS_TOKEN", page)
            token = page.split('window.RS_TOKEN="', 1)[1].split('"', 1)[0]
            self.assertTrue(token)
            self.assertIn("Reality Laboratory", page)
            self.assertIn("time-traveler", page)
            self.assertIn("Run challenge", page)
            self.assertIn("text/javascript", urllib.request.urlopen(base + "/app.js").headers.get("Content-Type"))
            self.assertIn("text/css", urllib.request.urlopen(base + "/static.css").headers.get("Content-Type"))
            req = urllib.request.Request(base + "/api/run", data=b'{"mode":"reality-check"}', headers={"Content-Type":"application/json"}, method="POST")
            with self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(req)
            self.assertEqual(caught.exception.code, 403)
            payload = json.dumps({"mode":"reality-check","fixture":"defective","scenario":"empty-field"}).encode()
            req = urllib.request.Request(base + "/api/run", data=payload,
                    headers={"Content-Type":"application/json","X-Realityshift-Token":token}, method="POST")
            result = json.loads(urllib.request.urlopen(req, timeout=3).read())
            self.assertEqual(result["results"][0]["gap"]["verdict"], "BEHAVIORAL_MISMATCH")
            base_report = {"scenario_id": "empty-field", "observed": {"status": 200}}
            candidate_report = {"scenario_id": "empty-field", "observed": {"status": 400}}
            payload = json.dumps({"mode": "time-traveler", "base_report": base_report,
                                  "candidate_report": candidate_report}).encode()
            req = urllib.request.Request(base + "/api/run", data=payload,
                    headers={"Content-Type":"application/json","X-Realityshift-Token":token}, method="POST")
            comparison = json.loads(urllib.request.urlopen(req, timeout=3).read())
            self.assertEqual(comparison["mode"], "time-traveler")
            self.assertEqual(comparison["execution_of_repository_code"], "UNSUPPORTED")
            self.assertEqual(comparison["results"][0]["gap"]["verdict"], "BEHAVIORAL_MISMATCH")
        finally:
            proc.terminate()
            try: proc.wait(timeout=4)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait(timeout=4)

if __name__ == "__main__":
    unittest.main()
