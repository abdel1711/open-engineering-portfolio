# Container and maintenance review

The initial [Trivy scan](https://github.com/abdel1711/open-engineering-portfolio/actions/runs/49177714279) failed its high/critical gate. The [extracted scanner findings](v7-trivy-initial.json) contain 56 package findings across 15 distinct vulnerability identifiers; 9 entries have a listed fix and 47 do not. This is a package count, not a count of unique vulnerabilities. No secret findings were reported.

The upstream Python base image digest is unchanged. The Dockerfile pins the currently available Debian security updates for libc, OpenSSL and zstd, verified against the package index. The exact OS versions can become unavailable if upstream repositories remove them, in which case a new reviewed build is required. The Trivy gate remains enabled and unsuppressed. Unfixed OS findings are a blocker for claiming production readiness.

CodeQL completed on the V6 commit; the repository API returned no open alerts at that point. The initial local OpenSSF Scorecard attempt timed out; a GitHub Actions workflow now requests a real scorecard artifact using the default repository token and no personal token. No score is claimed until the tool returns a report.

See live [maintenance checks](https://github.com/abdel1711/open-engineering-portfolio/actions/workflows/maintenance.yml) and [Scorecard runs](https://github.com/abdel1711/open-engineering-portfolio/actions/workflows/scorecard.yml).
