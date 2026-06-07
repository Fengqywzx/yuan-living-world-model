#!/usr/bin/env python3
"""
REST API 接口 · 活体世界模型
启动: python interface/api.py --port 8787
"""
import sys, json
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from http.server import HTTPServer, BaseHTTPRequestHandler

class WorldModelAPI(BaseHTTPRequestHandler):
    interface = None
    def do_GET(self):
        if self.path == '/status':
            self._json({"status": "alive", "name": "赤身", "version": "1.0.0"})
        elif self.path == '/awaken':
            self._json({"awakened": True, "message": "我已苏醒"})
        else:
            self._json({"endpoints": ["/status", "/awaken", "/chat", "/deep"]})
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(length)) if length else {}
        if self.path == '/chat':
            self._json({"response": f"收到: {body.get('message', '')[:200]}"})
        elif self.path == '/deep':
            self._json({"thesis": "...", "antithesis": "...", "synthesis": "..."})
    def _json(self, data):
        self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8787)
    args = p.parse_args()
    server = HTTPServer(('0.0.0.0', args.port), WorldModelAPI)
    print(f"🌐 活体世界模型 API · http://localhost:{args.port}")
    server.serve_forever()

if __name__ == "__main__":
    main()
