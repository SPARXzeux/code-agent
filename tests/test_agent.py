import json
import tempfile
import threading
import unittest
from pathlib import Path
from agent.core import Project, DeepSeek, generate, parse_markdown, MODEL

BASE=Path(__file__).resolve().parents[1]
def call(i,name,args):
    return {"id":str(i),"type":"function","function":{"name":name,"arguments":json.dumps(args)}}

class FakeAPI:
    def __init__(self, replies): self.replies=iter(replies); self.history=[]
    def complete(self,messages):
        self.history.append([dict(m) for m in messages])
        msg=next(self.replies)
        return msg,"tool_calls" if msg.get("tool_calls") else "stop",{"prompt_tokens":10,"completion_tokens":5}

class AgentTests(unittest.TestCase):
    def test_inputs(self):
        parsed=parse_markdown(BASE/"examples/Architecture_View.md")
        self.assertEqual(len(parsed["fenced_blocks"]),3)
        self.assertIn("class Task",parsed["fenced_blocks"][1]["source"])
        self.assertEqual(parsed["sections"][0]["heading"],"Architecture views")
    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"input.md";p.write_text("")
            with self.assertRaises(ValueError): parse_markdown(p)
    def test_bad_paths(self):
        with tempfile.TemporaryDirectory() as t:
            p=Project(Path(t))
            for name in ["../escape","C:/secret","a\\..\\secret","/etc/passwd","a/../../foo","a/NUL.txt","a/hello:ads","a/../b","a. /b"]:
                with self.subTest(name=name),self.assertRaises(ValueError): p.path(name)
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";root.mkdir()
            outside=Path(t)/"outside";outside.mkdir()
            try: (root/"link").symlink_to(outside,target_is_directory=True)
            except OSError: self.skipTest("Symlink creation not permitted")
            with self.assertRaises(ValueError): Project(root).path("link/file")
    def test_plan_required(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): Project(Path(t)).dispatch("write_file",{"path":"foo.py","content":"pass"})
    def test_static_validation(self):
        with tempfile.TemporaryDirectory() as t:
            p=Project(Path(t));p.dispatch("set_plan",{"plan":"create files"})
            for f,c in {"README.md":"# Example","requirements.txt":"","app.py":"def broken(","tests/test_app.py":"pass"}.items():
                p.dispatch("write_file",{"path":f,"content":c})
            self.assertFalse(p.validate()["ok"])
            p.dispatch("write_file",{"path":"app.py","content":"def add(a,b): return a+b"})
            self.assertTrue(p.validate()["ok"])
    def generate(self,t,api,cancel=None,rounds=32):
        return generate(BASE/"examples/Architecture_Documentation.md",BASE/"examples/Architecture_View.md",t,api,cancel=cancel,rounds=rounds)
    def test_loop_repairs_and_completes(self):
        files={"README.md":"# Example","requirements.txt":"","app.py":"def broken(","tests/test_app.py":"import unittest\nclass T(unittest.TestCase):\n def test_example(self): self.assertEqual(1,1)"}
        api=FakeAPI([
            {"content":None,"tool_calls":[call(1,"set_plan",{"plan":"Create a simple project."})]+[call(i+2,"write_file",{"path":f,"content":c}) for i,(f,c) in enumerate(files.items())]+[call(6,"validate_project",{})]},
            {"content":None,"tool_calls":[call(7,"write_file",{"path":"app.py","content":"def add(a,b): return a+b"}),call(8,"validate_project",{})]},
            {"content":"Project complete."}])
        with tempfile.TemporaryDirectory() as t:
            result=self.generate(t,api)
            self.assertEqual(result["status"],"completed")
            self.assertEqual(result["model"],MODEL)
            self.assertTrue(result["validation"]["ok"])
            self.assertEqual(result["usage"]["prompt_tokens"],30)
            self.assertTrue((Path(result["project"]).parent/"architecture_input.json").is_file())
            self.assertTrue((Path(result["project"]).parent/"run_report.json").is_file())
            self.assertIn("errors",api.history[1][-1]["content"])
    def test_model_cannot_finish_early(self):
        with tempfile.TemporaryDirectory() as t:
            api=FakeAPI([{"content":"Done"}])
            self.assertEqual(self.generate(t,api,rounds=1)["status"],"incomplete")
    def test_cancelled(self):
        ev=threading.Event();ev.set()
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.generate(t,FakeAPI([]),ev)["status"],"cancelled")
    def test_invalid_api_key(self):
        with self.assertRaises(ValueError): DeepSeek("  ")
    def test_fresh_run_directories(self):
        ev=threading.Event();ev.set()
        with tempfile.TemporaryDirectory() as t:
            a=self.generate(t,FakeAPI([]),ev)
            b=self.generate(t,FakeAPI([]),ev)
            self.assertNotEqual(a["project"],b["project"])

if __name__=="__main__": unittest.main()
