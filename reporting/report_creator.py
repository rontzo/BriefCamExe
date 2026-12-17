"""Creates the HTML test report from a RunSummary (see report_data_collector.py)."""
import html

from reporting.report_data_collector import STATUS_ORDER, log_file_name


def write_report(summary, folder):
    """Write <folder>/report.html."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "report.html").write_text(render_report(summary), encoding="utf-8")


def render_report(summary) -> str:
    icon = "&#10003;" if summary.success else "&#10007;"
    cards = "\n".join(
        f'<div class="card {s.lower()}"><div class="n">{summary.counts[s]}</div><div class="l">{s.title()}</div></div>'
        for s in STATUS_ORDER
    )
    rows = "\n".join(_row(i, r) for i, r in enumerate(summary.runs, 1))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test Report - {summary.overall}</title>
<style>
  :root {{ --bg:#f5f7fa; --panel:#fff; --fg:#1b1f24; --muted:#5b6571; --line:#d8dde3;
          --ok:#15803d; --ok-bg:#dcfce7; --bad:#b91c1c; --bad-bg:#fee2e2; --warn:#a16207; --warn-bg:#fef3c7; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#0f1214; --panel:#171b1f; --fg:#e8ecf0; --muted:#9aa5b1; --line:#2d333b;
          --ok:#4ade80; --ok-bg:#12301f; --bad:#f87171; --bad-bg:#3a1618; --warn:#facc15; --warn-bg:#33290b; }} }}
  body {{ margin:0; padding:28px 20px; background:var(--bg); color:var(--fg); font:14px/1.5 system-ui,Segoe UI,sans-serif; }}
  main {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:22px; margin:0 0 16px; }}
  .banner {{ display:flex; align-items:center; gap:16px; padding:16px 20px; border-radius:10px; margin-bottom:16px;
            background:var(--panel); border:1px solid var(--line); border-left:5px solid var(--accent); box-shadow:0 1px 2px rgba(0,0,0,.05); }}
  .banner.passed {{ --accent:var(--ok); }} .banner.failed {{ --accent:var(--bad); }}
  .banner .icon {{ flex:none; width:36px; height:36px; border-radius:50%; display:flex; align-items:center; justify-content:center;
                  background:var(--accent); color:var(--panel); font-size:20px; font-weight:700; }}
  .banner .label {{ color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.08em; }}
  .banner .status {{ font-size:20px; font-weight:700; color:var(--accent); letter-spacing:.04em; line-height:1.2; }}
  .banner .detail {{ margin-left:auto; color:var(--muted); font-size:14px; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:12px; margin-bottom:16px; }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px 16px; border-left:4px solid var(--line); }}
  .card .n {{ font-size:26px; font-weight:700; line-height:1.1; }} .card .l {{ color:var(--muted); }}
  .card.passed {{ border-left-color:var(--ok); }} .card.failed, .card.error {{ border-left-color:var(--bad); }} .card.skipped {{ border-left-color:var(--warn); }}
  .timing {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:12px; background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:14px 18px; }}
  .timing .l {{ color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.05em; }} .timing .v {{ font-weight:600; font-variant-numeric:tabular-nums; }}
  .chip {{ display:inline-block; padding:1px 10px; border-radius:999px; font-weight:600; font-size:12px; }}
  .chip.passed {{ color:var(--ok); background:var(--ok-bg); }}
  .chip.failed, .chip.error {{ color:var(--bad); background:var(--bad-bg); }}
  .chip.skipped {{ color:var(--warn); background:var(--warn-bg); }}
  table {{ width:100%; border-collapse:collapse; margin-top:18px; background:var(--panel); border:1px solid var(--line); border-radius:8px; }}
  th, td {{ text-align:left; padding:8px 12px; border-bottom:1px solid var(--line); vertical-align:top; }}
  th {{ color:var(--muted); font-weight:600; }} td.num {{ text-align:right; white-space:nowrap; }}
  code {{ font-family:ui-monospace,Consolas,monospace; font-size:12.5px; }} .msg {{ color:var(--muted); font-size:12.5px; }}
  a {{ color:inherit; }}
</style></head><body><main>
<h1>Test Report</h1>
<div class="banner {summary.status_class}"><div class="icon">{icon}</div><div class="status">Status-{summary.overall}</div><div class="detail">{summary.detail}</div></div>
<div class="cards">
{cards}
</div>
<div class="timing">
  <div><div class="l">Started</div><div class="v">{summary.started:%d/%m/%Y %H:%M:%S}</div></div>
  <div><div class="l">Finished</div><div class="v">{summary.finished:%d/%m/%Y %H:%M:%S}</div></div>
  <div><div class="l">Duration</div><div class="v">{summary.duration_text}</div></div>
</div>
<table>
<thead><tr><th>#</th><th>Test</th><th>Status</th><th>Type</th><th class="num">Time</th><th>Log</th></tr></thead>
<tbody>
{rows}
</tbody></table>
</main></body></html>"""


def _row(index, run):
    message = f'<div class="msg">{html.escape(run.message)}</div>' if run.message else ""
    log_link = f'<a href="../logs/{log_file_name(run.name)}">log</a>'
    return (
        f"<tr><td>{index}</td>"
        f"<td><code>{html.escape(run.nodeid)}</code>{message}</td>"
        f'<td><span class="chip {run.status.lower()}">{run.status}</span></td>'
        f"<td>{html.escape(', '.join(run.markers))}</td>"
        f'<td class="num">{run.duration:.2f}s</td><td>{log_link}</td></tr>'
    )
