"""Contract tests for the free practice files, independent of the website."""

import csv
import hashlib
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "practice" / "data-analysis"
MANIFEST = runpy.run_path(str(BASE / "manifest.py"))


def run(*args, ok=True):
    result = subprocess.run(
        [sys.executable, "-I", str(BASE / "local.py"), *args],
        capture_output=True,
        encoding="utf-8",
        timeout=10,
    )
    assert (result.returncode == 0) is ok, (result.stdout, result.stderr)
    return result


def test_public_manifest_reuses_the_real_course_materials():
    files = MANIFEST["verified"]()["files"]
    assert len(files) == 22
    assert len(MANIFEST["INPUTS"]) == 10
    checks = runpy.run_path(str(BASE / "analysis_checks.py"))
    assert MANIFEST["IDS"] == checks["LESSONS"] == tuple(checks["CASE_KEYS"])
    assert MANIFEST["INPUTS"]["transactions.csv"].startswith("courses/da-eda/")
    assert MANIFEST["INPUTS"]["verify.py"] == "paths/data-analysis/capstone/verify.py"
    for relative in files:
        assert "/solution/" not in relative and not relative.startswith("pro/")
        assert (
            hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            == files[relative]
        )
    for name in ("local.py", "analysis_checks.py", "eda_checks.py"):
        source = (BASE / name).read_text(encoding="utf-8")
        for private in (
            "FLYPYTHON_TOKEN",
            "/api/practice",
            "urllib.request",
            "import requests",
            "Bearer ",
        ):
            assert private not in source


def test_stages_show_only_the_requested_lesson():
    route = json.loads((BASE / "route.json").read_text(encoding="utf-8"))
    for locale, index in [("zh", 0), ("en", 1)]:
        for stage in ("task", "reflect", "apply"):
            lesson = route["lessons"][0]
            result = run("lesson", "read", stage, "--lang", locale)
            assert result.stdout.splitlines() == [
                lesson["assignment" if stage == "apply" else "title"][index],
                lesson[stage][index],
            ]
    run("lesson", "read", "answers", ok=False)
    run("lesson", "unsupported", "task", ok=False)


@pytest.mark.parametrize(
    "broken", [[], ["中文", ""], ["English", "中文"], ["中文", "123"], "text"]
)
def test_missing_translations_are_rejected(broken):
    route = json.loads((BASE / "route.json").read_text(encoding="utf-8"))
    route["lessons"][3]["reflect"] = broken
    with pytest.raises(ValueError):
        MANIFEST["validate_route"](route)


def test_no_answer_or_unknown_fields():
    route = json.loads((BASE / "route.json").read_text(encoding="utf-8"))
    route["lessons"][0]["answers"] = []
    with pytest.raises(ValueError):
        MANIFEST["validate_route"](route)
    route["lessons"].reverse()
    with pytest.raises(ValueError, match="lesson order"):
        MANIFEST["validate_route"](route)


def test_changed_materials_require_rebuilding_and_links_are_rejected(tmp_path):
    files = MANIFEST["verified"]()["files"]
    for relative in files:
        output = tmp_path / relative
        output.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / relative, output)
    assert MANIFEST["build"](tmp_path)["files"] == files
    sample = tmp_path / MANIFEST["INPUTS"]["expenses.csv"]
    sample.write_bytes(sample.read_bytes() + b"\n")
    assert MANIFEST["build"](tmp_path)["files"] != files
    sample.unlink()
    sample.symlink_to(BASE / "expenses.csv")
    with pytest.raises(ValueError, match="regular teaching file"):
        MANIFEST["build"](tmp_path)


def test_setup_is_offline_repeatable_and_preserves_work(tmp_path):
    work = tmp_path / "my practice"
    run("setup", work)
    assert not (work / ".flypython-venv").exists()
    for name, source in MANIFEST["INPUTS"].items():
        assert (work / name).read_bytes() == (ROOT / source).read_bytes()
    mine = work / "my own notes.txt"
    mine.write_text("keep", encoding="utf-8")
    run("setup", work)
    assert mine.read_text(encoding="utf-8") == "keep"
    changed = work / "transactions.csv"
    changed.write_text("preserve me", encoding="utf-8")
    assert "File conflict" in run("setup", work, ok=False).stderr
    assert changed.read_text(encoding="utf-8") == "preserve me"
    failure = run("check", work, "read", "task", ok=False)
    assert json.loads(failure.stdout.splitlines()[0]) == {
        "lesson": "read",
        "stage": "task",
        "files_ok": False,
        "evidence": "source",
    }


def test_setup_refuses_repo_and_linked_cases(tmp_path):
    run("setup", BASE, ok=False)
    other = tmp_path / "other"
    other.mkdir()
    (tmp_path / "cases").symlink_to(other, target_is_directory=True)
    assert "non-linked" in run("setup", tmp_path, ok=False).stderr
    assert not list(other.iterdir())


def test_standalone_lesson_uses_its_own_files_and_rejects_incomplete_expenses(tmp_path):
    work = tmp_path / "standalone"
    run("setup", work, "--eda")
    assert not (work / "orders.csv").exists()
    for name, source in MANIFEST["EDA_INPUTS"].items():
        assert (work / name).read_bytes() == (ROOT / source).read_bytes()
    text = run("lesson", "eda", "task", "--lang", "zh").stdout
    assert "142" in text and "O0021" in text and "员工报销" not in text
    assert "unknown" in run("lesson", "eda", "reflect").stdout
    assert "finance" in run("lesson", "eda", "apply").stdout
    folder = work / "expenses"
    decisions = folder / "decisions.csv"
    decisions.write_text("claim_id,decision\n", encoding="utf-8")
    assert (
        "one decision per claim_id"
        in run("check", work, "eda", "apply", ok=False).stderr
    )
    with (folder / "expenses.csv").open(encoding="utf-8") as file:
        ids = [row["claim_id"] for row in csv.DictReader(file)]
    decisions.write_text("claim_id,decision\n" + "".join(f"{k},review\n" for k in ids))
    evidence = json.loads(run("check", work, "eda", "apply").stdout.splitlines()[0])
    assert evidence["evidence"] == {"included": 0, "review": len(ids), "duplicate": 0}
    # Local evidence checks never certify a business decision.
    assert "passed" not in evidence


def test_bundle_runs_outside_checkout_and_excludes_private_or_solution_files(tmp_path):
    archive = tmp_path / "practice.zip"
    MANIFEST["bundle"](archive)
    with pytest.raises(FileExistsError):
        MANIFEST["bundle"](archive)
    clean = tmp_path / "clean"
    with ZipFile(archive) as zip_file:
        names = set(zip_file.namelist())
        assert names == set(MANIFEST["verified"]()["files"]) | {
            "README.md",
            "LICENSE",
            *(
                MANIFEST["BASE"] + name
                for name in [
                    "README.md",
                    "README_cn.md",
                    "local.py",
                    "manifest.py",
                    "manifest.json",
                ]
            ),
        }
        assert all("/solution/" not in name and ".." not in name for name in names)
        zip_file.extractall(clean)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "practice/data-analysis/local.py",
            "setup",
            tmp_path / "work",
        ],
        cwd=clean,
        check=True,
        timeout=10,
    )
    assert (tmp_path / "work" / "cases" / "final.csv").read_bytes() == (
        BASE / "cases" / "final.csv"
    ).read_bytes()


def test_reconciliation_lessons_state_the_rules_in_both_languages():
    lessons = json.loads((BASE / "route.json").read_text())["lessons"]
    for index, absolute, negative, regions in (
        (0, "正数", "负号", "四个地区"),
        (1, "positive", "negative", "four regions"),
    ):
        assert absolute in lessons[1]["reflect"][index]
        assert negative in lessons[3]["reflect"][index]
        assert regions in lessons[-1]["task"][index]


def test_capstone_distinguishes_unassigned_sales_from_changed_or_missing_rows():
    checks = runpy.run_path(str(BASE / "analysis_checks.py"))
    row, issue = checks["row"], checks["partition_issue"]
    known = row(["A", "2026-06-01", "East", "Food", "41.0", 2])
    blank = row(["B", "2026-05-01", "", "Food", "12.34", 1])
    edited = blank[:2] + ("Pending",) + blank[3:]
    raw = [known, known, blank]
    assert known == row(["A", "2026-06-01", "East", "Food", 41, "2"])
    assert issue(raw, [known, blank], [known]) == "region"
    assert issue(raw, [known, edited], [known]) == "regionEdited"
    assert issue(raw, [known, known], [blank]) == "classification"
    assert issue(raw, [known, edited], []) == "sourceRows"
    assert issue(raw, [known, blank], [blank]) == "sourceRows"
    for hint in checks["PARTITION_HINTS"].values():
        MANIFEST["validate_pair"](list(hint), "partition")


@pytest.mark.parametrize(
    "value",
    [{"kept": 2, "excluded": 1, "issue": "region"}, {"kept": 2, "excluded": 1}],
)
def test_failed_split_never_passes_offline_check(tmp_path, monkeypatch, capsys, value):
    # Exercise the CLI contract without installing Office dependencies.
    monkeypatch.setattr(sys, "path", list(sys.path))
    local = runpy.run_path(str(BASE / "local.py"))
    monkeypatch.setattr(local["checks"], "check", lambda lesson: value)
    monkeypatch.setattr(
        sys, "argv", ["local.py", "check", str(tmp_path), "final", "task"]
    )
    monkeypatch.chdir(tmp_path)
    assert local["main"]() == 1
    record = json.loads(capsys.readouterr().out.splitlines()[0])
    assert record["files_ok"] is False
    assert record["evidence"] == value
