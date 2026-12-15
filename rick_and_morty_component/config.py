"""Configurable parameters. Change the defaults here, or pass other values to Settings(...)."""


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
        log_level="INFO",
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

    @property
    def api_url(self):
        return self.base_url.rstrip("/") + self.api_path
