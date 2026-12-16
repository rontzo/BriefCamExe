# BriefCamExe

Rick and Morty API and web UI test automation (pytest, requests, Selenium).

## Run locally (without Docker)

    pip install -r requirements.txt
    pytest                 # all tests
    pytest -m api          # only API tests
    pytest -m webui        # only the browser test (needs Chrome installed)

Results go to `output/` (see [Output](#output)).

## Run with Docker

Requires Docker Desktop (Windows/macOS) or Docker Engine (Linux). Nothing else is needed on the
machine: Python, the packages, Chromium and chromedriver are all inside the image.

### 1. Build the image (once, and again after code changes)

    docker build -f docker/Dockerfile -t briefcam-tests .

### 2. Run the tests

PowerShell (Windows):

    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests

Command Prompt / cmd.exe (Windows) - `${PWD}` does not work here, use `%cd%`:

    docker run --rm --shm-size=1g -v "%cd%/output:/app/output" briefcam-tests

bash (Linux/macOS):

    docker run --rm --shm-size=1g -v "$(pwd)/output:/app/output" briefcam-tests

- `--rm` deletes the container when it finishes (the image stays).
- `--shm-size=1g` gives Chrome enough shared memory (Docker's default 64 MB makes it crash).
- `-v <host folder>:/app/output` keeps the report, logs and screenshots on your machine.

Anything after the image name is passed to pytest:

    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests -m api
    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests -m webui -v
    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests -k status_code

The container's exit code is pytest's (0 = all passed), so the command can gate a CI pipeline.

On Linux, add `--user "$(id -u):$(id -g)" -e HOME=/tmp` so the files in `output/` belong to you, not root.

### Or with Docker Compose

`docker/docker-compose.yml` holds the same options, so the commands are shorter (run from the project root):

    docker compose -f docker/docker-compose.yml build
    docker compose -f docker/docker-compose.yml run --rm tests             # all tests
    docker compose -f docker/docker-compose.yml run --rm tests -m api      # only API tests

## Configuration (environment variables)

Every setting can be changed by an environment variable, with no code change.
Precedence: **environment variable > argument in code > default**. An empty value is ignored.

| Variable | Default (in Docker) | Meaning |
|---|---|---|
| `BASE_URL` | `https://rickandmortyapi.com` | Site root for API and web UI tests |
| `API_PATH` | `/api` | Added to `BASE_URL` to get the API root |
| `TIMEOUT` | `10` | Seconds per HTTP request |
| `RETRIES` | `1` in tests (`3` otherwise) | Retries on connection errors and 429/5xx |
| `BACKOFF_FACTOR` | `0.1` in tests | Wait between retries grows from this |
| `MIN_CHARACTERS` | `30` | Episode must have at least this many characters |
| `CHARACTERS_COUNT` | `2` | How many characters to select |
| `LOG_LEVEL` | `INFO` | Console log level (log files always get DEBUG) |
| `HEADLESS` | `true` (`false` outside Docker) | Run Chrome without a window |
| `WAIT_TIMEOUT` | `15` | Seconds for each explicit browser wait |
| `PAGE_LOAD_TIMEOUT` | `30` | Seconds for a page to load |
| `WINDOW_SIZE` | `1920,1080` | Browser size when headless |
| `MAX_CHARACTER_ID` | `826` | Highest character id picked at random |
| `CHROME_BINARY` | `/usr/bin/chromium` | Browser executable (empty = auto-detect) |
| `CHROMEDRIVER_PATH` | `/usr/bin/chromedriver` | Driver executable (empty = Selenium Manager downloads it) |
| `CHROME_ARGS` | `--no-sandbox --disable-dev-shm-usage --disable-gpu` | Extra Chrome switches |
| `OUTPUT_DIR` | `/app/output` | Root of everything the tests write |
| `LOGS_DIR`, `REPORT_DIR`, `SCREENSHOTS_DIR`, `ARTIFACTS_DIR` | under `OUTPUT_DIR` | Override one sub-folder |
| `PYTEST_ADDOPTS` | – | Extra pytest arguments (read by pytest itself) |

Pass them one by one:

    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" -e TIMEOUT=20 -e LOG_LEVEL=DEBUG briefcam-tests

or from a file (copy `docker/.env.example` to `docker/.env` and edit; Compose reads `docker/.env` automatically):

    docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" --env-file docker/.env briefcam-tests

## Output

    output/
      report/report.html     every test with its status, time and link to its log
      logs/<test>.log        one DEBUG log per test
      screenshots/           screenshots taken by the web UI test
      failures/              on a failed web UI test: screenshot, page source and URL

## Reproducibility

- Base image fixed to `python:3.12-slim-bookworm`; Python packages pinned in `requirements.txt`.
- Chromium and chromedriver come from the same Debian package set, so their versions match and
  nothing is downloaded at test time.
- For a bit-for-bit identical base, pin the image by digest
  (`FROM python:3.12-slim-bookworm@sha256:...`, from `docker inspect --format '{{index .RepoDigests 0}}' python:3.12-slim-bookworm`).
- Same image + same environment variables = same run, on any machine.

## Structure

- `rick_and_morty_component/config.py` - `Settings` (all configurable parameters, defaults and env variables)
- `rick_and_morty_component/models.py` - `Character`, `Episode`
- `rick_and_morty_component/api_helper.py` - API communication only (`RickAndMortyClientAPI`, `ApiError`)
- `rick_and_morty_component/logic.py` - business logic (select episode/characters, save introductions, compare locations)
- `reporting/` - the HTML test report
- `tests/api/` - API tests; `tests/webui/` - Selenium tests (page objects in `pages/`, settings in `config/`)
- `docker/` - all Docker files: `Dockerfile`, `Dockerfile.dockerignore`, `docker-compose.yml`, `.env.example`, and `docker-explained.html` (what was done and what Docker is)
