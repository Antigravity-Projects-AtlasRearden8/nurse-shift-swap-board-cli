"""Automated tests for the Nurse Shift-Swap Board CLI."""

from __future__ import annotations

from pathlib import Path
import pytest

import shift_swap


def test_add_and_list_sorted_by_date(tmp_path: Path) -> None:
    data_file = tmp_path / "swaps.json"

    shift_swap.add_swap(
        data_file,
        swap_type="request",
        nurse="Alex R.",
        date_str="2026-12-22",
        shift="19:00-07:00",
        unit="Med-Surg 4W",
        notes="Need Friday night covered",
    )
    shift_swap.add_swap(
        data_file,
        swap_type="offer",
        nurse="Jordan M.",
        date_str="2026-12-20",
        shift="07:00-19:00",
        unit="ICU",
    )

    items = shift_swap.list_swaps(data_file)
    assert len(items) == 2
    assert items[0]["date"] == "2026-12-20"
    assert items[0]["type"] == "offer"
    assert items[1]["date"] == "2026-12-22"
    assert items[1]["type"] == "request"


def test_validation_errors(tmp_path: Path) -> None:
    data_file = tmp_path / "swaps.json"

    with pytest.raises(ValueError, match="Invalid date"):
        shift_swap.add_swap(
            data_file,
            swap_type="offer",
            nurse="Sam T.",
            date_str="12-20-2026",
            shift="07:00-19:00",
        )

    with pytest.raises(ValueError, match="Invalid type"):
        shift_swap.add_swap(
            data_file,
            swap_type="trade",
            nurse="Sam T.",
            date_str="2026-12-20",
            shift="07:00-19:00",
        )


def test_close_and_reopen_swap(tmp_path: Path) -> None:
    data_file = tmp_path / "swaps.json"
    entry = shift_swap.add_swap(
        data_file,
        swap_type="request",
        nurse="Taylor K.",
        date_str="2026-12-21",
        shift="07:00-19:00",
    )

    assert len(shift_swap.list_swaps(data_file)) == 1

    closed = shift_swap.update_swap_status(
        data_file, swap_id=entry["id"], status="matched", matched_with="Casey L."
    )
    assert closed["status"] == "matched"
    assert closed["matched_with"] == "Casey L."
    assert len(shift_swap.list_swaps(data_file)) == 0
    assert len(shift_swap.list_swaps(data_file, include_all=True)) == 1

    reopened = shift_swap.update_swap_status(data_file, swap_id=entry["id"], status="open")
    assert reopened["status"] == "open"
    assert reopened["matched_with"] == ""
    assert len(shift_swap.list_swaps(data_file)) == 1


def test_export_summary_and_cli(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    data_file = tmp_path / "swaps.json"
    out_file = tmp_path / "summary.txt"

    rc = shift_swap.main(
        [
            "--file",
            str(data_file),
            "add",
            "--type",
            "offer",
            "--nurse",
            "Morgan P.",
            "--date",
            "2026-12-24",
            "--shift",
            "19:00-07:00",
            "--unit",
            "ED",
        ]
    )
    assert rc == 0
    captured = capsys.readouterr().out
    assert "Recorded: #1 | 2026-12-24 | OFFER" in captured

    rc = shift_swap.main(
        [
            "--file",
            str(data_file),
            "export",
            "--output",
            str(out_file),
        ]
    )
    assert rc == 0
    content = out_file.read_text(encoding="utf-8")
    assert "NURSE SHIFT-SWAP BOARD (OPEN)" in content
    assert "Date: 2026-12-24" in content
    assert "Morgan P." in content
    assert "19:00-07:00" in content
