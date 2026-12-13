import http.client
import json
import unittest

from comparison import start_fixture


class ArchitectureTests(unittest.TestCase):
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
        status, headers, data = self.request("POST", "/bff/login")
        self.assertEqual(status, 200)
        return headers["Set-Cookie"], data

    def test_baseline_exposes_bearer_in_response(self):
        status, _headers, data = self.request("POST", "/baseline/login")
        self.assertEqual(status, 200)
        self.assertIn("access_token", data)
        self.assertEqual(
            self.request(
                "GET",
                "/baseline/resource",
                {"Authorization": "Bearer " + data["access_token"]},
            )[0],
            200,
        )

    def test_bff_keeps_bearer_server_side(self):
        cookie, data = self.login()
        sid = cookie.split(";", 1)[0].split("=", 1)[1]
        token = self.server.sessions[sid]["token"]
        self.assertNotIn(token, json.dumps(data))
        self.assertNotIn(token, cookie)
        self.assertIn("HttpOnly", cookie)
        self.assertEqual(
            self.request("GET", "/bff/resource", {"Cookie": "sid=" + sid})[0], 200
        )
        self.assertEqual(
            self.request(
                "GET", "/baseline/resource", {"Authorization": "Bearer " + sid}
            )[0],
            401,
        )

    def test_invalid_session(self):
        self.assertEqual(
            self.request("GET", "/bff/resource", {"Cookie": "sid=invalid"})[0], 401
        )

    def test_csrf_logout_and_revocation(self):
        cookie, data = self.login()
        sid = cookie.split(";", 1)[0]
        token = self.server.sessions[sid.split("=", 1)[1]]["token"]
        self.assertEqual(self.request("POST", "/bff/logout", {"Cookie": sid})[0], 403)
        self.assertEqual(
            self.request(
                "POST", "/bff/logout", {"Cookie": sid, "X-CSRF-Token": data["csrf"]}
            )[0],
            200,
        )
        self.assertEqual(self.request("GET", "/bff/resource", {"Cookie": sid})[0], 401)
        self.assertEqual(
            self.request(
                "GET", "/baseline/resource", {"Authorization": "Bearer " + token}
            )[0],
            401,
        )

    def test_rotation(self):
        cookie, _ = self.login()
        sid = cookie.split(";", 1)[0]
        status, headers, _ = self.request("POST", "/bff/login", {"Cookie": sid})
        self.assertEqual(status, 200)
        self.assertNotEqual(headers["Set-Cookie"].split(";", 1)[0], sid)
        self.assertEqual(self.request("GET", "/bff/resource", {"Cookie": sid})[0], 401)

    def test_rotation_revokes_previous_bearer(self):
        cookie, _ = self.login()
        sid = cookie.split(";", 1)[0]
        token = self.server.sessions[sid.split("=", 1)[1]]["token"]
        self.assertEqual(self.request("POST", "/bff/login", {"Cookie": sid})[0], 200)
        self.assertEqual(
            self.request(
                "GET", "/baseline/resource", {"Authorization": "Bearer " + token}
            )[0],
            401,
        )

    def test_cache_control(self):
        _, headers, _ = self.request("POST", "/baseline/login")
        self.assertEqual(headers["Cache-Control"], "no-store")
