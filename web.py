"""CLI-launched local browser fallback: python web.py."""
import json, secrets, tempfile, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from agent.core import DeepSeek, generate

TOKEN=secrets.token_urlsafe(32)
lock=threading.Lock()
state={"status":"ready","logs":[],"result":None}
cancel=threading.Event()
HTML=r"""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Architecture Code Agent</title><style>
*{box-sizing:border-box}body{font:16px system-ui,sans-serif;background:#f4f6f8;color:#172c45;margin:0}
main{max-width:800px;margin:40px auto;padding:24px}h1{font-size:32px;margin:0}p{color:#53667a}
form{background:white;padding:24px;border-radius:12px;border:1px solid #dce3e9}
label{display:block;margin:14px 0 6px;font-weight:600}input{width:100%;padding:12px;border:1px solid #b8c6d3;border-radius:6px}
button{padding:12px 18px;border:0;border-radius:6px;background:#196f73;color:white;margin:16px 8px 0 0;font-weight:600;cursor:pointer}
button:disabled{opacity:.5}pre{white-space:pre-wrap;background:#172c45;color:#d7e6ef;padding:16px;border-radius:8px;min-height:160px;max-height:350px;overflow:auto}
</style></head><body><main><h1>Architecture Code Agent</h1><p>DeepSeek V4 Pro · Local browser interface</p>
<form id=f><label>DeepSeek API key</label><input id=key type=password required autocomplete=off>
<p>Selected documents are sent to DeepSeek. Your API key is not saved.</p>
<label>Architecture documentation (.md)</label><input id=doc type=file accept=".md" required>
<label>Architecture views / UML (.md)</label><input id=view type=file accept=".md" required>
<label>Output directory on this computer</label><input id=out required placeholder="C:\Users\You\Documents\GeneratedProjects">
<button id=go>Generate project</button><button type=button id=stop disabled>Cancel</button></form>
<h2 id=status>Ready</h2><pre id=logs aria-live=polite></pre></main><script>
const token="TOKEN_PLACEHOLDER", $=id=>document.getElementById(id);
async function post(path,obj){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Agent-Token':token},body:JSON.stringify(obj)});let d=await r.json();if(!r.ok)throw Error(d.error);return d;}
$('f').onsubmit=async e=>{e.preventDefault();$('go').disabled=true;try{
 const d=$('doc').files[0],v=$('view').files[0];if(d.size>512000||v.size>512000)throw Error('Files must be under 512 KB.');
 await post('/start',{key:$('key').value,doc:await d.text(),view:await v.text(),out:$('out').value});$('key').value='';$('stop').disabled=false;
 }catch(e){alert(e.message);$('go').disabled=false;}};
$('stop').onclick=()=>post('/cancel',{}).catch(e=>alert(e.message));
async function poll(){try{let r=await fetch('/status',{headers:{'X-Agent-Token':token}});let d=await r.json();$('status').textContent=d.status;$('logs').textContent=d.logs.join('\n');$('go').disabled=d.status==='running';$('stop').disabled=d.status!=='running';}catch(e){}setTimeout(poll,1000)}poll();
</script></body></html>"""

class Server(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,status,data):
        raw=json.dumps(data).encode()
        self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(raw)
    def authorized(self):
        return secrets.compare_digest(self.headers.get("X-Agent-Token",""),TOKEN)
    def do_GET(self):
        if self.path=="/":
            if self.headers.get("Host")!=f"127.0.0.1:{self.server.server_port}":
                return self.send_json(403,{"error":"Local host only"})
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Cache-Control","no-store");self.send_header("X-Frame-Options","DENY");self.end_headers()
            self.wfile.write(HTML.replace("TOKEN_PLACEHOLDER",TOKEN).encode())
        elif self.path=="/status" and self.authorized():
            with lock: self.send_json(200,state)
        else: self.send_json(404,{"error":"Not found"})
    def do_POST(self):
        if not self.authorized():
            return self.send_json(403,{"error":"Unauthorized"})
        if self.path=="/cancel":
            cancel.set()
            return self.send_json(200,{"ok":True})
        if self.path!="/start":
            return self.send_json(404,{"error":"Not found"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=3_000_000: raise ValueError("Invalid request size.")
            p=json.loads(self.rfile.read(length))
            api=DeepSeek(p["key"])
            if not p["out"].strip() or any(not isinstance(p[k],str) or len(p[k].encode())>512000 or not p[k].strip() for k in ("doc","view")):
                raise ValueError("Provide both files and an output directory.")
            with lock:
                if state["status"]=="running": raise ValueError("A generation is already running.")
                state.update(status="running",logs=[],result=None)
                cancel.clear()
            def log(s):
                with lock: state["logs"].append(s)
            def worker():
                try:
                    with tempfile.TemporaryDirectory() as temp:
                        doc=Path(temp)/"Architecture_Documentation.md";doc.write_text(p["doc"],encoding="utf-8")
                        view=Path(temp)/"Architecture_View.md";view.write_text(p["view"],encoding="utf-8")
                        result=generate(doc,view,p["out"],api,log,cancel)
                    with lock: state.update(status=result["status"],result=result)
                except Exception as e:
                    log(str(e))
                    with lock: state["status"]="failed"
            threading.Thread(target=worker,daemon=True).start()
            self.send_json(200,{"ok":True})
        except (ValueError, KeyError, TypeError) as e:
            self.send_json(400,{"error":str(e)})

if __name__=="__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),Server)
    url=f"http://127.0.0.1:{server.server_port}"
    print("Open",url,"(Ctrl+C to stop)",flush=True)
    webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()
