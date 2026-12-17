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

## CI pipeline (GitHub Actions)

`.github/workflows/ci.yml` runs **only when started by hand**: Actions > CI/CD Pipeline > Run workflow, with the parameters below.
(GitHub lists a manual workflow only when the file is on the default branch.)

| Stage | What it does | Fails when |
|---|---|---|
| 1. Validate | Checks the parameters; installs dependencies; ruff lint; `pytest --collect-only --strict-markers`; hadolint; compose config | A parameter is invalid, code does not import/lint, Dockerfile has errors |
| 2. Build | Builds `docker/Dockerfile` with layer cache; tags it; hands the image to the next jobs as a temporary artifact | The image does not build |
| 3. Run tests | Runs the image (as the runner user), writes JUnit XML | The suite could not run: pytest exit 2-5, Docker error, timeout. Failed **tests** (exit 1) are left to the gate |
| 4. Quality gate | `ci/quality_gate.py` checks the JUnit results against the thresholds | A threshold is broken (exit 1) or there are no results (exit 2) |
| 5. Publish | Uploads `output/` (HTML report, JUnit, logs, screenshots, failure artifacts) and `run-info/` (console log, `build-info.json`), **also after failures, timeouts and cancellation** | – |
| 6. Clean up | Removes the container, images, secret env file (in each job) and the temporary image artifact; writes a stage summary. Runs **always**, including on failure and cancellation | – |

**Parameters.** Manual run inputs override repository variables (Settings > Secrets and variables > Actions > Variables),
which override the defaults. A variable is used when its input is left empty; `GATE_MAX_SKIPPED` has no input, so it is set by variable only.

| Input / variable | Default | Meaning |
|---|---|---|
| `test_markers` / `TEST_MARKERS` | all tests | pytest `-m` expression, e.g. `api`, `api and not negative` |
| `pytest_args` / `PYTEST_EXTRA_ARGS` | – | Extra pytest arguments, e.g. `-k status --maxfail=3` |
| `base_url` / `BASE_URL`, `log_level` / `LOG_LEVEL` | code defaults | Passed to the tests |
| `min_pass_rate` / `GATE_MIN_PASS_RATE` | `100` | % of executed (non-skipped) tests that must pass |
| `max_failures` / `GATE_MAX_FAILURES` | `0` | Max failed + errored tests (`-1` = no limit) |
| `GATE_MAX_SKIPPED` (variable only) | `-1` | Max skipped tests (`-1` = no limit) |
| `min_tests` / `GATE_MIN_TESTS` | `1` | Min executed tests, so an empty selection cannot pass |
| `test_timeout_minutes` / `TEST_TIMEOUT_MINUTES` | `30` | Abort the test run after this long |
| `artifact_retention_days` / `ARTIFACT_RETENTION_DAYS` | `14` | How long reports are kept |

The gate can also be run locally: `GATE_MIN_PASS_RATE=90 python ci/quality_gate.py output/report/junit.xml`.

**Traceability.** The image is tagged `<commit SHA>`, `sha-<short>`, `run-<number>-<attempt>` and the branch name,
and carries the commit, source repository and run URL as OCI labels; the test job refuses an image whose label does not
match the commit. The results artifact is named `test-results-run<number>.<attempt>-<SHA>` and its `run-info/build-info.json`
records commit, ref, run URL, image and ID, parameters and the pytest exit code.

**Credentials.** The workflow token is read-only by default; only the cleanup job gets `actions: write`
(to delete the temporary image artifact). Checkouts do not keep the token. Parameters reach scripts through environment variables, never
pasted into them, so they cannot inject commands. Test secrets, if the site under test ever needs any, go in a repository
secret `TEST_ENV` (dotenv lines like `docker/.env.example`): it is written to a file only the runner user can read, passed
with `--env-file`, never printed, and deleted afterwards.

## Structure

- `components/rick_and_morty/config.py` - `Settings` (all configurable parameters, defaults and env variables)
- `components/rick_and_morty/models.py` - `Character`, `Episode`
- `components/rick_and_morty/api_helper.py` - API communication only (`RickAndMortyClientAPI`, `ApiError`)
- `components/rick_and_morty/logic.py` - business logic (select episode/characters, save introductions, compare locations)
- `reporting/` - the HTML test report
- `tests/api/` - API tests; `tests/webui/` - Selenium tests (page objects in `pages/`, settings in `config/`)
- `.github/workflows/ci.yml` - the CI pipeline; `ci/quality_gate.py` - its quality gate
- `docker/` - all Docker files: `Dockerfile`, `Dockerfile.dockerignore`, `docker-compose.yml`, `.env.example`, and `docker-explained.html` (what was done and what Docker is)
