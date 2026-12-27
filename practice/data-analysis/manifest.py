"""Build the bilingual data-analysis practice manifest from reviewed files."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "manifest.json"
IDS = ("read", "clean", "audit", "charts", "report", "brief", "final")
BASE = "practice/data-analysis/"
COURSE = "courses/da-eda/"
CAPSTONE = "paths/data-analysis/capstone/"
STANDALONE = ("scenario/shop-export/transactions.csv", "verify.py", "tests/test_eda.py")
EDA_INPUTS = {
    **{
        name: COURSE + name
        for name in (*STANDALONE, "starter/eda.py", "requirements.txt")
    },
    "expenses/expenses.csv": BASE + "expenses.csv",
}
INPUTS = {
    "transactions.csv": COURSE + STANDALONE[0],
    "orders.csv": CAPSTONE + "dataset/orders.csv",
    "verify.py": CAPSTONE + "verify.py",
    "expenses.csv": BASE + "expenses.csv",
    **{f"cases/{key}.csv": BASE + f"cases/{key}.csv" for key in IDS if key != "clean"},
}
FILES = (
    "route.json",
    "standalone.json",
    "COACH.md",
    "TEACHING.md",
    "DELIVERABLES.md",
    "EDA.md",
    "analysis_checks.py",
    "eda_checks.py",
)


def validate_pair(text, field):
    if (
        not isinstance(text, list)
        or len(text) != 2
        or not all(isinstance(value, str) and value.strip() for value in text)
    ):
        raise ValueError(f"expected [Chinese, English] text for {field}")
    if not any("\u4e00" <= char <= "\u9fff" for char in text[0]) or not any(
        c.isascii() and c.isalpha() for c in text[1]
    ):
        raise ValueError(f"missing translated text for {field}")


def validate_route(route):
    if (
        set(route) != {"id", "title", "intro", "lessons"}
        or route["id"] != "data-analysis"
    ):
        raise ValueError("invalid practice route")
    for key in ["title", "intro"]:
        validate_pair(route[key], key)
    if tuple(item["id"] for item in route["lessons"]) != IDS:
        raise ValueError("lesson order must match the versioned route")
    fields = {"title", "assignment", "task", "reflect", "apply"}
    for lesson in route["lessons"]:
        if set(lesson) != fields | {"id"}:
            raise ValueError("invalid lesson keys")
        for key in fields:
            validate_pair(lesson[key], key)


def build(root=ROOT):
    directory = root / BASE
    validate_route(json.loads((directory / "route.json").read_text(encoding="utf-8")))
    standalone = json.loads((directory / "standalone.json").read_text(encoding="utf-8"))
    if set(standalone) != {
        "title",
        "intro",
        "samples",
        "assignment",
        "sampleSize",
        "task",
        "reflect",
        "apply",
        "expenses",
        "download",
    }:
        raise ValueError("invalid standalone lesson keys")
    samples = standalone.pop("samples")
    if not isinstance(samples, list) or not samples:
        raise ValueError("expected lesson samples")
    for sample in samples:
        if (
            set(sample) != {"id", "description"}
            or not isinstance(sample["id"], str)
            or not sample["id"].strip()
        ):
            raise ValueError("invalid sample")
        validate_pair(sample["description"], "sample")
    for key, pair in standalone.items():
        validate_pair(pair, key)
    assets = {}
    for name in sorted(
        {
            *(BASE + f for f in FILES),
            *INPUTS.values(),
            *EDA_INPUTS.values(),
        }
    ):
        path = root / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"required regular teaching file: {name}")
        data = path.read_bytes()
        if not data.strip() or len(data) > 1024 * 1024:
            raise ValueError(f"invalid size: {name}")
        assets[name] = hashlib.sha256(data).hexdigest()
    return {"version": 1, "route": "data-analysis", "files": assets}


def verified():
    result = build()
    if json.loads(MANIFEST.read_text(encoding="utf-8")) != result:
        raise ValueError(
            "practice manifest is stale. Restore the reviewed files or run make practice"
        )
    return result


def bundle(destination):
    """Export reviewed public material only, with no repository metadata or learner files."""
    files = verified()["files"]
    extra = ("local.py", "manifest.py", "manifest.json", "README.md", "README_cn.md")
    names = sorted({*files, *(BASE + f for f in extra), "LICENSE"})
    with ZipFile(destination, "x") as archive:
        for name in names:
            path = ROOT / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"required regular teaching file: {name}")
            data = path.read_bytes()
            if name in files and hashlib.sha256(data).hexdigest() != files[name]:
                raise ValueError(f"teaching file changed: {name}")
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
        archive.writestr(
            ZipInfo("README.md"),
            (
                "# FlyPython · 数据分析实战 / Data analysis practice\n\n"
                "用自己的 Agent 打开解压后的目录。阅读 [中文入门](practice/data-analysis/README_cn.md)，"
                "把第一段练习指令发给 Agent。\n\n"
                "Open the extracted folder with your own agent. "
                "Follow the [English quick start](practice/data-analysis/README.md).\n\n"
                "FlyPython (flypython.com) · [License](LICENSE)\n"
            ).encode(),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true")
    action.add_argument(
        "--bundle", type=Path, help="create a new standalone practice ZIP"
    )
    args = parser.parse_args()
    try:
        if args.bundle:
            bundle(args.bundle)
            print(f"Wrote {args.bundle}")
            return
        rendered = json.dumps(build(), ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if MANIFEST.read_text(encoding="utf-8") != rendered:
                raise ValueError("practice manifest is stale. Run make practice")
        else:
            MANIFEST.write_text(rendered, encoding="utf-8")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        sys.exit(str(exc))
    print(
        "Data analysis practice manifest OK"
        if args.check
        else "Wrote practice/data-analysis/manifest.json"
    )


if __name__ == "__main__":
    main()
