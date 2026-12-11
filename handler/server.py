"""The handler: a tiny HTTP server that scores windows.

    python3 server.py starter_model.json 8765

Endpoints:
  GET  /v1/health   -> {"ok": true}
  POST /v1/windows  -> {"windows":[...]} returns {"verdicts":[...]}
  POST /v1/label    -> {"label":"legit"|"cheat","window":{...}} appends training data

No auth, no TLS, no database. This is the open version: run it on
localhost or behind your own proxy, and do not expose it to the
internet as-is unless you enjoy strangers training your model for you.
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from model import AimModel

MODEL=AimModel.load(sys.argv[1] if len(sys.argv)>1 else "starter_model.json")
PORT=int(sys.argv[2]) if len(sys.argv)>2 else 8765

class Handler(BaseHTTPRequestHandler):
    def _send(self,obj,code=200):
        body=json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self._send({"ok":True}) if self.path=="/v1/health" else self._send({"error":"nope"},404)
    def do_POST(self):
        try: data=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))))
        except Exception: return self._send({"error":"bad json"},400)
        if self.path=="/v1/windows":
            verdicts=[]
            for win in data.get("windows",[]):
                score=MODEL.score_window(win)
                verdicts.append({"subject":win.get("subject","?"),"score":round(score,4),
                                 "flagged":score>=MODEL.threshold})
            return self._send({"verdicts":verdicts})
        if self.path=="/v1/label":
            if data.get("label") not in ("legit","cheat"): return self._send({"error":"label?"},400)
            with open("data/labelled.jsonl","a") as fh: fh.write(json.dumps(data)+"\n")
            return self._send({"ok":True})
        self._send({"error":"nope"},404)
    def log_message(self,*a): pass

if __name__=="__main__":
    print(f"handler on http://127.0.0.1:{PORT}")
    HTTPServer(("127.0.0.1",PORT),Handler).serve_forever()
