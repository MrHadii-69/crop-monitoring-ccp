"""Round-robin load balancer with failover.  python3 lb.py 8000 8001 8002
Each request tries every backend once (starting at a rotating position), so one dead replica never causes an error."""
import sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LB = int(sys.argv[1]); BACKENDS = [int(p) for p in sys.argv[2:]]
counter = [0]; lock = threading.Lock()
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        with lock:
            start = counter[0]; counter[0] += 1
               for i in range(2 * len(BACKENDS)):
            p = BACKENDS[(start + i) % len(BACKENDS)]
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{p}{self.path}", timeout=2) as r:
                    b = r.read(); self.send_response(r.status)
                    self.send_header("Content-Length", str(len(b))); self.send_header("X-Replica", str(p))
                    self.end_headers(); self.wfile.write(b); return
            except Exception: continue
        self.send_response(503); self.end_headers()
    def log_message(self, *a): pass
class S(ThreadingHTTPServer):
    request_queue_size = 128
S(("127.0.0.1", LB), H).serve_forever()
