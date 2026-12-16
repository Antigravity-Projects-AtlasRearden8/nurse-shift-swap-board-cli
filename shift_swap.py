#!/usr/bin/env python3
"""Nurse Shift-Swap Board CLI.

A local-first command-line tool for recording nurse shift-swap offers and
requests in a JSON file, listing open swaps by date, and exporting a
plain-text summary.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

DEFAULT_DATA_FILE = "swaps.json"
VALID_TYPES = ("offer", "request")
VALID_STATUSES = ("open", "matched")


def get_default_file() -> str:
    """Return the default JSON storage path from env or current directory."""
    return os.environ.get("SHIFT_SWAP_FILE", DEFAULT_DATA_FILE)


def validate_date(date_str: str) -> str:
    """Validate that date_str is in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            f"Invalid date '{date_str}'. Please use YYYY-MM-DD format (e.g. 2026-12-20)."
        ) from exc
    return date_str


def load_swaps(file_path: Path) -> list[dict[str, Any]]:
    """Load swap entries from a JSON file, returning an empty list if missing."""
    if not file_path.exists():
        return []
    raw = file_path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {file_path}, got {type(data).__name__}.")
    return data


def save_swaps(file_path: Path, swaps: list[dict[str, Any]]) -> None:
    """Save swap entries to a JSON file."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps(swaps, indent=2) + "\n", encoding="utf-8")


def next_swap_id(swaps: list[dict[str, Any]]) -> int:
    """Return the next sequential integer ID."""
    if not swaps:
        return 1
    return max(int(item.get("id", 0)) for item in swaps) + 1


def add_swap(
    file_path: Path,
    swap_type: str,
    nurse: str,
    date_str: str,
    shift: str,
    unit: str = "",
    notes: str = "",
) -> dict[str, Any]:
    """Record a new shift-swap offer or request."""
    if swap_type not in VALID_TYPES:
        raise ValueError(f"Invalid type '{swap_type}'. Must be 'offer' or 'request'.")
    validate_date(date_str)
    nurse_clean = nurse.strip()
    shift_clean = shift.strip()
    if not nurse_clean:
        raise ValueError("Nurse name cannot be empty.")
    if not shift_clean:
        raise ValueError("Shift time/label cannot be empty.")

    swaps = load_swaps(file_path)
    entry: dict[str, Any] = {
        "id": next_swap_id(swaps),
        "type": swap_type,
        "nurse": nurse_clean,
        "date": date_str,
        "shift": shift_clean,
        "unit": unit.strip(),
        "notes": notes.strip(),
        "status": "open",
        "matched_with": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    swaps.append(entry)
    save_swaps(file_path, swaps)
    return entry


def list_swaps(
    file_path: Path,
    include_all: bool = False,
    swap_type: str | None = None,
    date_filter: str | None = None,
) -> list[dict[str, Any]]:
    """Return swaps filtered and sorted by date, then ID."""
    if swap_type is not None and swap_type not in VALID_TYPES:
        raise ValueError(f"Invalid type '{swap_type}'. Must be 'offer' or 'request'.")
    if date_filter is not None:
        validate_date(date_filter)

    swaps = load_swaps(file_path)
    filtered = []
    for item in swaps:
        if not include_all and item.get("status", "open") != "open":
            continue
        if swap_type is not None and item.get("type") != swap_type:
            continue
        if date_filter is not None and item.get("date") != date_filter:
            continue
        filtered.append(item)

    filtered.sort(key=lambda x: (x.get("date", ""), int(x.get("id", 0))))
    return filtered


def update_swap_status(
    file_path: Path,
    swap_id: int,
    status: str,
    matched_with: str = "",
) -> dict[str, Any]:
    """Update the status of a swap entry by ID."""
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Must be 'open' or 'matched'.")
    swaps = load_swaps(file_path)
    for item in swaps:
        if int(item.get("id", -1)) == swap_id:
            item["status"] = status
            item["matched_with"] = matched_with.strip() if status == "matched" else ""
            save_swaps(file_path, swaps)
            return item
    raise KeyError(f"No swap found with ID {swap_id}.")


def format_swap_line(item: dict[str, Any]) -> str:
    """Format a single swap entry as a readable one-line string."""
    tag = "OFFER" if item.get("type") == "offer" else "REQUEST"
    unit_part = f" [{item['unit']}]" if item.get("unit") else ""
    notes_part = f" — {item['notes']}" if item.get("notes") else ""
    status_part = ""
    if item.get("status") == "matched":
        partner = f" with {item['matched_with']}" if item.get("matched_with") else ""
        status_part = f" (MATCHED{partner})"
    return (
        f"#{item['id']} | {item['date']} | {tag:<7} | "
        f"{item['shift']} | {item['nurse']}{unit_part}{notes_part}{status_part}"
    )


def export_summary(file_path: Path, include_all: bool = False) -> str:
    """Build a plain-text summary of swaps suitable for unit chat or email."""
    swaps = list_swaps(file_path, include_all=include_all)
    title = "NURSE SHIFT-SWAP BOARD (ALL)" if include_all else "NURSE SHIFT-SWAP BOARD (OPEN)"
    lines = [title, "=" * len(title)]

    if not swaps:
        lines.append("No swaps to display.")
        return "\n".join(lines)

    current_date = None
    for item in swaps:
        if item["date"] != current_date:
            current_date = item["date"]
            lines.append("")
            lines.append(f"Date: {current_date}")
            lines.append("-" * 20)
        tag = "OFFER" if item.get("type") == "offer" else "REQUEST"
        unit_part = f" ({item['unit']})" if item.get("unit") else ""
        notes_part = f" | Notes: {item['notes']}" if item.get("notes") else ""
        status_part = ""
        if item.get("status") == "matched":
            partner = f" with {item['matched_with']}" if item.get("matched_with") else ""
            status_part = f" [MATCHED{partner}]"
        lines.append(
            f"  - [{tag}] #{item['id']} {item['shift']} — {item['nurse']}"
            f"{unit_part}{notes_part}{status_part}"
        )

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="shift_swap",
        description="Record nurse shift-swap offers and requests, list open swaps by date, and export plain-text summaries.",
    )
    parser.add_argument(
        "-f",
        "--file",
        default=get_default_file(),
        help=f"Path to the local JSON swaps file (default: {DEFAULT_DATA_FILE}).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    add_p = subparsers.add_parser("add", help="Record a new shift-swap offer or request.")
    add_p.add_argument("--type", required=True, choices=VALID_TYPES, help="Swap type: offer or request.")
    add_p.add_argument("--nurse", required=True, help="Nurse name or initials.")
    add_p.add_argument("--date", required=True, help="Shift date in YYYY-MM-DD format.")
    add_p.add_argument("--shift", required=True, help="Shift hours or label (e.g. '19:00-07:00').")
    add_p.add_argument("--unit", default="", help="Optional hospital unit (e.g. 'Med-Surg 4W').")
    add_p.add_argument("--notes", default="", help="Optional notes (e.g. 'Can trade for Sunday day').")

    # list
    list_p = subparsers.add_parser("list", help="List swaps sorted by date.")
    list_p.add_argument("--all", action="store_true", help="Include matched/closed swaps.")
    list_p.add_argument("--type", choices=VALID_TYPES, default=None, help="Filter by offer or request.")
    list_p.add_argument("--date", default=None, help="Filter by date (YYYY-MM-DD).")

    # close
    close_p = subparsers.add_parser("close", help="Mark a swap as matched/closed.")
    close_p.add_argument("id", type=int, help="ID of the swap to close.")
    close_p.add_argument("--matched-with", default="", help="Optional name of the nurse who took/matched the swap.")

    # reopen
    reopen_p = subparsers.add_parser("reopen", help="Reopen a previously matched swap.")
    reopen_p.add_argument("id", type=int, help="ID of the swap to reopen.")

    # export
    export_p = subparsers.add_parser("export", help="Export a plain-text summary.")
    export_p.add_argument("--all", action="store_true", help="Include matched/closed swaps.")
    export_p.add_argument("-o", "--output", default="", help="Optional output file path.")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    file_path = Path(args.file)

    try:
        if args.command == "add":
            entry = add_swap(
                file_path=file_path,
                swap_type=args.type,
                nurse=args.nurse,
                date_str=args.date,
                shift=args.shift,
                unit=args.unit,
                notes=args.notes,
            )
            print(f"Recorded: {format_swap_line(entry)}")
            return 0

        if args.command == "list":
            items = list_swaps(
                file_path=file_path,
                include_all=args.all,
                swap_type=args.type,
                date_filter=args.date,
            )
            if not items:
                print("No matching swaps found.")
                return 0
            for item in items:
                print(format_swap_line(item))
            return 0

        if args.command == "close":
            entry = update_swap_status(
                file_path=file_path,
                swap_id=args.id,
                status="matched",
                matched_with=args.matched_with,
            )
            print(f"Closed: {format_swap_line(entry)}")
            return 0

        if args.command == "reopen":
            entry = update_swap_status(
                file_path=file_path,
                swap_id=args.id,
                status="open",
            )
            print(f"Reopened: {format_swap_line(entry)}")
            return 0

        if args.command == "export":
            summary = export_summary(file_path=file_path, include_all=args.all)
            if args.output:
                out_path = Path(args.output)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(summary + "\n", encoding="utf-8")
                print(f"Exported summary to {out_path}")
            else:
                print(summary)
            return 0

    except (ValueError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
