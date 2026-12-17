# BriefCamExe

Test automation for the public [Rick and Morty API](https://rickandmortyapi.com) and for its character images in the browser.
Written in Python with pytest, requests and Selenium. It runs on your machine, in Docker, or in a GitHub Actions pipeline.

The project has two test suites:

- **`tests/webui_tests`** – the **web UI test automation project**. It uses Python and Selenium and follows the
  **Page Object Model (POM)** design pattern.
- **`tests/api_tests`** – **API tests only**, against the same application (no browser).

---

## 1. Architecture overview

### Folder structure

```
BriefCamExe/
├── components/rick_and_morty/   The "client library" used by every test
│   ├── config.py                MainSettings: every setting, its default and its environment variable
│   ├── api_helper.py            RickAndMortyClientAPI: HTTP calls only (session, retries, timeouts, ApiError)
│   ├── models.py                Character and Episode data classes
│   ├── logic.py                 Business logic (pick episode/characters, save introductions, compare locations)
│   └── logger.py                One shared logger (console + one log file per test)
├── helpers/assertions.py        Generic assertions that also write each check to the log
├── reporting/                   Custom HTML report (pytest plugin)
│   ├── report_data_collector.py Collects results while tests run
│   └── report_creator.py        Writes output/report/report.html
├── tests/
│   ├── conftest.py              Shared fixtures (settings, API client), per-test logging, cleans output/
│   ├── api_tests/               API tests: positive, negative, compare locations
│   └── webui_tests/             Selenium tests, Page Object Model
│       ├── config/settings.py   WebUiSettings (headless, timeouts, Chrome paths, folders)
│       ├── pages/               Page objects: BasePage, ImagePage
│       ├── utils/               SeleniumDriver (the only module that imports Selenium), file names
│       ├── tests/               The test classes
│       └── conftest.py          Browser fixture, saves screenshot/HTML/URL when a test fails
├── infra/
│   ├── docker/                  Dockerfile and .env.example
│   ├── ci/quality_gate.py       Pass/fail decision for the CI pipeline (reads JUnit XML)
│   └── terraform/               Azure Container Instances definition for a temporary test environment
├── .github/workflows/ci_pipeline.yml   CI pipeline (GitHub Actions)
├── pytest.ini                   Test paths and markers
└── requirements.txt             Pinned Python packages
```

### How the layers work together

```
 Test  ──>  Page object (ImagePage)  ──>  SeleniumDriver  ──>  Selenium / Chrome        (web UI tests)
 Test  ──>  RickAndMortyClientAPI    ──>  requests        ──>  Rick and Morty REST API  (API tests and web UI test data)
              ▲
         MainSettings / WebUiSettings  (defaults, overridden by environment variables)
```

- **Tests** describe *what* is checked, in readable steps. They do not contain locators, URLs or HTTP code.
- **Page objects** (`pages/`) describe *how* to work with a page. Locators are kept inside the page class.
- **`SeleniumDriver`** wraps Selenium. Every action uses an explicit wait. A timeout becomes a clear error
  that says what was awaited and on which URL.
- **`RickAndMortyClientAPI`** is the only place that sends HTTP requests. It returns model objects (`Character`, `Episode`).
- **Settings** classes hold every value that can change (URL, timeouts, retries, folders).

### What the tests check

| Suite | Test | What it checks |
|---|---|---|
| API | `positive_api_test.py` | A random existing character: HTTP 200, correct ID, all fields present, correct types, valid status, valid image URL |
| API | `negative_api_test.py` | Character 999 does not exist: HTTP 404 and an empty character is returned |
| API | `compare_locations_api_test.py` | `compare_locations()` returns True for two characters in the same location and False otherwise |
| Web UI | `test_character_image.py` | Gets a random character's image URL from the API, opens it in Chrome, checks it is visible and fully loaded, saves a screenshot |

---

## 2. Setup and execution

### Option A – Run on your machine

Requirements: Python 3.12 and Google Chrome (only for the web UI test).

Open a command prompt (cmd) in the `tests` folder, then run:

```bash
pip install -r ../requirements.txt

python -m pytest                    # all tests
python -m pytest -m api             # only API tests
python -m pytest -m webui           # only the web UI (Selenium) test
python -m pytest -m negative        # other markers: positive, negative, compare_locations
```

If the plain `pytest` command is not recognized (common on Windows), use `python -m pytest` as shown above,
or add Python's `Scripts` folder to your PATH.

Selenium Manager downloads the right chromedriver automatically. Locally, Chrome opens in a visible window.
To hide it, set `HEADLESS=true`.

### Option B – Run in Docker

Requirements: Docker only (Docker Desktop must be running). The image already has Python, the packages, Chromium and chromedriver.

> **Run all commands from the project root.** `cd` into the repository folder first (e.g. `cd c:\Data\Repos\BriefCamExe`). The Dockerfile path and the build context `.` are relative, so the build fails with "cannot find the file specified" from any other folder.

```bash
# 1. Build the image (once, and again after code changes)
docker build -f infra/docker/Dockerfile -t briefcam-tests .

# 2. Run the tests (pick the line for your shell)
# PowerShell:
docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests
# cmd.exe (no "$" before %cd%):
docker run --rm --shm-size=1g -v "%cd%/output:/app/output" briefcam-tests
# bash / Linux / macOS:
docker run --rm --shm-size=1g -v "$(pwd)/output:/app/output" briefcam-tests

# Anything after the image name is passed to pytest, e.g. only the API tests (PowerShell shown)
docker run --rm --shm-size=1g -v "${PWD}/output:/app/output" briefcam-tests -m api
```

> These `docker run` commands are meant for running on a desktop machine (Docker Desktop on Windows/macOS, or Docker on a Linux desktop). They are the simple local form. The GitHub Actions pipeline (Option C) uses a different command with extra options for file ownership, secrets and reporting, so don't copy these into CI.

> `${PWD}` only works in PowerShell. In cmd.exe it is passed literally and Docker fails with "includes invalid characters for a local volume name".

- `--shm-size=1g` gives Chrome enough shared memory. Without it, Chrome can crash in Docker.
- `-v ...:/app/output` keeps the report, logs and screenshots on your machine.
- On Linux, add `--user "$(id -u):$(id -g)" -e HOME=/tmp` so the output files belong to you and not to root.

### Option C – Run in GitHub Actions

Open **Actions > CI/CD Pipeline > Run workflow** on GitHub. The pipeline runs only when you start it by hand.

| Stage | What it does |
|---|---|
| 1. Validate | Checks the input parameters, installs packages, lints the code (ruff), checks that the tests collect, and lints the Dockerfile (hadolint) |
| 2. Build | Builds the Docker image and tags it with the commit SHA |
| 3. Run tests | Runs the image and writes JUnit XML |
| 4. Quality gate | `infra/ci/quality_gate.py` fails the build if the pass rate is below the threshold |
| 5. Publish | Uploads the report, logs, screenshots and build info, even when an earlier stage failed |
| 6. Clean up | Removes containers, images, secret files and temporary artifacts, always |

Run parameters: `test_markers` (for example `api`), `log_level`, and `min_pass_rate` (default 100).

### Configuration

Every setting has a default in code and can be changed with an environment variable. No code change is needed.
Order of priority: **environment variable > value passed in code > default**.

| Variable | Default | Meaning |
|---|---|---|
| `BASE_URL` | `https://rickandmortyapi.com` | Site under test |
| `TIMEOUT` | `10` | Seconds per HTTP request |
| `RETRIES` | `1` in tests | Retries on connection errors and on HTTP 429/5xx |
| `LOG_LEVEL` | `INFO` | Console log level (log files always use DEBUG) |
| `HEADLESS` | `false` locally, `true` in Docker | Run Chrome without a window |
| `WAIT_TIMEOUT` | `15` | Seconds for each browser wait |
| `PAGE_LOAD_TIMEOUT` | `30` | Seconds for a page to load |
| `OUTPUT_DIR` | `output/` | Where reports, logs and screenshots go |

The full list is in [components/rick_and_morty/config.py](components/rick_and_morty/config.py),
[tests/webui_tests/config/settings.py](tests/webui_tests/config/settings.py) and
[infra/docker/.env.example](infra/docker/.env.example).
In Docker, pass variables with `-e NAME=value` or `--env-file infra/docker/.env`.

### Test results

The `output/` folder is emptied at the start of every run.

```
output/
├── report/report.html     Summary of all tests: status, duration, error message, link to each log
├── logs/<test>.log        One detailed DEBUG log per test (requests, responses, every check)
├── screenshots/           Screenshots from the web UI test (CHARACTER_NAME-ID-TIMESTAMP.png)
└── failures/              Only when a web UI test fails: screenshot, page HTML and URL
```

---

## 3. Technical decisions and trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| **Page Object Model** for the web UI tests | Tests stay short and readable. A change in the page is fixed in one place. | More classes and files than a single test script. |
| **`SeleniumDriver` wrapper** – the only module that imports Selenium | All waits, timeouts and error messages work the same everywhere. Easy to replace Selenium later. | One more layer to learn. Some Selenium features need a new wrapper method first. |
| **Explicit waits only** (no `sleep`, no implicit wait) | Tests are faster and more stable. A timeout says exactly what was awaited. | Each wait must be written on purpose. |
| **Separate API client layer** (`RickAndMortyClientAPI`) | API and web UI tests share the same client. HTTP details are kept out of the tests. | Tests depend on the client code being correct. |
| **Real public API, no mocks** | Tests check the real system end to end. | Tests need internet and depend on the external service and its data. |
| **Random characters** in positive and web UI tests | Covers more data over many runs. | A run cannot be repeated exactly. The chosen ID is written to the log to help debugging. |
| **A 404 returns an empty `Character`** instead of raising | Negative tests can check the result without `try/except`. | Callers must check the status code. They cannot rely on an exception. |
| **Custom HTML report and one log per test** | No extra plugins. The report links straight to each test's log. | More code to maintain than an existing plugin such as pytest-html or Allure. |
| **Settings from environment variables** | The same code runs locally, in Docker and in CI. | Settings are spread over environment variables, code defaults and `.env` files. |
| **Docker image with Chromium from Debian** | Chrome and chromedriver versions always match. Nothing is downloaded during the test run. | Chromium is not the exact Google Chrome build that users run. |
| **Pinned versions** (Python 3.12 base image, `requirements.txt`) | Every build behaves the same way. | Updates must be done by hand. |
| **Manual-only CI pipeline** | Full control over when the pipeline runs and with which parameters. | No automatic run on push or pull request. |
| **Quality gate based on pass rate** | The threshold can change per run without a code change. | With a rate below 100%, some failed tests can still pass the build. |

---

## 4. Known limitations

- **Internet is required.** All tests call the real Rick and Morty API. If the service is down, slow or rate limited, the tests fail.
- **Hard-coded test data.** The location test expects characters 1 and 2 to share a location and 1 and 3 not to.
  This is on purpose: if the test searched for random characters with the same and different locations,
  it would repeat the logic it is meant to check, so the comparison would prove nothing.
  The negative test expects ID 999 not to exist, because it needs a character that does not exist.
  If the API data changes, these tests break.
- **Chrome only.** The web UI test does not run on Firefox, Edge or Safari.
- **Small web UI coverage.** There is one web UI test. It opens an image file directly and does not test an interactive web page.
- **Some business logic has no tests.** `get_random_episode()`, `get_distinct_characters()` and `save_introductions()` in `logic.py` are not tested. There is also no script to run this logic from the command line.
- **No offline unit tests.** Every test calls the network.
- **No parallel runs.** Tests run one after another.
- **No Terraform knowledge.** I am not familiar with Terraform, but I provide a configuration file.

---

## 5. Incomplete tasks

- **Stage 7 – not completed.** I was not familiar with the technology this stage required, so I did not implement it.

---

## 6. Suggested future improvements

- **More browsers.** Run the web UI tests on Firefox and Edge too, locally or with Selenium Grid.
- **Parallel runs** with `pytest-xdist`, to make the suite faster as it grows.
- **More web UI coverage.** Add page objects and tests for the real Rick and Morty website pages, not only images.
- **Automatic CI triggers.** Run the API tests on every pull request and the full suite every night.
