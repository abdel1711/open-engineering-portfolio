"""Generate a static portfolio page using actual checked-in runner reports."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/abdel1711/open-engineering-portfolio"


def read(name):
    return json.loads((ROOT / "reports" / name).read_text(encoding="utf-8"))


def main():
    tests = read("v9-tests.json")
    coverage = read("v9-coverage.json")["totals"]
    package = read("v9-package.json")
    gates = read("v9-gates.json")
    bandit = read("v9-bandit.json")["results"]
    rows = "".join(
        f'<tr><td><a href="{BASE}/tree/main/{html.escape(x["lab"], quote=True)}">{html.escape(x["lab"])}</a></td><td>{html.escape(x["status"])}</td><td>{x["tests_run"]}</td></tr>'
        for x in tests["labs"]
    )
    status = "Passed" if gates["configured_gates_passed"] else "Not passed"
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open Engineering Portfolio | Quality evidence</title>
<style>
:root {{color-scheme:light dark; font-family:system-ui,sans-serif}} body {{max-width:980px;margin:0 auto;padding:32px 18px;line-height:1.55}}
h1 {{font-size:clamp(2rem,6vw,3.8rem);line-height:1.05}} .sub {{color:gray;max-width:65ch}}
.metrics {{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:28px 0}}
.metric {{border:1px solid gray;border-radius:12px;padding:18px}} .metric strong {{display:block;font-size:1.8rem}}
table {{width:100%;border-collapse:collapse}} th,td {{text-align:left;border-bottom:1px solid gray;padding:10px}}
a {{color:inherit;text-underline-offset:3px}} footer {{margin-top:32px;border-top:1px solid gray;padding-top:16px}} code {{overflow-wrap:anywhere}}
</style></head><body>
<header><p>PUBLIC ENGINEERING PREVIEW · V9</p><h1>Research ideas.<br>Executable evidence.</h1>
<p class="sub">Independent educational labs in scientific computing, machine learning, MCP, graph retrieval, data engineering and security.</p>
<p><a href="{BASE}">Source repository</a> · <a href="{BASE}/actions">Live CI</a> · <a href="{BASE}/tree/main/reports">Raw reports</a></p></header>
<section class="metrics" aria-label="Measured results">
<div class="metric">Labs<strong>{len(tests["labs"])}</strong></div>
<div class="metric">Tests run<strong>{tests["total_tests"]}</strong></div>
<div class="metric">Combined coverage<strong>{coverage["percent_covered"]:.2f}%</strong></div>
<div class="metric">Configured gates<strong>{status}</strong></div></section>
<h2>Independent demonstrations</h2><table><thead><tr><th>Lab</th><th>Result</th><th>Tests</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Installable MCP audit preview</h2><p>Version {html.escape(package["version"])}. Wheel built and tested in a fresh Windows virtual environment, outside the source checkout.</p>
<p><code>engineering-mcp-audit --expect add --probe-fixture --include-contract &gt; baseline.json</code></p><p><code>engineering-mcp-audit --baseline baseline.json</code></p>
<p><a href="{BASE}/blob/main/reports/v9-package.json">Package checks and hashes</a> · <a href="{BASE}/releases">Release history</a></p>
<h2>Scope and limitations</h2><p>These are pre-alpha educational demonstrations, not production-ready or a security certification. Bandit retained {len(bandit)} raw findings. Coverage excludes tests and does not claim coverage of child process execution. The static numbers are from the checked-in V9 reports; live CI is linked separately. MCP Validation Toolkit is MIT-licensed starting with version 0.4.1; the other labs are outside that grant. <a href="{BASE}/blob/main/LICENSE-SCOPE.md">Licensing scope</a>. Historical V9 measurements are retained; no adoption claim is made.</p>
<footer><a href="{BASE}/blob/main/MAINTAINERS.md">Maintenance</a> · <a href="{BASE}/blob/main/ROADMAP.md">Roadmap</a> · <a href="{BASE}/issues">Feedback</a> · <a href="{BASE}/blob/main/SECURITY.md">Security</a></footer>
</body></html>"""
    out = ROOT / "docs"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
