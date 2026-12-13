"""Isolated educational comparison of token exposure in two HTTP architectures.
No real authentication or external identity provider. Loopback only.
"""

import json
import secrets
import threading
import time
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data, headers=()):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def session_id(self):
        try:
            return SimpleCookie(self.headers.get("Cookie", ""))["sid"].value
        except (KeyError, CookieError):
            return None

    def do_POST(self):
        with self.server.lock:
            now = time.monotonic()
            for key in list(self.server.sessions):
                if self.server.sessions[key]["expires"] <= now:
                    expired = self.server.sessions.pop(key)
                    self.server.bearers.pop(expired["token"], None)
            for key in list(self.server.bearers):
                if self.server.bearers[key] <= now:
                    del self.server.bearers[key]
            if self.path == "/baseline/login":
                token = secrets.token_urlsafe(32)
                self.server.bearers[token] = now + 60
                return self.reply(200, {"access_token": token})
            if self.path == "/bff/login":
                # Rotate an existing session, even in this synthetic fixture.
                old = self.server.sessions.pop(self.session_id(), None)
                if old:
                    self.server.bearers.pop(old["token"], None)
                sid, token, csrf = (secrets.token_urlsafe(32) for _ in range(3))
                self.server.sessions[sid] = {
                    "token": token,
                    "csrf": csrf,
                    "expires": now + 60,
                }
                self.server.bearers[token] = now + 60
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
            if self.path == "/bff/logout":
                s = self.server.sessions.get(self.session_id())
                if not s:
                    return self.reply(401, {"error": "session required"})
                if not secrets.compare_digest(
                    s["csrf"], self.headers.get("X-CSRF-Token", "")
                ):
                    return self.reply(403, {"error": "csrf check failed"})
                self.server.sessions.pop(self.session_id(), None)
                self.server.bearers.pop(s["token"], None)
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

    def do_GET(self):
        with self.server.lock:
            now = time.monotonic()
            if self.path == "/baseline/resource":
                auth = self.headers.get("Authorization", "")
                token = auth[7:] if auth.startswith("Bearer ") else ""
            elif self.path == "/bff/resource":
                s = self.server.sessions.get(self.session_id())
                token = s["token"] if s and s["expires"] > now else ""
            else:
                return self.reply(404, {"error": "not found"})
            if self.server.bearers.get(token, 0) <= now:
                return self.reply(401, {"error": "unauthorized"})
            return self.reply(200, {"resource": "synthetic"})


def start_fixture():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.lock = threading.Lock()
    server.sessions = {}
    server.bearers = {}
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread
