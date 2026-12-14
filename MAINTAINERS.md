# Maintenance and release process

The portfolio is maintained as a public engineering preview. There is no claim of external contributors, production deployment, or adoption.

## Review and release

- A change starts with an issue or a documented engineering need, uses a scoped branch, and keeps independent reference data in tests.
- Run the existing quality gates, cross-platform CI, package smoke checks and security workflows. Investigate findings rather than silencing them.
- Use semantic versioning for individually packaged tools. A portfolio release is a prerelease snapshot, not certification.
- Publish only artifacts built from the reviewed public tree; record SHA-256 and release scope. Do not publish private materials or grant reuse rights without authorization.
- Dependency updates are proposed by Dependabot and reviewed before merging. Do not enable automatic merging.
- Revisit supported versions and known limitations with each release. Security reports follow SECURITY.md.

## Community readiness

Feedback and bug reports are welcome through issues. Report using synthetic or authorized examples. No participation, usage numbers or endorsement may be invented. Code contributions to the MCP toolkit are accepted subject to its MIT license and contribution guidance; all other labs are outside that grant. See LICENSE-SCOPE.md. The project makes no guaranteed response-time or support commitment.

## Ownership

The repository owner controls release and licensing decisions. Automated tools produce evidence; human review remains responsible for interpretation. An AI review is not an external certification.

## Provenance

The attested package workflow builds from main and uses GitHub artifact attestations. Verify the actual downloaded artifact with gh attestation verify FILE --repo abdel1711/open-engineering-portfolio. Only artifacts that verify may be described as attested.
