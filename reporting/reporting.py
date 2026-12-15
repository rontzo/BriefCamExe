"""Test run report: every test that ran, with its status, written to <report_dir>/report.html."""
import html
import re
from datetime import datetime

STATUS_ORDER = ["PASSED", "FAILED", "ERROR", "SKIPPED"]


def log_file_name(test_name: str) -> str:
    """File name of a test's log, for example test_status_is_a_valid_value.log (also used for the report link)."""
    return re.sub(r"[^\w.-]+", "_", test_name) + ".log"


class RunResult:
    """What happened to one test, merged from its setup / call / teardown reports."""

    def __init__(self, report):
        self.nodeid = report.nodeid
        self.name = report.nodeid.split("::")[-1]
        self.markers = sorted(k for k in report.keywords if k in ("api", "webui", "positive", "negative"))
        self.status = "PASSED"
        self.duration = 0.0
        self.message = ""

    def add(self, report):
        self.duration += report.duration
        if report.when == "call":
            status = report.outcome.upper()
        elif report.outcome == "failed":
            status = "ERROR"  # setup or teardown failed
        elif report.outcome == "skipped":
            status = "SKIPPED"
        else:
            return
        # a failure is never overwritten by a later pass
        if self.status == "PASSED" or status in ("FAILED", "ERROR"):
            self.status = status
            if report.outcome != "passed":
                self.message = _short_message(report)


def _short_message(report):
    crash = getattr(report.longrepr, "reprcrash", None)
    if crash is not None:
        return crash.message
    return str(report.longrepr)[:500]


class ReportPlugin:
    """pytest plugin: collects results while tests run and writes the HTML report at the end."""

    def __init__(self, settings):
        self.settings = settings
        self.runs = {}
        self.started = datetime.now()

    def pytest_runtest_logreport(self, report):
        run = self.runs.get(report.nodeid) or self.runs.setdefault(report.nodeid, RunResult(report))
        run.add(report)

    def pytest_sessionfinish(self, session):
        if not self.runs:
            return
        folder = self.settings.report_dir
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "report.html").write_text(self.render(), encoding="utf-8")

    def render(self) -> str:
        runs = list(self.runs.values())
        counts = {s: sum(r.status == s for r in runs) for s in STATUS_ORDER}
        total_time = sum(r.duration for r in runs)
        summary = " ".join(f'<span class="chip {s.lower()}">{s} {counts[s]}</span>' for s in STATUS_ORDER)
        rows = "\n".join(self._row(i, r) for i, r in enumerate(runs, 1))
        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test report</title>
<style>
  :root {{ --bg:#fff; --fg:#1b1f24; --muted:#5b6571; --line:#d8dde3; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#14171b; --fg:#e8ecf0; --muted:#9aa5b1; --line:#2d333b; }} }}
  body {{ margin:0; padding:28px 20px; background:var(--bg); color:var(--fg); font:14px/1.5 system-ui,Segoe UI,sans-serif; }}
  main {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:24px; margin:0 0 4px; }} .meta {{ color:var(--muted); margin-bottom:16px; }}
  .chip {{ display:inline-block; padding:2px 10px; border-radius:999px; font-weight:600; border:1.5px solid; margin-right:4px; }}
  .passed {{ color:#15803d; background:rgba(34,197,94,.15); border-color:#15803d; }}
  .failed, .error {{ color:#b91c1c; background:rgba(239,68,68,.15); border-color:#b91c1c; }}
  .skipped {{ color:#a16207; background:rgba(234,179,8,.18); border-color:#a16207; }}
  table {{ width:100%; border-collapse:collapse; margin-top:18px; }}
  th, td {{ text-align:left; padding:7px 10px; border-bottom:1px solid var(--line); vertical-align:top; }}
  th {{ color:var(--muted); font-weight:600; }} td.num {{ text-align:right; white-space:nowrap; }}
  code {{ font-family:ui-monospace,Consolas,monospace; font-size:12.5px; }} .msg {{ color:var(--muted); font-size:12.5px; }}
  a {{ color:inherit; }}
</style></head><body><main>
<h1>Test report</h1>
<div class="meta">Run at {self.started:%Y-%m-%d %H:%M:%S} &middot; {len(runs)} tests &middot; {total_time:.1f}s</div>
<div>{summary}</div>
<table>
<thead><tr><th>#</th><th>Test</th><th>Status</th><th>Type</th><th class="num">Time</th><th>Log</th></tr></thead>
<tbody>
{rows}
</tbody></table>
</main></body></html>"""

    def _row(self, index, run):
        message = f'<div class="msg">{html.escape(run.message)}</div>' if run.message else ""
        log_link = f'<a href="../logs/{log_file_name(run.name)}">log</a>'
        return (
            f"<tr><td>{index}</td>"
            f"<td><code>{html.escape(run.nodeid)}</code>{message}</td>"
            f'<td><span class="chip {run.status.lower()}">{run.status}</span></td>'
            f"<td>{html.escape(', '.join(run.markers))}</td>"
            f'<td class="num">{run.duration:.2f}s</td><td>{log_link}</td></tr>'
        )
