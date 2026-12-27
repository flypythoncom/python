# Learn data analysis with your own agent

English · [中文](README_cn.md)

Start with a shop export and deliver an editable management briefing. You inspect the evidence, make decisions and explain why. Codex, Claude Code or Cursor handles the files. Use only the included teaching data. No programming background, FlyPython account or token is required.

## Your first task

Open the repository or the extracted practice bundle in an agent that can work with local files and run commands. Send it this message.

> I am new to data analysis. Coach me offline using practice/data-analysis/TEACHING.md and DELIVERABLES.md. Use local.py setup to create a dedicated practice folder outside this repository. Install dependencies only there. Start at read task in English. Show the headers and three original orders, ask me one question and wait. I make the business decisions. You handle the files. Take one step at a time. Do not look up answers, answer for me or upload my files.

Describe what a row represents and which field contains the order total. Ask your agent to save the original data as an Excel workbook. Open it and compare those three rows. Explain your reasoning on a new example, then direct your agent to check attendance on a staff roster.

## Seven deliveries

| Lesson | Guided work | Independent assignment |
| --- | --- | --- |
| read | Inspect the columns and preserve the export in Excel | Reconcile people and hours over two days |
| clean | Separate accepted orders and exceptions | Deliver an expense ledger, review list and record of repeat submissions |
| audit | Investigate the impact of unusual orders | Review supplier payments |
| charts | Visualize regions and monthly trends | Compare conversion over six months |
| report | Write a Word report supported by evidence | Assess where to invest across stores |
| brief | Deliver an editable slide deck | Recommend how to allocate support staff |
| final | Run the full workflow for another shop | Reconcile quarterly net receipts and deliver a chart, report and slides |

Each lesson moves from guided work (`task`) to explanation (`reflect`) to independent work (`apply`). Use the same 142-row export for the first six lessons and a different 303-row export for graduation. Keep your practice folder and tell your agent the last lesson and stage when resuming.

For the cleaning reflection, give the size of the drop. For the trend question, subtract the earlier month from the later one and keep the sign. The new store reconciles each counted order to East, South, West or North. The four regions must add up to reported revenue. Decide which records need follow-up before preparing the sheets. Leave the six source fields intact and record notes separately.

## Running the practice tool

Run from the repository or bundle root using a separate work folder. Python 3.12 is recommended. The first `--install` downloads Excel, image, Word and PowerPoint dependencies from your Python package index. Omit it to copy and verify the ten teaching inputs only. File checks run offline once dependencies are installed. On Windows use the environment's `Scripts/python.exe`.

```sh
WORK="$HOME/flypython-practice"
TOOL=practice/data-analysis/local.py
python3.12 -I "$TOOL" setup "$WORK" --install
PY="$WORK/.flypython-venv/bin/python"
"$PY" -I "$TOOL" lesson read task
# After the learner directs the creation of out/orders.xlsx
"$PY" -I "$TOOL" check "$WORK" read task
"$PY" -I "$TOOL" lesson read reflect
# Wait for the explanation before introducing independent work
"$PY" -I "$TOOL" lesson read apply
# Check after delivering the HR workbook and handoff note
"$PY" -I "$TOOL" check "$WORK" read apply
```

Deliver into `out/`, `work/LESSON/` and `final/` in the practice folder. Once finished, run `"$PY" -I "$TOOL" check "$WORK" all`. Setup stops on conflicting input files. Keep the existing files and choose another folder.

`files_ok` reports the local file checks. `evidence` shows extracted aggregates or the failed check. Business decisions and totals for independent assignments still need review. Learners explain their reasoning themselves. Offline practice records no website progress, points or badges. For live practice start at the published course page and follow its authorization instructions.

See [route.json](route.json) for lesson text, [TEACHING.md](TEACHING.md) for coaching and [DELIVERABLES.md](DELIVERABLES.md) for file requirements. [EDA.md](EDA.md) covers the standalone cleaning exercise. After editing materials in a full checkout, run `make practice` and `make check`. The manifest.json file is generated.

## Practice only data cleaning and employee expenses

This standalone lesson has a different handoff format from the second lesson of the route. Use a separate folder. Ask your agent to read [EDA.md](EDA.md) and follow these steps. The first install downloads the course's pinned pandas version. Inspect order records first. Wait for the learner to decide, then edit only `starter/eda.py` in the practice directory.

```sh
WORK="$HOME/flypython-cleaning"
TOOL=practice/data-analysis/local.py
python3.12 -I "$TOOL" setup "$WORK" --eda --install
PY="$WORK/.flypython-venv/bin/python"
"$PY" -I "$TOOL" lesson eda task
# After the learner directs the order cleanup
"$PY" -I "$TOOL" check "$WORK" eda task
"$PY" -I "$TOOL" lesson eda reflect
# Wait for the explanation before showing the expense sheet
"$PY" -I "$TOOL" lesson eda apply
# After the agent records the learner's decisions in expenses/decisions.csv
"$PY" -I "$TOOL" check "$WORK" eda apply
```

Use exactly two columns, `claim_id,decision`, for all claims in the original order. The agent records the learner's decisions as `include`, `review` or `duplicate`. The offline tool checks the sample, claim IDs and completeness, then counts each category. The website checks business decisions row by row in live practice.

In a full checkout, `python3.12 -I practice/data-analysis/manifest.py --bundle flypython-practice.zip` creates a public practice bundle without replacing an existing file.
