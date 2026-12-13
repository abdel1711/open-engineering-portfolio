"""Loopback HTTP test fixture: server-side opaque token and browser session.
No real OAuth provider, JWT signing, TLS, or production authentication.
"""

import json
import secrets
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data, headers=()):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def session(self):
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
            sid = cookie["sid"].value
            with self.server.lock:
                s = self.server.sessions.get(sid)
                if s and s["expires"] > time.monotonic():
                    return sid, s
        except (KeyError, ValueError):
            pass
        return None, None

    def do_GET(self):
        if self.path != "/resource":
            return self.reply(404, {"error": "not found"})
        _, s = self.session()
        if not s:
            return self.reply(401, {"error": "session required"})
        # Synthetic upstream authorization checks the server-held token.
        if not s["upstream_token"]:
            return self.reply(403, {"error": "upstream denied"})
        self.reply(200, {"resource": "synthetic"})

    def do_POST(self):
        if self.path == "/fixture-login":
            # Fixture-only endpoint, no real identity validation.
            sid, csrf, token = (secrets.token_urlsafe(24) for _ in range(3))
            with self.server.lock:
                self.server.sessions[sid] = {
                    "csrf": csrf,
                    "upstream_token": token,
                    "expires": time.monotonic() + 60,
                }
            return self.reply(
                200,
                {"csrf": csrf},
                [
                    (
                        "Set-Cookie",
                        f"sid={sid}; Path=/; HttpOnly; Secure; SameSite=Strict",
                    )
                ],
            )
        sid, s = self.session()
        if not s:
            return self.reply(401, {"error": "session required"})
        if not secrets.compare_digest(self.headers.get("X-CSRF-Token", ""), s["csrf"]):
            return self.reply(403, {"error": "csrf check failed"})
        if self.path == "/logout":
            with self.server.lock:
                self.server.sessions.pop(sid, None)
            return self.reply(
                200,
                {"logged_out": True},
                [
                    (
                        "Set-Cookie",
                        "sid=; Max-Age=0; Path=/; HttpOnly; Secure; SameSite=Strict",
                    )
                ],
            )
        return self.reply(404, {"error": "not found"})


def start_fixture():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.sessions = {}
    server.lock = threading.Lock()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread
