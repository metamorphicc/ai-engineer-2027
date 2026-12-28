"""Loopback-only lab server. Start with python serve.py."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import parse_qs, urlsplit

from desk import ask


class DeskHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # The default request log includes the user's question.
        pass

    def send_json(self, status, data):
        content = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        target = urlsplit(self.path)
        if target.path == "/health":
            return self.send_json(200, {"status": "up"})
        if target.path != "/ask":
            return self.send_json(404, {"error": "Use /ask?q=your+question"})
        queries = parse_qs(target.query, keep_blank_values=True).get("q", [])
        if len(queries) != 1 or not 1 <= len(queries[0].strip()) <= 500:
            return self.send_json(400, {"error": "Expected one question of 1 to 500 characters"})
        try:
            answer = ask(queries[0])
        except (OSError, KeyError, ValueError, TypeError):
            return self.send_json(503, {"error": "Handbook unavailable"})
        self.send_json(200, answer)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8765), DeskHandler) as server:
        print("Try http://127.0.0.1:8765/ask?q=How+long+can+I+keep+a+camera")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
