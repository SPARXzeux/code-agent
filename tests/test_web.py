import json
import threading
import unittest
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer
from web import Server,TOKEN

class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Server)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
    def test_home(self):
        with urllib.request.urlopen(self.url) as r:
            self.assertIn(b"Architecture Code Agent",r.read())
    def test_status_requires_token(self):
        with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(self.url+"/status")
        self.assertEqual(e.exception.code,404)
    def test_status(self):
        req=urllib.request.Request(self.url+"/status",headers={"X-Agent-Token":TOKEN})
        with urllib.request.urlopen(req) as r:
            self.assertIn("status",json.load(r))
    def test_start_rejects_missing_fields(self):
        req=urllib.request.Request(self.url+"/start",data=b"{}",headers={"X-Agent-Token":TOKEN,"Content-Type":"application/json"})
        with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.urlopen(req)
        self.assertEqual(e.exception.code,400)
