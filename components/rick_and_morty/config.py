"""Configurable parameters. Change the defaults here, or pass other values to MainSettings(...).

Every parameter can also be set by an environment variable (listed next to it, for example TIMEOUT=20).
Precedence: environment variable > argument passed to MainSettings(...) > default below.
An unset or empty variable is ignored. This is how the Docker image is configured.
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def env_str(name, value):
    """The environment variable `name` if it is set and not empty, else `value`."""
    raw = os.environ.get(name, "").strip()
    return raw if raw else value


def env_int(name, value):
    return int(env_str(name, value))


def env_float(name, value):
    return float(env_str(name, value))


def env_bool(name, value):
    raw = env_str(name, None)
    if raw is None:
        return value
    if raw.lower() in ("1", "true", "yes", "on"):
        return True
    if raw.lower() in ("0", "false", "no", "off"):
        return False
    raise ValueError(f"Environment variable {name}={raw!r} is not a boolean (use true/false)")


def env_path(name, value):
    raw = env_str(name, value)
    return Path(raw) if raw else None


class MainSettings:
    def __init__(
        self,
        base_url="https://rickandmortyapi.com",  # [BASE_URL] site root, shared by the API and web UI tests
        api_path="/api",            # [API_PATH] added to base_url to get the REST API root
        episodes_path="/episode",   # added to api_url to get the episodes
        characters_path="/character",  # added to api_url to get the characters
        timeout=10,                 # [TIMEOUT] seconds, for every request
        retries=3,                  # [RETRIES] retries on connection errors and 429/5xx
        backoff_factor=0.5,         # [BACKOFF_FACTOR] wait grows: 0.5s, 1s, 2s ...
        retry_status_codes=(429, 500, 502, 503, 504),  # HTTP codes that trigger a retry
        min_characters=30,          # [MIN_CHARACTERS] episode must have at least this many characters
        characters_count=2,         # [CHARACTERS_COUNT] how many distinct characters to select
        chars_intro_file="characters_introduction.txt",  # [OUTPUT_FILE] name inside output_dir
        log_level="INFO",           # [LOG_LEVEL] console level (log files always get DEBUG)
        log_format="%(asctime)s %(levelname)-7s %(message)s",
        log_date_format="%d/%m/%Y %H:%M:%S",
        output_dir=PROJECT_ROOT / "output",  # [OUTPUT_DIR] everything the tests produce
        logs_dir=None,              # [LOGS_DIR] test log files; default: <output_dir>/logs
        report_dir=None,            # [REPORT_DIR] test run report; default: <output_dir>/report
    ):
        self.base_url = env_str("BASE_URL", base_url)
        self.api_path = env_str("API_PATH", api_path)
        self.episodes_path = episodes_path
        self.characters_path = characters_path
        self.timeout = env_float("TIMEOUT", timeout)
        self.retries = env_int("RETRIES", retries)
        self.backoff_factor = env_float("BACKOFF_FACTOR", backoff_factor)
        self.retry_status_codes = retry_status_codes
        self.min_characters = env_int("MIN_CHARACTERS", min_characters)
        self.characters_count = env_int("CHARACTERS_COUNT", characters_count)
        self.log_level = env_str("LOG_LEVEL", log_level).upper()
        self.log_format = log_format
        self.log_date_format = log_date_format
        self.output_dir = env_path("OUTPUT_DIR", output_dir)
        self.chars_intro_file = self.output_dir / env_str("OUTPUT_FILE", chars_intro_file)  # absolute OUTPUT_FILE wins
        self.logs_dir = env_path("LOGS_DIR", logs_dir) or self.output_dir / "logs"
        self.report_dir = env_path("REPORT_DIR", report_dir) or self.output_dir / "report"

    @property
    def api_url(self):
        return self.base_url.rstrip("/") + self.api_path

    def character_url(self, character_id):
        return f"{self.api_url}{self.characters_path}/{character_id}"
