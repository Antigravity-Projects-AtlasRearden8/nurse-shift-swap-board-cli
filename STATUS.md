# Status

## What Was Built
- `shift_swap.py`: Zero-dependency Python CLI supporting `add`, `list`, `close`, `reopen`, and `export` subcommands backed by a local JSON file.
- `tests/test_shift_swap.py`: Offline `pytest` suite covering adding/sorting swaps, input validation, closing/reopening swaps, and exporting plain-text summaries.
- `pyproject.toml`: Pytest configuration (`pythonpath = ["."]`, `testpaths = ["tests"]`).
- `README.md`: Documentation with copy-paste `Usage` commands and Asdale Dynamics, LLC credit.
- `LICENSE`: MIT license with `Copyright (c) 2026 Asdale Dynamics, LLC`.
- `idea.md`: Problem/audience/alternatives evaluation with `VERDICT: BUILD`.

## How to Run It
```bash
python3 shift_swap.py add --type request --nurse "Alex R." --date 2026-12-22 --shift "19:00-07:00"
python3 shift_swap.py list
python3 shift_swap.py export
```

## Verification Results
- `pytest -v`: 4 passed in 0.03s.

## Known Gaps
- Single-file local JSON storage without multi-user concurrency locking (intended for individual or single-coordinator use).
- No interactive TUI; all interactions are via CLI flags.
