"""Configurable parameters. Change the defaults here, or pass other values to Settings(...)."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings:
    def __init__(
        self,
        base_url="https://rickandmortyapi.com",  # site root, shared by the API and web UI tests
        api_path="/api",            # added to base_url to get the REST API root
        episodes_path="/episode",   # added to api_url to get the episodes
        timeout=10,                 # seconds, for every request
        retries=3,                  # retries on connection errors and 429/5xx
        backoff_factor=0.5,         # wait grows: 0.5s, 1s, 2s ...
        retry_status_codes=(429, 500, 502, 503, 504),  # HTTP codes that trigger a retry
        min_characters=30,          # episode must have at least this many characters
        characters_count=2,         # how many distinct characters to select
        output_file="characters_introduction.txt",
        log_level="INFO",           # console level (log files always get DEBUG)
        log_format="%(asctime)s %(levelname)-7s %(message)s",
        log_date_format="%H:%M:%S",
        output_dir=PROJECT_ROOT / "output",  # everything the tests produce
        logs_dir=None,              # test log files; default: <output_dir>/logs
        report_dir=None,            # test run report; default: <output_dir>/report
    ):
        self.base_url = base_url
        self.api_path = api_path
        self.episodes_path = episodes_path
        self.timeout = timeout
        self.retries = retries
        self.backoff_factor = backoff_factor
        self.retry_status_codes = retry_status_codes
        self.min_characters = min_characters
        self.characters_count = characters_count
        self.output_file = output_file
        self.log_level = log_level
        self.log_format = log_format
        self.log_date_format = log_date_format
        self.output_dir = Path(output_dir)
        self.logs_dir = Path(logs_dir) if logs_dir else self.output_dir / "logs"
        self.report_dir = Path(report_dir) if report_dir else self.output_dir / "report"

    @property
    def api_url(self):
        return self.base_url.rstrip("/") + self.api_path
