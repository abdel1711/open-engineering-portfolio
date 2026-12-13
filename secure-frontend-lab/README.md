# Secure Frontend Architecture Lab

**Compare browser-accessible tokens with server-side OAuth token handling.**

Status: educational HTTP test fixture and design proposal, not a deployed authentication solution.

Compare a synthetic browser application using JavaScript-accessible access tokens with a Backend-for-Frontend (BFF) that keeps OAuth tokens server-side and exposes only an opaque browser session cookie. Evaluate token exposure, session lifecycle, CSRF defenses, XSS impact, authorization, logout and session expiry using isolated test fixtures.

A BFF reduces direct OAuth token exposure to browser JavaScript; it does not eliminate XSS, unauthorized requests from a compromised page or CSRF. Cookie settings (HttpOnly, Secure and appropriate SameSite), explicit CSRF protection, session rotation and server-side authorization require independent validation.

Milestones: threat model; standards-based reference architecture; isolated test harness; browser integration tests; comparative report. No production security or past project results are claimed.

Public background: [OAuth for browser-based applications (IETF)](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-browser-based-apps), [OAuth security best current practice (RFC 9700)](https://www.rfc-editor.org/rfc/rfc9700.html).

## Executable demonstration (V0.1)

Loopback HTTP integration fixture for server-held synthetic access tokens, opaque session cookies, CSRF checks, logout and expiry. It does not implement a real OAuth provider, JWT validation, TLS or a browser XSS comparison; no production security guarantee.

From this directory, run `python -B -m unittest discover -p test*.py -v`. See the root README for dependencies and shared validation.

## Comparative HTTP integration lab (V0.2)

`comparison.py` implements two loopback-only synthetic HTTP architectures: a baseline that returns a bearer token in the response body and a BFF-style session that keeps the token server-side. The suite measures actual HTTP behavior: response exposure, opaque session access, missing CSRF token, logout and token revocation, session rotation and cache-control.

```sh
python -B -m unittest -v test_comparison.py
```

The test client deliberately sends cookie headers; it is not a browser test of HttpOnly or Secure enforcement. There is no TLS, actual JWT, identity provider, real user authentication, or exploit simulation. This illustrates reduced bearer exposure, not immunity to XSS or CSRF and not a production-ready auth service. All data is generated in memory. Do not deploy the fixture.

Reference: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
