# Nurse Shift-Swap Board CLI

A simple, local-first Python command-line tool for hospital nurses and unit coordinators to record shift-swap **offers** and **requests** in a local JSON file, list open swaps sorted by date, and export a clean plain-text summary for unit group chats or emails.

Built by **Asdale Dynamics, LLC**.

## Features

- **Zero external dependencies**: Uses only the Python 3 standard library.
- **Local-first storage**: Saves all entries in a local JSON file (`swaps.json` by default).
- **Date-sorted board**: Lists open offers and requests chronologically.
- **Match tracking**: Close swaps when matched (and reopen them if needed).
- **Plain-text export**: Generate a clean summary ready to paste into SMS, WhatsApp, or email.

## Usage

Run commands directly with `python3 shift_swap.py`:

```bash
# Record a shift-swap request
python3 shift_swap.py add --type request --nurse "Alex R." --date 2026-12-22 --shift "19:00-07:00" --unit "Med-Surg 4W" --notes "Can trade for Sunday day"

# Record a shift-swap offer
python3 shift_swap.py add --type offer --nurse "Jordan M." --date 2026-12-20 --shift "07:00-19:00" --unit "ICU"

# List all open swaps sorted by date
python3 shift_swap.py list

# Filter open swaps by type or date
python3 shift_swap.py list --type offer
python3 shift_swap.py list --date 2026-12-22

# Mark swap #1 as matched
python3 shift_swap.py close 1 --matched-with "Casey L."

# Reopen swap #1 if the match falls through
python3 shift_swap.py reopen 1

# Export a plain-text summary to the terminal or a file
python3 shift_swap.py export
python3 shift_swap.py export --output swap-summary.txt
```

You can also point to a custom JSON file with `--file path/to/my-swaps.json` or the `SHIFT_SWAP_FILE` environment variable.

## Running Tests

```bash
pytest -v
```

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE) for details.
