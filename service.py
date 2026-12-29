"""Results web service replica.  python3 service.py PORT   (reads parallel_summary.json)"""
import sys, json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8001
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        data = json.load(open("parallel_summary.json"))
        routes = {"/health": {"status": "ok", "replica": PORT}, "/districts": data["district_mean_ndvi"],
                  "/alerts": data["alerts"], "/summary": data}
        if self.path in routes: code, body = 200, routes[self.path]
        else: code, body = 404, {"error": "not found"}
        b = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("X-Replica", str(PORT)); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
class S(ThreadingHTTPServer):
    request_queue_size = 128
S(("127.0.0.1", PORT), H).serve_forever()
