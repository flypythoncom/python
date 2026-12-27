"""Local analysis checks. Both offline practice and the web connector use these functions."""

import csv
import datetime
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import suppress
from decimal import Decimal
from pathlib import Path

# Supplied from the validated teaching manifest by the caller.
PINS: dict[str, str] = {}
LESSONS = ("read", "clean", "audit", "charts", "report", "brief", "final")


def fixture(name):
    data = Path(name).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError("restore " + name)
    return data


def norm(cell):
    if isinstance(cell, datetime.datetime):
        return cell.date().isoformat()
    if isinstance(cell, datetime.date):
        return cell.isoformat()
    return "" if cell is None else str(cell)


def row(cells):
    values = list(map(norm, cells))
    if len(values) != 6:
        raise ValueError("six columns required")
    for col in (4, 5):
        with suppress(ArithmeticError):
            values[col] = str(Decimal(values[col]).normalize())
    return tuple(values)


def sheet(path, header):
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True)
    try:
        rows = book.active.values
        if tuple(next(rows)) != header:
            raise ValueError("preserve column names and order")
        return [row(r) for r in rows if any(c is not None for c in r)]
    finally:
        book.close()


def cents(value):
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount != int(amount):
        raise ValueError("invalid money")
    return int(amount)


def split(raw):
    kept, excluded = [], []
    for r in raw:
        try:
            datetime.date.fromisoformat(r[1])
            cents(r[4])
            valid = bool(r[2]) and r not in kept
        except (ValueError, ArithmeticError):
            valid = False
        (kept if valid else excluded).append(r)
    return kept, excluded


# Fixed codes and tips only. Keep row identities and cell data on this device.
PARTITION_HINTS = {
    "region": (
        "两张表已覆盖原始记录。检查每笔计入的收入能否归到四区之一，四区合计能对上吗？",
        "All source rows are present. Can each counted sale be assigned to one of the four regions? Check their sum.",
    ),
    "regionEdited": (
        "对比原表中地区为空的订单。填入新标签会改变原始记录。它能归到四区之一吗？",
        "Compare orders whose region was blank. A new label changes a source field. Can the sale be assigned to one of the four regions?",
    ),
    "sourceRows": (
        "两张明细合起来与原表不一致。按原始六列核对有无漏行、多行或改写。",
        "The combined sheets differ from the source. Compare all six fields for missing, extra or edited rows.",
    ),
    "classification": (
        "两张表已覆盖原始记录。请核对重复订单、日期和金额的处理规则，再检查分组。",
        "All source rows are present. Check how you classified duplicates, dates and amounts.",
    ),
}


def partition_issue(raw, actual, removed):
    """Explain a failed final split without disclosing a target count or row."""
    original = Counter(raw)
    combined = Counter(actual + removed)
    if original == combined:
        return "region" if any(not r[2] for r in actual) else "classification"
    missing = original - combined
    # Only attribute this to a filled-in blank if the other five fields and
    # every occurrence reconcile. Real loss or duplication gets a different hint.
    if missing and all(not r[2] for r in missing):

        def without_region(r):
            return r[:2] + r[3:]

        if Counter(map(without_region, raw)) == Counter(
            map(without_region, actual + removed)
        ):
            return "regionEdited"
    return "sourceRows"


def chart_files(folder, groups):
    from PIL import Image, ImageChops

    data = json.loads((folder / "chart-data.json").read_text(encoding="utf-8"))
    images = []
    for key, series in groups.items():
        if {k: cents(v) for k, v in data[key].items()} != series:
            raise ValueError("check source totals for " + key)
        blob = (folder / (key + ".png")).read_bytes()
        image = Image.open(io.BytesIO(blob))
        if image.format != "PNG" or image.width < 480 or image.height < 300:
            raise ValueError("PNG 480x300 minimum")
        rgb = image.convert("RGB")
        diff = ImageChops.difference(
            rgb, Image.new("RGB", rgb.size, rgb.getpixel((0, 0)))
        )
        if sum(diff.convert("L").histogram()[8:]) < rgb.width * rgb.height * 0.01:
            raise ValueError("empty image")
        images.append(blob)
    if images[0] == images[1]:
        raise ValueError("two different charts required")
    return images


def document(folder, figures, images, slides=False):
    if slides:
        from pptx import Presentation

        deck = Presentation(folder / "brief.pptx")
        pages = [
            " ".join(s.text for s in page.shapes if s.has_text_frame).strip()
            for page in deck.slides
        ]
        if len(pages) < 3 or not all(pages):
            raise ValueError("at least three slides with editable text")
        text = " ".join(pages)
        blobs = [
            s.image.blob for p in deck.slides for s in p.shapes if s.shape_type == 13
        ]
    else:
        from docx import Document

        doc = Document(folder / "report.docx")
        text = " ".join(p.text for p in doc.paragraphs)
        if len(text.strip()) < 60:
            raise ValueError("explain the finding and limitation")
        blobs = [
            part.blob
            for part in doc.part.related_parts.values()
            if part.content_type == "image/png"
        ]
    for number in figures:
        if not re.search(
            r"(?<![0-9.])" + re.escape(number) + r"(?![0-9]|\.[0-9])",
            text.replace(",", ""),
        ):
            raise ValueError("check figures in editable text")
    if not all(img in blobs for img in images):
        raise ValueError("embed both current PNGs without recompression")


def capstone(folder):
    # Execute only the pinned verifier bytes, isolated from learner modules.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "verify.py").write_bytes(fixture("verify.py"))
        (root / "out").mkdir()
        for name in ("results.json", "report.md"):
            (root / "out" / name).write_bytes((folder / name).read_bytes())
        result = subprocess.run(
            [sys.executable, "-I", "verify.py"],
            cwd=root,
            env={},
            capture_output=True,
            timeout=12,
        )
        if result.returncode:
            raise ValueError("review capstone fields, revenue and report sections")


def check(lesson):
    final = lesson == "final"
    folder = Path("final" if final else "out")
    gate = "source"
    try:
        source = fixture("orders.csv" if final else "transactions.csv")
        reader = csv.reader(io.StringIO(source.decode()))
        header = tuple(next(reader))
        raw = list(map(row, reader))
        gate = "sheet"
        if sheet(folder / "orders.xlsx", header) != raw:
            raise ValueError("keep all original rows in order")
        if lesson == "read":
            return dict(rows=len(raw), columns=len(header))
        gate = "partition"
        kept, excluded = split(raw)
        actual = sheet(folder / "clean.xlsx", header)
        removed = sheet(folder / "exceptions.xlsx", header)
        if Counter(actual) != Counter(kept) or Counter(removed) != Counter(excluded):
            totals = dict(kept=len(actual), excluded=len(removed))
            if final:
                issue = partition_issue(raw, actual, removed)
                print(*PARTITION_HINTS[issue], sep=" / ", file=sys.stderr)
                return {**totals, "issue": issue}
            print(
                f"Local: {len(actual)} kept, {len(removed)} excluded. Check row identities.",
                file=sys.stderr,
            )
            return totals
        groups = {"regions": Counter(), "trend": Counter()}
        categories = Counter()
        for r in kept:
            groups["regions"][r[2]] += cents(r[4])
            groups["trend"][r[1][:7]] += cents(r[4])
            categories[r[3]] += cents(r[4])
        total = sum(categories.values())
        summary = dict(kept=len(kept), excluded=len(excluded), cents=total)
        if lesson == "clean":
            return summary
        if not final:
            gate = "audit"
            audit = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
            peak = max(kept, key=lambda r: cents(r[4]))
            extra = sum(cents(r[4]) for r in excluded if r in kept)
            if (
                audit["order_id"] != peak[0]
                or cents(audit["amount"]) != cents(peak[4])
                or audit["decision"] != "keep_review"
                or cents(audit["duplicate_excess"]) != extra
            ):
                raise ValueError(
                    "check largest order, disposition and duplicate impact"
                )
            if lesson == "audit":
                return dict(peak=cents(peak[4]), extra=extra)
        gate = "charts"
        images = chart_files(folder, groups)
        if lesson == "charts":
            return dict(
                regions=len(groups["regions"]), months=len(groups["trend"]), cents=total
            )
        figures = [str(len(kept)), f"{total / 100:.2f}"]
        gate = "report"
        document(folder, figures, images)
        if lesson == "report":
            return dict(kept=len(kept), cents=total)
        gate = "brief"
        document(folder, figures, images, slides=True)
        if not final:
            return dict(charts=len(images), cents=total)
        gate = "capstone"
        capstone(folder)
        return summary
    except ImportError as exc:
        raise SystemExit(
            "Use a venv with openpyxl, pillow, python-docx and python-pptx."
        ) from exc
    except Exception as exc:
        print("Local check:", gate, type(exc).__name__, str(exc)[:140], file=sys.stderr)
        return gate


# The local helper validates workbook structure and supporting files. Server
# checks the independent decision strings and figures, not an agent verdict.
CASE_KEYS = {
    "read": "staff day1 day2 hours",
    "clean": "included review duplicate known_cents",
    "audit": "payable held repeated",
    "charts": "leads deals rate best",
    "report": "north south gap",
    "brief": "red blue reopenRed reopenBlue",
    "final": "paid refunded net review duplicate",
}
STATUS = {"include": "I", "extra": "E", "review": "R", "duplicate": "D", "refund": "F"}


def case_chart(folder, book, rows, codes, lesson):
    from PIL import Image, ImageChops

    points = list(book["series"].values)
    actual = [(str(month), Decimal(str(v))) for month, v in points]
    groups = {}
    if lesson == "charts":
        for month, _, leads, deals in rows:
            a, b = groups.get(month, (0, 0))
            groups[month] = a + int(leads), b + int(deals)
        expected = [
            (k, round(Decimal(b) * 100 / a, 2)) for k, (a, b) in sorted(groups.items())
        ]
    else:
        for line, code in zip(rows, codes, strict=True):
            if code in "IF":
                month = line[2]
                groups[month] = groups.get(month, 0) + Decimal(line[4]) * (
                    1 if code == "I" else -1
                )
        expected = sorted(groups.items())
    if actual != expected:
        raise ValueError("Check month order and monthly values")
    blob = (folder / "trend.png").read_bytes()
    image = Image.open(io.BytesIO(blob))
    rgb = image.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, rgb.getpixel((0, 0))))
    if (
        image.format != "PNG"
        or image.width < 480
        or image.height < 300
        or sum(diff.convert("L").histogram()[8:]) < rgb.width * rgb.height * 0.01
    ):
        raise ValueError("Check the monthly chart")
    return [blob]


def work_case(lesson):
    import openpyxl

    gate = "caseSource"
    try:
        file = "expenses.csv" if lesson == "clean" else f"cases/{lesson}.csv"
        source = csv.reader(io.StringIO(fixture(file).decode("utf-8-sig")))
        header = next(source)
        rows = list(source)
        folder = Path("work") / lesson
        gate = "caseRows"
        book = openpyxl.load_workbook(folder / "handoff.xlsx", data_only=True)
        detail = iter(book["detail"].values)
        classify = lesson in ("read", "clean", "audit", "final")
        if list(next(detail)) != header + (["decision"] if classify else []):
            raise ValueError("Check detail headers")
        codes = ""
        for src, dst in zip(rows, detail, strict=True):
            for a, b in zip(src, dst[: len(header)], strict=True):
                if a == norm(b):
                    continue
                if not isinstance(b, (float, int)) or Decimal(a) != Decimal(str(b)):
                    raise ValueError("Keep every original cell and row in order")
            if classify:
                codes += STATUS[dst[-1]]
        gate = "caseSummary"
        summary = list(book["summary"].values)
        if [k for k, v in summary] != CASE_KEYS[lesson].split():
            raise ValueError("Check summary keys and order")
        totals = []
        for _, v in summary:
            if not isinstance(v, (int, float)) or int(v) != v or abs(v) > 1e9:
                raise ValueError("Expected numeric summary values")
            totals.append(int(v))
        if lesson == "clean" and totals[:3] != [codes.count(c) for c in "IRD"]:
            raise ValueError("Reconcile decisions and totals")
        figures = [str(n) for n in totals[:2]]
        if lesson == "brief":
            figures = [f"{n / 100:g}" for n in totals[:2]]
        images = []
        if lesson in ("charts", "final"):
            gate = "caseChart"
            images = case_chart(folder, book, rows, codes, lesson)
        if lesson in ("report", "final"):
            gate = "caseWord"
            document(folder, figures, images)
        if lesson in ("brief", "final"):
            gate = "caseSlides"
            document(folder, figures, images, slides=True)
        gate = "caseMemo"
        memo = (folder / "handoff.md").read_text(encoding="utf-8").replace(",", "")
        if len(memo.strip()) < 60 or any(
            not re.search(r"(?<![0-9.])" + re.escape(v) + r"(?![0-9])", memo)
            for v in figures
        ):
            raise ValueError(
                "Explain the figures, exception and next action in handoff.md"
            )
        return {"codes": codes, "totals": totals}
    except Exception as exc:
        print(
            "Local case check:",
            gate,
            type(exc).__name__,
            str(exc)[:120],
            file=sys.stderr,
        )
        return gate


def prepare(read_input, pins=None):
    """Install teaching inputs into the current directory without replacing work."""
    for name, digest in (PINS if pins is None else pins).items():
        path = Path(name)
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
            raise SystemExit("Use a dedicated, non-linked practice folder.")
        if path.exists():
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise SystemExit(
                    f"保留已有文件 / File conflict: {name}. Use a fresh folder."
                )
            continue
        data = read_input(name)
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit("课件版本不匹配 / Check Skill version: " + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)


def install_dependencies(dependencies=None):
    import venv

    envdir = Path(".flypython-venv")
    if envdir.is_symlink() or (
        envdir.exists() and not (envdir / "pyvenv.cfg").is_file()
    ):
        raise SystemExit("Use a new practice directory / 请换空目录")
    if not envdir.exists():
        venv.EnvBuilder(with_pip=True).create(envdir)
    exe = str(envdir / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    env = {k: v for k, v in os.environ.items() if not k.startswith("FLYPYTHON_")}
    deps = dependencies or [
        "openpyxl==3.1.5",
        "pillow==11.3.0",
        "python-docx==1.2.0",
        "python-pptx==1.0.2",
    ]
    subprocess.run(
        [
            exe,
            "-I",
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--only-binary=:all:",
            *deps,
        ],
        env=env,
        check=True,
    )
    subprocess.run(
        [
            exe,
            "-I",
            "-c",
            "import pandas" if dependencies else "import openpyxl, PIL, docx, pptx",
        ],
        env=env,
        check=True,
    )
    print("环境与课件就绪 / Ready:", exe)
