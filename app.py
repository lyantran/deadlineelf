import json, os, urllib.request, urllib.parse, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
CID = os.environ.get('CONNECTOR_ID', 'YOUR_CONNECTOR_ID')
ORG = os.environ.get('FLY_ORG', 'tr-n-quan')
GW = f'http://sprite.internal/v1/gateway/custom_api/{CID}/v1/apps?org_slug={ORG}'
DL = datetime.datetime(2027, 1, 1, 8, tzinfo=datetime.timezone.utc)

def check():
    try:
        with urllib.request.urlopen(GW, timeout=10) as r:
            d = json.loads(r.read() or b'{}')
            return {'connector': 'Fly Machines', 'http': r.status, 'total_apps': d.get('total_apps')}
    except Exception as e:
        return {'connector': 'Fly Machines', 'error': str(e)}

PAGE = '<h1>Deadline Elf</h1><p>Agent on a Fly Sprite. Ask /api/plan?task=Ship&hours=48</p>'

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == '/api/plan':
            now = datetime.datetime.now(datetime.timezone.utc)
            steps = ['Scope the smallest shippable version', 'Build the core path', 'Test with a real connector call', 'Share a demo and submit']
            body = json.dumps({'agent': 'Deadline Elf', 'task': q.get('task', ['Ship it'])[0], 'hours_left': round((DL-now).total_seconds()/3600, 1), 'plan': steps, 'live': check()}, indent=2).encode()
            ct = 'application/json'
        else:
            body = PAGE.encode(); ct = 'text/html'
        self.send_response(200); self.send_header('Content-Type', ct); self.end_headers(); self.wfile.write(body)

HTTPServer(('0.0.0.0', 8080), H).serve_forever()
