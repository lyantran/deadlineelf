import html, json, os, urllib.parse, urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

CID = os.environ.get("CONNECTOR_ID", "YOUR_CONNECTOR_ID")
ORG = os.environ.get("FLY_ORG", "tr-n-quan")
GW = f"http://sprite.internal/v1/gateway/custom_api/{CID}/v1/apps?org_slug={ORG}"
# Official form: 11:59 PM Pacific, January 1, 2027.
DEADLINE = datetime(2027, 1, 2, 7, 59, tzinfo=timezone.utc)

def connector_check():
    try:
        with urllib.request.urlopen(GW, timeout=10) as response:
            data = json.loads(response.read() or b"{}")
            return {"connector": "Fly Machines", "http": response.status, "total_apps": data.get("total_apps")}
    except Exception as exc:
        return {"connector": "Fly Machines", "error": type(exc).__name__}

def plan(task, hours, now=None):
    now = now or datetime.now(timezone.utc)
    hours = max(1, min(720, hours))
    return {
        "agent": "Deadline Elf",
        "task": task[:120],
        "hackmas_deadline_utc": DEADLINE.isoformat(),
        "hours_left": round((DEADLINE - now).total_seconds() / 3600, 1),
        "plan": [
            "Scope the smallest shippable version",
            "Build the core path on the Sprite",
            "Verify one live connector call",
            "Publish the demo and submit the official form",
        ],
        "human_approval_stops": ["public post", "real money", "wallet signing", "API key creation"],
        "live": connector_check(),
    }

def page(task="Ship Deadline Elf", hours=48):
    result = plan(task, hours)
    steps = "".join(f"<li>{html.escape(step)}</li>" for step in result["plan"])
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>
<title>Deadline Elf</title><style>body{{font-family:system-ui;margin:0;background:#101820;color:#f7f3e8}}main{{max-width:760px;margin:auto;padding:48px 20px}}.card{{background:#1b2836;border:1px solid #d9a441;border-radius:20px;padding:28px}}h1{{font-size:48px;margin:0}}b{{color:#ffd166}}code{{color:#8be9fd}}</style>
<main><div class=card><h1>Deadline Elf</h1><p>A personal agent on a Fly Sprite that turns a deadline into a calm shipping plan.</p>
<p><b>{result['hours_left']} hours</b> until the Hack mas submission deadline.</p><ol>{steps}</ol>
<p>Connector proof: <code>{html.escape(json.dumps(result['live']))}</code></p>
<p>Try <code>/api/plan?task=Ship%20the%20demo&amp;hours=48</code></p></div></main></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        task = query.get("task", ["Ship Deadline Elf"])[0]
        try:
            hours = int(query.get("hours", ["48"])[0])
        except ValueError:
            hours = 48
        if parsed.path == "/api/plan":
            body = json.dumps(plan(task, hours), indent=2).encode()
            content_type = "application/json"
        elif parsed.path == "/health":
            body = b'{"ok":true,"agent":"Deadline Elf"}'
            content_type = "application/json"
        else:
            body = page(task, hours).encode()
            content_type = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
