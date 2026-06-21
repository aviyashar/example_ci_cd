# example_ci_cd — A CI/CD playground for students

[![CI (beginner)](https://github.com/aviyashar/example_ci_cd/actions/workflows/ci-beginner.yml/badge.svg)](https://github.com/aviyashar/example_ci_cd/actions/workflows/ci-beginner.yml)
[![CI (intermediate)](https://github.com/aviyashar/example_ci_cd/actions/workflows/ci-intermediate.yml/badge.svg)](https://github.com/aviyashar/example_ci_cd/actions/workflows/ci-intermediate.yml)

A tiny Python project paired with two GitHub Actions workflows so students can
fork the repo, push commits, and watch real pipelines go green or red.

The application code is intentionally trivial — the lesson is the **CI**, not
the calculator.

## What's in here

```
.
├── src/
│   ├── calculator.py        # add, subtract, multiply, divide
│   └── string_utils.py      # reverse, is_palindrome, word_count
├── tests/
│   ├── test_calculator.py
│   └── test_string_utils.py
├── .flake8                  # lint config (max line length 100)
├── pyproject.toml           # pytest config (pythonpath = src)
├── requirements.txt         # pytest + flake8
└── .github/workflows/
    ├── ci-beginner.yml      # lesson 1
    └── ci-intermediate.yml  # lesson 2
```

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

flake8 src tests                   # should produce no output
pytest -v                          # should be all green
```

## Lesson 1 — `ci-beginner.yml`

The minimum viable pipeline. Read it top to bottom:

| Block                      | What it does                                                  |
| -------------------------- | ------------------------------------------------------------- |
| `on: push / pull_request`  | Run on every push to `main` and on every PR targeting `main`. |
| `runs-on: ubuntu-latest`   | The machine GitHub spins up for the job.                      |
| `actions/checkout@v4`      | Pulls your repo onto that machine.                            |
| `actions/setup-python@v5`  | Installs Python 3.11.                                         |
| `pip install -r ...`       | Installs your project dependencies.                           |
| `flake8 src tests`         | Style check — fails the build on any violation.               |
| `pytest -v`                | Runs the test suite — fails the build on any failing test.    |

This is the shape of essentially every CI workflow: **check out → set up
toolchain → install → check → test**.

## Lesson 2 — `ci-intermediate.yml`

Same pipeline, plus four production-grade techniques:

1. **Matrix builds.** A `strategy.matrix` of `{python-version} x {os}` expands
   into one job per combination — 4 Python versions × 2 operating systems =
   **8 parallel jobs** from one YAML block.
2. **`fail-fast: false`.** Without this, GitHub cancels the whole matrix as
   soon as one cell fails. Turning it off means students can see *every* cell
   that broke, not just the first.
3. **Dependency caching.** `setup-python` has a built-in `cache: pip` option
   that hashes `requirements.txt` and re-uses the pip download cache across
   runs. Cuts install time substantially on warm runs.
4. **Artifacts.** `pytest --junitxml=...` writes machine-readable results, and
   `actions/upload-artifact@v4` attaches them to the run so students can
   download and inspect them from the Actions UI.

## Suggested exercises

In rough order of difficulty:

1. **Break a test on purpose.** Change `add(2, 3) == 5` to `== 6` in
   `tests/test_calculator.py`. Push. Watch both workflows turn red. Revert.
2. **Break the lint on purpose.** Add `import os` at the top of
   `src/calculator.py` without using it. Push. Watch flake8 fail.
3. **Add a function + a test.** Implement `modulo(a, b)` in `calculator.py`
   and add a test for it. Push. CI should stay green.
4. **Force a version-specific failure.** Add `"3.8"` to the matrix in
   `ci-intermediate.yml`. Use a syntax that only works on 3.10+ (e.g. a
   `match` statement) somewhere in `src/`. Observe that only the 3.8 cells
   fail while the others stay green.
5. **Add an OS.** Add `windows-latest` to the matrix. Re-run. You now have
   12 parallel jobs.
6. **Use `workflow_dispatch`.** Open the Actions tab on GitHub, find the
   intermediate workflow, and trigger it manually with the "Run workflow"
   button.

## Where to look in the Actions UI

After pushing to GitHub:

- The **Actions** tab lists every run.
- Click a run to see each job; click a job to see each step.
- The intermediate workflow's run summary has an **Artifacts** section at the
  bottom — download `test-results-*` to see the raw JUnit XML.
