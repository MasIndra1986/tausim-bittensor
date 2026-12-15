import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from .core import Config, simulate, SCENARIOS

HTML = """<!doctype html><html><head><meta charset=utf-8><title>TauSim</title>
<style>body{font-family:system-ui;margin:2rem;background:#0b1020;color:#e8ecf8}select,input,button{padding:.4rem}
.card{background:#151c33;border-radius:12px;padding:1rem;margin:1rem 0}pre{overflow:auto}</style></head>
<body><h1>TauSim</h1><p>Local Yuma Consensus stress-test for Bittensor subnet builders. No chain, no wallet.</p>
<label>Scenario <select id=s>__OPTS__</select></label>
<label>Kappa <input id=k type=number step=0.05 min=0.1 max=1 value=0.5></label>
<label>Attacker stake <input id=a type=number step=0.05 min=0 max=0.9 value=0.2></label>
<button onclick=run()>Run simulation</button><div class=card id=out>Press Run.</div>
<script>async function run(){let q=new URLSearchParams({scenario:s.value,kappa:k.value,attacker_stake:a.value});
let r=await(await fetch('/api/run?'+q)).json();let h=r.history.at(-1);
out.innerHTML='<h2>'+r.verdict+'</h2><p>Attacker share '+(h.attacker_miner_share*100).toFixed(2)+'% | uplift x'+r.attacker_uplift.uplift_x+
' | fairness '+h.fairness_corr_quality_reward+' | Gini '+h.reward_gini+' | flags '+r.flags.length+'</p><pre>'+JSON.stringify(r.flags,null,2)+'</pre>'}</script>
</body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/run":
            q = parse_qs(u.query)
            cfg = Config(scenario=q.get("scenario", ["collusion"])[0],
                         kappa=float(q.get("kappa", [0.5])[0]),
                         attacker_stake=float(q.get("attacker_stake", [0.2])[0]))
            body = json.dumps(simulate(cfg)).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
        else:
            opts = "".join(f"<option>{s}</option>" for s in SCENARIOS)
            body = HTML.replace("__OPTS__", opts).encode()
            self.send_response(200); self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

def serve(port=8765):
    print(f"TauSim dashboard: http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), H).serve_forever()
