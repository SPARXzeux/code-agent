"""Automated demo UI-logic, exported ZIP, and sample HTTP integration test.

The JavaScript harness simulates the DOM in Node; it does not provide visual browser QA.
"""
import json
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        archive = root / "output.zip"
        subprocess.run(["node", str(ROOT / "tests" / "test_browser_demo.mjs"), str(archive)], check=True)
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None, "Broken ZIP export"
            assert len(z.namelist()) == 7
            z.extractall(root)
        print("PASS: ZIP integrity and expected seven entries", flush=True)
        generated = root / "test-project" / "project"
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=generated, check=True)
        print("PASS: generated repository unit tests", flush=True)
        server = subprocess.Popen([sys.executable, "-u", "-c",
            'from app import API; from http.server import HTTPServer; s=HTTPServer(("127.0.0.1",0),API); print(s.server_port,flush=True); s.serve_forever()'],
            cwd=generated, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        try:
            port = int(server.stdout.readline())
            url = f"http://127.0.0.1:{port}"
            def request(path, method="GET", data=None):
                req = urllib.request.Request(url + path, method=method,
                    data=json.dumps(data).encode() if data is not None else None,
                    headers={"Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=5) as r:
                        return r.status, json.load(r)
                except urllib.error.HTTPError as e:
                    return e.code, json.load(e)
            assert request("/tasks") == (200, [])
            print("PASS: GET (empty)")
            status, body = request("/tasks", "POST", {"title": "Example task"})
            assert status == 201
            task_id = body["id"]
            print("PASS: POST (create)")
            assert request("/tasks")[1][0]["title"] == "Example task"
            print("PASS: GET (list)")
            assert request(f"/tasks/{task_id}", "PATCH")[0] == 200
            assert request("/tasks")[1][0]["completed"] == 1
            print("PASS: PATCH (complete)")
            assert request(f"/tasks/{task_id}", "DELETE")[0] == 200
            assert request("/tasks") == (200, [])
            print("PASS: DELETE")
            assert request("/tasks", "POST", {"title": " "})[0] == 400
            print("PASS: invalid title rejected")
            assert request("/tasks/999", "PATCH")[0] == 404
            print("PASS: unknown task rejected")
        finally:
            server.terminate()
            server.wait(timeout=5)
            server.stdout.close()

if __name__ == "__main__":
    main()
