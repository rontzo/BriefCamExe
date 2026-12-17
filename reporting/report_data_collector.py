"""Collects the test run results and calculates the summary (counts, overall status, timing)."""
import re
from dataclasses import dataclass
from datetime import datetime

STATUS_ORDER = ["PASSED", "FAILED", "ERROR", "SKIPPED"]


def log_file_name(test_name: str) -> str:
    """File name of a test's log, for example test_status_is_a_valid_value.log (also used for the report link)."""
    return re.sub(r"[^\w.-]+", "_", test_name) + ".log"


def format_duration(seconds: float) -> str:
    minutes, secs = divmod(seconds, 60)
    hours, minutes = divmod(int(minutes), 60)
    if hours:
        return f"{hours}h {minutes}m {secs:.0f}s"
    if minutes:
        return f"{minutes}m {secs:.0f}s"
    return f"{secs:.1f}s"


class RunResult:
    """What happened to one test, merged from its setup / call / teardown reports."""

    def __init__(self, report):
        self.nodeid = report.nodeid
        self.name = report.nodeid.split("::")[-1]
        self.markers = sorted(k for k in report.keywords if k in ("api", "webui", "positive", "negative", "compare_locations"))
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


@dataclass
class RunSummary:
    """Everything the report shows, already calculated."""

    runs: list
    counts: dict
    started: datetime
    finished: datetime

    @property
    def total(self):
        return len(self.runs)

    @property
    def passed(self):
        return self.counts["PASSED"]

    @property
    def success(self):
        return self.passed == self.total

    @property
    def overall(self):
        return "SUCCESS" if self.success else "FAILED"

    @property
    def status_class(self):
        return "passed" if self.success else "failed"

    @property
    def pass_rate(self):
        return 100 * self.passed / self.total if self.total else 0

    @property
    def detail(self):
        return f"{self.passed} of {self.total} tests passed ({self.pass_rate:.0f}%)"

    @property
    def duration_text(self):
        return format_duration((self.finished - self.started).total_seconds())


class ReportPlugin:
    """pytest plugin: collects results while tests run and hands the summary to the HTML report writer."""

    def __init__(self, settings):
        self.settings = settings
        self.runs = {}
        self.started = datetime.now()
        self.finished = self.started

    def pytest_sessionstart(self, session):
        self.started = datetime.now()

    def pytest_runtest_logreport(self, report):
        run = self.runs.get(report.nodeid) or self.runs.setdefault(report.nodeid, RunResult(report))
        run.add(report)

    def pytest_sessionfinish(self, session):
        self.finished = datetime.now()
        if not self.runs:
            return
        from reporting.report_creator import write_report  # imported here: report_creator imports this module
        write_report(self.summary(), self.settings.report_dir)

    def summary(self) -> RunSummary:
        runs = list(self.runs.values())
        counts = {s: sum(r.status == s for r in runs) for s in STATUS_ORDER}
        return RunSummary(runs, counts, self.started, self.finished)
