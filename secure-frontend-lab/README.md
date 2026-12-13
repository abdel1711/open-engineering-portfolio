# Secure Frontend Architecture Lab

**Compare browser-accessible tokens with server-side OAuth token handling.**

Status: design proposal, not a deployed authentication solution.

Compare a synthetic browser application using JavaScript-accessible access tokens with a Backend-for-Frontend (BFF) that keeps OAuth tokens server-side and exposes only an opaque browser session cookie. Evaluate token exposure, session lifecycle, CSRF defenses, XSS impact, authorization, logout and session expiry using isolated test fixtures.

A BFF reduces direct OAuth token exposure to browser JavaScript; it does not eliminate XSS, unauthorized requests from a compromised page or CSRF. Cookie settings (HttpOnly, Secure and appropriate SameSite), explicit CSRF protection, session rotation and server-side authorization require independent validation.

Milestones: threat model; standards-based reference architecture; isolated test harness; browser integration tests; comparative report. No production security or past project results are claimed.

Public background: [OAuth for browser-based applications (IETF)](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-browser-based-apps), [OAuth security best current practice (RFC 9700)](https://www.rfc-editor.org/rfc/rfc9700.html).
