"""Learn with a local folder. No web account, grading service or credentials."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Isolated mode omits the script directory. Import the reviewed sibling modules
# explicitly, never Python files from the learner's working directory.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis_checks as checks  # noqa: E402
import eda_checks as eda  # noqa: E402
import manifest  # noqa: E402


def standalone_check(stage):
    if stage == "apply":
        codes = eda.expense_decisions()
        return {
            "included": codes.count("I"),
            "review": codes.count("R"),
            "duplicate": codes.count("D"),
        }, True
    files = eda.fixture()
    files["starter/eda.py"] = Path("starter/eda.py").read_bytes()
    result = eda.verify(files)
    return result, result["status"] == "passed"


def show_lesson(args):
    index = 0 if args.lang == "zh" else 1
    if args.lesson == "eda":
        lesson = json.loads((HERE / "standalone.json").read_text(encoding="utf-8"))
        print(lesson["assignment" if args.stage == "apply" else "title"][index])
        if args.stage == "task":
            print(lesson["sampleSize"][index])
            for example in lesson["samples"]:
                print(example["id"], example["description"][index])
        if args.stage == "apply":
            print(lesson["expenses"][index])
    else:
        route = json.loads((HERE / "route.json").read_text(encoding="utf-8"))
        lesson = next(x for x in route["lessons"] if x["id"] == args.lesson)
        print(lesson["assignment" if args.stage == "apply" else "title"][index])
    print(lesson[args.stage][index])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser(
        "setup", help="copy teaching files into a dedicated folder"
    )
    setup.add_argument("workspace", type=Path)
    setup.add_argument(
        "--eda", action="store_true", help="prepare only the standalone cleaning lesson"
    )
    setup.add_argument(
        "--install",
        action="store_true",
        help="create a venv and install lesson dependencies",
    )
    show = commands.add_parser("lesson", help="read a single lesson stage")
    show.add_argument("lesson", choices=(*manifest.IDS, "eda"))
    show.add_argument("stage", choices=("task", "reflect", "apply"))
    show.add_argument("--lang", choices=("zh", "en"), default="en")
    check = commands.add_parser("check", help="run objective file checks only")
    check.add_argument("workspace", type=Path)
    check.add_argument("lesson", choices=(*manifest.IDS, "all", "eda"))
    check.add_argument(
        "stage", choices=("task", "apply", "both"), nargs="?", default="both"
    )
    args = parser.parse_args()
    files = manifest.verified()["files"]
    checks.PINS = {name: files[path] for name, path in manifest.INPUTS.items()}
    eda.PINS = {name: files[manifest.COURSE + name] for name in manifest.STANDALONE}
    eda.EXPENSE_SHA = checks.PINS["expenses.csv"]
    if args.command == "lesson":
        show_lesson(args)
        return 0

    work = args.workspace.resolve()
    if args.workspace.is_symlink() or work.is_relative_to(manifest.ROOT):
        sys.exit(
            "Choose a separate folder outside the repository / 请在仓库外使用独立练习目录"
        )
    if args.command == "setup":
        work.mkdir(parents=True, exist_ok=True)
        os.chdir(work)
        sources = manifest.EDA_INPUTS if args.eda else manifest.INPUTS
        checks.prepare(
            lambda name: (manifest.ROOT / sources[name]).read_bytes(),
            {name: files[path] for name, path in sources.items()},
        )
        if args.install:
            deps = None
            if args.eda:
                dependency = (
                    Path("requirements.txt").read_text(encoding="utf-8").strip()
                )
                if not re.fullmatch(r"pandas==[0-9]+[.][0-9]+[.][0-9]+", dependency):
                    sys.exit("Review the standalone course dependencies")
                deps = [dependency]
            checks.install_dependencies(deps)
        print(f"Practice files ready / 课件就绪: {work}")
        return 0

    os.chdir(work)
    passed = True
    for lesson in manifest.IDS if args.lesson == "all" else [args.lesson]:
        for stage in ["task", "apply"] if args.stage == "both" else [args.stage]:
            if lesson == "eda":
                value, ok = standalone_check(stage)
            else:
                value = (
                    checks.check(lesson)
                    if stage == "task"
                    else checks.work_case(lesson)
                )
                ok = (
                    isinstance(value, dict)
                    and "issue" not in value
                    and set(value) != {"kept", "excluded"}
                )
            passed &= ok
            print(
                json.dumps(
                    {
                        "lesson": lesson,
                        "stage": stage,
                        "files_ok": ok,
                        "evidence": value,
                    }
                )
            )
    print(
        "Local checks only. No online grade or points. / 本地检查未提交网站，不计分。"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ValueError,
        KeyError,
        OSError,
        ImportError,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit(str(exc))
