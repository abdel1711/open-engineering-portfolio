import http.client
import json
import unittest

from poc import start_fixture


class SessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.thread = start_fixture()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, method, path, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=4)
        try:
            c.request(method, path, headers=headers or {})
            r = c.getresponse()
            return r.status, dict(r.getheaders()), json.loads(r.read())
        finally:
            c.close()

    def login(self):
        status, headers, data = self.request("POST", "/fixture-login")
        self.assertEqual(status, 200)
        return headers["Set-Cookie"], data["csrf"], data

    def test_cookie_and_no_token_exposure(self):
        cookie, _csrf, body = self.login()
        self.assertTrue(
            all(x in cookie for x in ("HttpOnly", "Secure", "SameSite=Strict"))
        )
        sid = cookie.split(";", 1)[0].split("=", 1)[1]
        token = self.server.sessions[sid]["upstream_token"]
        self.assertNotIn(token, cookie)
        self.assertNotIn(token, json.dumps(body))

    def test_unauthorized(self):
        self.assertEqual(self.request("GET", "/resource")[0], 401)

    def test_session_and_csrf_logout(self):
        cookie, csrf, _ = self.login()
        headers = {"Cookie": cookie.split(";", 1)[0]}
        self.assertEqual(self.request("GET", "/resource", headers)[0], 200)
        self.assertEqual(self.request("POST", "/logout", headers)[0], 403)
        self.assertEqual(
            self.request("POST", "/logout", dict(headers, **{"X-CSRF-Token": csrf}))[0],
            200,
        )
        self.assertEqual(self.request("GET", "/resource", headers)[0], 401)

    def test_expired_session(self):
        cookie, _, _ = self.login()
        sid = cookie.split(";", 1)[0].split("=", 1)[1]
        with self.server.lock:
            self.server.sessions[sid]["expires"] = 0
        self.assertEqual(
            self.request("GET", "/resource", {"Cookie": cookie.split(";", 1)[0]})[0],
            401,
        )
