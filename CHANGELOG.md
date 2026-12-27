# Changelog

This file records notable catalog-contract and maintenance changes.

## [Unreleased]

- Clarify the difference between a decrease and a signed change in both
  languages. State the store's reconciliation rules up front and give
  targeted feedback on missing regions, changed rows and misclassification.

- Add [data analysis practice](practice/data-analysis/README.md) with seven
  bilingual projects, independent work assignments, coaching instructions
  and offline checks. The generated teaching manifest reuses the existing
  order datasets and capstone verifier. Badge contracts remain unchanged.
- Add Coach P / 小P老师 guided-learning disclosures and learner confirmation
  rules to all 15 English/Chinese course pairs. This is an editorial change,
  not evidence of a completed in-tool teaching run.
- Export `course-registry.json` from per-course `website.json`, bilingual
  manifest metadata and statically parsed verifier constants. Website consumers
  can generate course pages and claim contracts at an immutable pin; legacy
  aliases and existing claim codes are preserved. Validate with `make registry`
  and `make generated-check`. No Pro metadata is published here.


## [0.1.3] - 2026-11-06

Repository-only release. The `v0.1.2` tag is restored on the original
0.1.2 release commit, while this release records the three courses and
follow-up verifier and bilingual-content fixes that landed afterwards. The
catalog-v1, radar-v1, and content-manifest-v1 schemas are unchanged.

### Changed — 2026-11-04 to 2026-11-05

- The seven tool-course lessons now describe the explicit `--attest` command
  for reflection checkpoints in English and Chinese, including the L01 hint
  and evidence sections.
- The Claude Code and DeepSeek Harness course records now include the missing
  L01 bilingual parity and teaching-review notes. The generated content
  manifest was refreshed with those source changes.

### Added — 2026-10-11 three courses (EN+ZH)

- `courses/hands-on-with-github-copilot/` (`course-github-copilot`): the
  shared `report-tool` core taught with GitHub Copilot in VS Code — session
  controls, Manual permissions, `.github/copilot-instructions.md` and
  `applyTo` instructions files, checkpoints, and Source Control review.
  Authored from the VS Code Copilot documentation fetched 2026-10-11; not
  yet run inside VS Code (see its `REVIEW.md`).
- `courses/llm-features-in-python/` (`course-llm-features`): validate
  structured model output, allowlist and type-check tool calls, retry with
  the error fed back, fall back to a human, and score an offline eval that
  divides by every case. Replies are hand-written recordings; no model API
  is called. 15 tests, three scenario skins.
- `courses/secure-ai-generated-code/` (`course-secure-code`): review a
  plausible notes service for SQL injection, path traversal, a hard-coded
  secret, fast password hashes, and pickled sessions, one flaw class per
  turn, and prove each fix with an attack-replay harness. 16 tests, two
  scenario skins.
- Both topic courses record a challenge-mode solvability run in
  `REVIEW.md`; its findings tightened both `TASK.md` contracts, added a
  tool-call-budget test, and fixed a `TypeError` on non-ASCII session
  tokens in the security reference solution. Agent-taught run-throughs
  are pending for all three courses.

### Changed — 2026-10-11 foundation path and agent index

- The foundation path offers GitHub Copilot as a seventh first-agent
  module (`m3e`); later module `order` values shift by one. The
  orientation and route-challenge modules (EN+ZH) list seven tools.
- `llms.txt`, both READMEs, and `paths/README*.md` list the new courses
  and tool.

## [0.1.2] - 2026-10-11

Repository-only release: there is no website release on this train, and
flypython.com keeps building from the commit pinned in its own
`src/data/content-pin.json`. The `catalog-v1`, `radar-v1`, and
`content-manifest-v1` schemas are unchanged. Learner verifier v2 adds
`check --json` and `--attest` while keeping `progress --json` for v1
receipts, so this is a patch release.

### Changed — 2026-10-11 agent index, README links, and plan status

- `llms.txt` lists all 12 courses: it had 8, pointed at a nonexistent
  `courses/hands-on-with-openai-codex-cli/` folder, and recommended
  `uv run pytest`, which fails because pytest lives in the `dev` extra. The
  new `tests/test_llms_txt.py` fails on any listed path that does not exist
  and on any course folder that is not listed.
- The English README's two "continue on flypython.com" links point at the
  live `/from-github` landing route. The Chinese README keeps the site root
  because that route has no Chinese version yet; the rule is recorded in
  `docs/REPO_TO_WEBSITE.md`.
- `docs/repo-plan-0.0.3.md` TODOs are reconciled against the repository,
  and both plan headers point at `CHANGELOG.md`,
  `docs/REPO_TO_WEBSITE.md`, and the website's `content-pin.json` instead of
  stale SHAs.
- `docs/repo-plan-0.0.4.md` §9 records the FP-414 evaluation: keep the
  single website-hosted Skill rather than per-course skills. The live Skill
  fails two Agent Skills spec checks (`skills-ref` 0.1.1), and its `uv run`
  advice for pandas courses contradicts the course setup; both are
  website-side fixes.

### Changed — 2026-10-11 dependency updates

- `ruff` 0.16.9 → 0.16.10 (dev lock; `pyproject.toml` floor `>=0.16.10`).
- Removed `.github/dependabot.yml`: Dependabot no longer opens monthly
  version-update PRs for pip or GitHub Actions. Dependencies are bumped by
  hand with `make lock` and verified by `make lock-check`; SHA-pinned actions
  in `.github/workflows/` are updated by hand. Dependabot security alerts and
  security-update PRs are repository settings and are unaffected by this file.

### Changed — 2026-10-04 CI hardening

- `requirements.lock.txt` and `requirements-dev.lock.txt` are now generated
  by `make lock` (`uv pip compile --universal` from the Python 3.11 floor)
  instead of hand-maintained. All existing pins were kept; the Windows-only
  `colorama` and Python <3.13 `typing-extensions` transitive pins the manual
  lock had missed are now included. `make lock-check` re-resolves the
  committed locks in place and fails on any diff; CI runs it on the 3.11 leg.
- New `tests/test_dependency_pins.py`: every course/path `requirements.txt`
  must pin exactly the versions CI tests with.
- Validate is a single `make check` job (the same command as local) on the
  Python floor and latest (3.11 + 3.14 — the universal lock resolves every
  version between), no longer cancels sibling versions on the first failure,
  SHA-pins actions, moves `setup-uv` v7 → v10.2.0, and pins uv 0.12.19.
- Removed the unused root `requirements.txt` and `requirements-dev.txt`;
  dependencies are declared only in `pyproject.toml` and the two locks.
- Removed `notify-site.yml`: its `WEBSITE_SYNC_TOKEN` secret was never
  configured, so all 32 runs skipped the dispatch step while reporting
  success, and the website builds from its own content pin regardless.
- Removed the unused `mypy`, `types-PyYAML`, and `types-requests` dev
  dependencies and the `[tool.mypy]` config; mypy was never installed by
  the lock or run by CI.

### Changed — 2026-10-04 README restructure

- Root READMEs now carry a condensed catalog index (learning-path bullets
  linking into the catalog pages); the full 33-resource tables moved to the
  new generated `catalog/README.md` and `catalog/README_cn.md`, both rendered
  by `tools/render_readmes.py`.
- Root READMEs: badges moved directly under the title, the internal
  "Current status" section collapsed to a one-line release pointer (details
  in `docs/REPO_TO_WEBSITE.md`), the course-verify section rewritten as a
  checkpoint-state list, and the locally duplicated validation commands
  replaced by a link to `CONTRIBUTING.md`.
- Added `assets/verify-demo.svg`, a terminal demo of a real `verify.py`
  checkpoint report, embedded in both READMEs.

### Fixed — 2026-10-04 CI and course setup

- CI: `ruff` is pinned in `requirements-dev.lock.txt`. CI had installed the
  latest unpinned ruff, whose new rules failed every Validate run from
  2026-09-16; the three findings were fixed without behavior change.
- CI: the dev lock installs on Python 3.11 again (`numpy` and `contourpy`
  use `python_version` markers); the 3.11 job had failed at install since
  the lock was added.
- Tests: guide heading extraction requires whitespace after the step number
  (#90), and guide URL extraction ignores Markdown link titles (adapted from
  #91).
- Actions: `actions/checkout` v7, `astral-sh/setup-uv` v7,
  `peter-evans/repository-dispatch` v4 (#89).
- Courses: `da-eda` and `da-visualization` setup (EN+ZH) and the `verify.py`
  missing-dependency hint no longer say `uv sync`, which fails in a
  standalone course folder (no `pyproject.toml`) and does not install pandas
  in a clone (it lives in the `dev` extra). They now create a virtual
  environment and run `pip install -r requirements.txt`.
- Tooling: removed the stale, unused `uv.lock` (`requirements*.lock.txt` are
  the only lock files); `make check` now also runs ruff and pytest, as CI
  does; Dependabot ignores pandas and matplotlib, which course folders pin;
  workflows no longer trigger on the deleted `main` branch.

### Changed — 2026-09-16 learner verifier v2

- All 12 public course verifiers now expose `check --json` and require
  explicit `--attest ID` confirmation before self-reported checkpoints emit
  learner-submittable codes.
- The default learner command tests `starter/`, reports `[open]`, `[passed]`,
  `[pending]`, and `[attested]`, and exits successfully only after every gate
  is passed or explicitly attested.
- `progress --json` remains available only for the v1 signed-receipt contract;
  its legacy self-reported rows must not be submitted as learner claims.
- `tools/verify_courses.py`, both READMEs, paired course guidance, and
  `content-manifest.json` were updated together. The website consumer pin was
  `39a3e79be939f491ac3c779494bf5c655c5588a0` at the time; the current pin is
  recorded in the website's `src/data/content-pin.json`.

## [0.1.1] - 2026-09-14

0.1.0 — companion-repository half of the public launch (website
`docs/product-and-growth-plan-0.1.0.md`; see the website `CHANGELOG.md`
for the platform half).

Release mapping (FP-1012): this repository ships **v0.1.1** on this
release train — the earlier `v0.1.0` tag stays immutably on `e420fca`.
Compatibility: website `v0.1.0` ↔ repository `v0.1.1`. The immutable tag is
`db85cdd…`; later changes are in `[0.1.2]`.

### Changed

- FP-1012: `docs/repo-plan-0.1.0.md` renamed to `docs/repo-plan-0.1.x.md`
  — community courses are a 0.1.x track that starts after 0.1.0 ships,
  not part of the launch version.

0.0.9 — optional entry points (companion-repository half; see the
website plan `docs/product-and-growth-plan-0.0.9.md`).

### Changed

- FP-983: all six agent-tool courses' lesson 1 (EN+ZH) makes the
  FlyPython Skill install step optional-but-recommended, and the named
  failure count is unified as "five categories plus two end-to-end —
  seven named failures" everywhere.
- FP-984: the foundation path's M0 orientation module is optional
  extra credit (`paths/foundation/path.json`, `tools/verify_paths.py`
  badge math updated); the route challenge moved off repository files
  onto the site's `/tracks/<slug>/<module>` pages.

0.0.8 — Skill as the main entry (companion-repository half; see the
website plan `docs/product-and-growth-plan-0.0.8.md`).

### Added

- FP-820: bare `python verify.py` is the learner's default command on
  every course and the data-analysis capstone — runs the suites, prints
  per-checkpoint status and earned claim codes (English first, Chinese
  after), exits non-zero while gated checkpoints are open. The four
  explicit usages remain maintainer checks; the published
  `progress --json` / `--receipt-out` formats are unchanged.
- FP-821: `tools/verify_courses.py` now copies each course folder plus
  the shared `tools/claim_receipt.py` into an isolated tree and runs the
  default command and the receipts contract there — a course fetched via
  the files endpoint verifies alone.

### Changed

- FP-822: the six agent-tool courses' lesson 1 (EN+ZH) is rewritten
  around the fixed order get-the-tool-running → install the FlyPython
  Skill (network access included) → let the agent fetch the course
  files; every "download this folder" wording is gone from `COURSE.md`,
  `COURSE_cn.md`, and the lessons, and `verify.py solution` is no longer
  presented as a completion standard.
- FP-823: the prose checkpoints of `agent-rules-single-source`,
  `mcp-server-in-python`, and `verifying-ai-generated-code` are question
  lists the agent can ask directly at the human-in-the-loop gate;
  data-analysis courses keep their concrete checkpoint criteria and
  frontmatter hint questions.
- FP-824: both READMEs' "Start in three minutes" leads with the Skill
  entry sentence and the six agent-tool courses instead of a clone +
  download flow.

### 0.0.4 phase A (2026-09-12, shipped in 0.1.1)

Challenge-platform rework on top of 0.1.0.

#### Added

- Per-checkpoint claim codes, badge frontmatter contracts, and the
  deterministic `verify.py progress` subcommand (FP-411/412/415), enforced
  by `tools/verify_courses.py`.
- The data-analysis course track: `da-eda`, `da-visualization`, and
  `da-report` (EN+ZH), each with pandas/matplotlib `requirements.txt` where
  needed and a stdlib-only report capstone.
- `paths/` learning paths sequencing courses into badge routes, plus
  `tools/verify_paths.py` enforcing the path contract (FP-413/416/417/418,
  wired into the Makefile and the validation workflow).
- `content-manifest.json` path entries (`type: "path"`) for the website.
- Checkpoint hints, the branch-path contract, and agent-solvability review
  records across all eight courses (2026-09-13).

#### Changed

- Repository narrative moved from agent-taught courses to challenge courses
  with `TASK.md` contracts and `verify.py` claim codes; `COURSE.md` remains
  the guided mode. README, README_cn, and `llms.txt` now reflect it.

## [0.1.0] - 2026-09-12

First versioned release: agent-taught courses, the Project Radar
system, and the 0.0.3 contract updates.


### Added

- A `courses/` content type: agent-taught folders with COURSE.md teaching
  contracts, bilingual lesson pairs, scenario skins, task contracts, runnable
  starter/solution pairs, and objective `verify.py` completion evidence.
- The five-course 0.0.3 batch: "Hands-on Python with Claude Code"
  (flagship), "Hands-on with OpenAI Codex CLI" (reuses the C1 core), "One
  source of truth for agent rules" (rule-drift checker core), "From 'it
  runs' to 'it ships'" (release-evidence builder core), and "Give your
  agent tools with MCP" (reuses the reviewed mcp-server contract) — each
  EN+ZH with scenario skins and REVIEW.md run-through records.
- `tools/verify_courses.py` enforcing the course folder contract, wired into
  the Makefile and the validation workflow.
- Project Radar per-project YAML records (`catalog/projects/*.yml`) with
  lifecycle status, maintenance evidence, and `ai_familiarity` grading.
- Deterministic `radar.json` export with `schema/radar-v1.schema.json` and
  `--check` support in `tools/export_catalog.py` (`--target both`).
- Bilingual generated Radar tables in `catalog/projects/README.md` and
  `README_cn.md`.
- `tools/radar_scan.py`: read-only, rate-limited discovery of Radar review
  candidates from GitHub Search, the PyPI feed, and Hacker News — candidates
  only, never descriptions or status.
- A `course-feedback` issue template for teaching drift and verify mismatches.
- `content-manifest.json` and its schema now carry `course` documents.
- Courses and Radar sections in `llms.txt`.

### Changed

- README/README_cn gained a course banner, a courses row, and contextual
  flypython.com footers on every guide, playbook, and example (first-party
  continuation links per `docs/REPO_TO_WEBSITE.md`).
- The validation workflow now verifies the radar export and every course
  folder in addition to the existing gates.
- Bilingual guide-URL tests now allow first-party flypython.com footer links
  alongside reviewed catalog URLs.

### Added (0.0.2 and earlier)

- A complete bilingual Python AI-coding workflow covering task contracts,
  repository inspection, reproducible environments, bounded changes, tests,
  runtime verification, side-effect review, and evidence-based delivery.
- Browsable English and Chinese README indexes containing every reviewed
  resource, its rationale, level, access requirements, risk, and review date.
- Deterministic README generation and drift checks backed by canonical catalog
  data.
- One source file per reviewed resource under `catalog/resources/`.
- A deterministic, versioned `catalog.json` export for pinned website consumers.
- A JSON Schema describing the public catalog v1 contract.
- A pinned-revision and checksum contract for website consumers.
- Export drift checks in tests and pull-request validation.
- Positive, unique, consecutive ordering within each learning path.
- Catalog validation and a safe external-link auditor with retry, report, and
  SSRF/DNS-rebinding protection.
- Contribution, conduct, security, issue, and resource-curation policies.
- A product-quality guide and five bilingual task playbooks for bug fixes, API
  work, external integrations, dependency upgrades, and releases.
- A standard-library-only example with a deliberately failing starter, verified
  solution, and task contract.
- Reusable task, plan, review, verification, agent-instruction, and pyproject
  templates.
- A versioned `content-manifest.json` with bilingual paths, summaries, review
  state, and source checksums for pinned website consumers.
- A human-review contribution queue for current Python Project Radar entries.

### Changed (0.0.2 and earlier)

- Defined this repository as the canonical Python product-engineering content,
  catalog-data, and review layer behind flypython.com, rather than a second
  public website.
- Split catalog metadata, paths, and resources into independently reviewable
  files while preserving the 21 existing human-reviewed resource records.
- Required website consumers to pin a full repository commit and verify the
  exported catalog checksum instead of following a moving branch.
- Reduced the required local toolchain to Python 3.12 and locked Python
  dependencies.

### Removed (0.0.2 and earlier)

- Removed Jekyll, Ruby, page templates, styles, scripts, social assets, CNAME,
  robots configuration, and site-rendering tests.
