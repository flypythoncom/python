"""Local checks for the standalone order-cleaning lesson."""

import csv
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PINS: dict[str, str] = {}
EXPENSE_SHA = ""
SAMPLE = "scenario/shop-export/transactions.csv"
COUNTS = ("rows_clean", "duplicates_removed", "missing_amount", "bad_dates")


def fixture():
    files = {}
    for name, digest in PINS.items():
        data = Path(name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Not the reviewed da-eda sample ({name}). Nothing sent.")
        files[name] = data
    return files


def summary(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        counts = {key: data[key] for key in COUNTS}
        if not all(type(v) is int and 0 <= v <= 999999 for v in counts.values()):
            return None
        total = data["total_revenue"]
        if (
            type(total) not in (int, float)
            or not math.isfinite(total)
            or abs(total) > 1e9
        ):
            return None
        return dict(counts, total_revenue=round(total, 2))
    except (ValueError, KeyError, TypeError, OverflowError):
        return None


def verify(files):
    # A fresh copy prevents a stale results.json from passing as this run.
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "courses/da-eda"
        for name, data in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        env = {
            k: os.environ[k]
            for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "LANG")
            if k in os.environ
        }
        check = subprocess.run(
            [sys.executable, "-B", "verify.py", "check", "--json"],
            cwd=root,
            env=env,
            capture_output=True,
            timeout=45,
            check=False,
        )
        result = json.loads(check.stdout)
        # Pending reflections may still give exit 1 after the starter suite passes.
        status = result["suite"]["status"]
        if result["course"] != "course-da-eda" or status not in (
            "passed",
            "failed",
            "blocked",
        ):
            raise ValueError("Unexpected course contract")
        metrics = summary(root / "scenario/shop-export/results.json")
        if status == "passed" and metrics is None:
            status = "error"
        return dict(
            status=status, metrics=metrics if status in ("failed", "passed") else None
        )


EXPENSES = Path("expenses/expenses.csv")


def expense_decisions():
    """Read only decisions for the pinned fictional sheet, in original row order."""
    try:
        data = EXPENSES.read_bytes()
        if EXPENSES.is_symlink() or hashlib.sha256(data).hexdigest() != EXPENSE_SHA:
            raise SystemExit("Wrong expense sample. Nothing sent.")
        ids = [row["claim_id"] for row in csv.DictReader(io.StringIO(data.decode()))]
        output = EXPENSES.with_name("decisions.csv")
        if output.is_symlink() or not output.is_file() or output.stat().st_size > 4096:
            raise ValueError()
        rows = csv.DictReader(
            io.StringIO(output.read_text(encoding="utf-8-sig")), strict=True
        )
        if rows.fieldnames != ["claim_id", "decision"]:
            raise ValueError()
        choices = {}
        for row in rows:
            key = row["claim_id"]
            if key not in ids or key in choices or None in row:
                raise ValueError()
            choices[key] = {"include": "I", "review": "R", "duplicate": "D"}[
                row["decision"]
            ]
        return "".join(choices[key] for key in ids)
    except (OSError, KeyError, ValueError, csv.Error):
        raise SystemExit(
            "Use the original expenses/expenses.csv and one decision per claim_id in "
            "expenses/decisions.csv (include, review, duplicate). Nothing sent."
        ) from None
