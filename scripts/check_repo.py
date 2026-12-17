#!/usr/bin/env python3
"""Structural check for the repository. Prints PASS or a list of findings.

This is the single gate used by CI and by every member before a push. It is
deliberately conservative: it checks structure, links, the tracker, sessions,
the ledger and secrets. It does not judge prose.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

try:
    from scan_secrets import scan as scan_secrets
except Exception:  # pragma: no cover - the scanner is part of the repo
    scan_secrets = None

ALLOWED_ROOT = {
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "STATUS.md",
    "DECISIONS.md",
    "GLOSSARY.md",
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    "plan",
    "sessions",
    "contributions",
    "docs",
    "sources",
    "data",
    "benchmark",
    "results",
    "figures",
    "deliverables",
    "scripts",
    ".github",
    ".git",
}

REQUIRED = [
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "STATUS.md",
    "DECISIONS.md",
    "GLOSSARY.md",
    "plan/README.md",
    "plan/TRACKER.md",
    "plan/sprint/D1.md",
    "plan/sprint/D2.md",
    "plan/sprint/D3.md",
    "plan/sprint/D4.md",
    "plan/sprint/D5.md",
    "plan/sprint/D6.md",
    "plan/sprint/D7.md",
    "sessions/README.md",
    "sessions/TEMPLATE.md",
    "sessions/HANDOFF.md",
    "sessions/CONFLICT-PLAYBOOK.md",
    "contributions/README.md",
    "contributions/LOG.csv",
    "docs/README.md",
    "docs/research/systems.md",
    "docs/research/algorithms.md",
    "docs/research/datasets-and-metrics.md",
    "docs/methods/benchmark-protocol.md",
    "docs/report/README.md",
    "docs/report/00-front-matter.md",
    "docs/report/01-introduction.md",
    "docs/report/02-background.md",
    "docs/report/03-database-technologies.md",
    "docs/report/04-algorithms.md",
    "docs/report/05-methodology.md",
    "docs/report/06-results.md",
    "docs/report/07-discussion.md",
    "docs/report/08-conclusion.md",
    "docs/report/09-appendices.md",
    "sources/references.md",
    "sources/verification-log.md",
    "sources/evidence-map.md",
    "sources/original-brief/TRW_Group_Work_Plan.md",
    "sources/original-brief/TRW_Report_Section_List.md",
    "data/README.md",
    "benchmark/README.md",
    "benchmark/run.py",
    "benchmark/common.py",
    "benchmark/datasets.py",
    "benchmark/adapters/__init__.py",
    "benchmark/docker-compose.yml",
    "results/README.md",
    "figures/README.md",
    "scripts/bootstrap.sh",
    "scripts/session.py",
    "scripts/sync.py",
    "scripts/scan_secrets.py",
    "scripts/check_repo.py",
    "scripts/hooks/pre-commit",
    "scripts/hooks/pre-push",
    "scripts/download_data.py",
    "scripts/make_ground_truth.py",
    "scripts/process_results.py",
    "scripts/make_figures.py",
    ".github/workflows/check.yml",
    ".github/pull_request_template.md",
]

FORBIDDEN_SUFFIXES = {
    ".fvecs",
    ".ivecs",
    ".bvecs",
    ".hdf5",
    ".npy",
    ".npz",
    ".faiss",
    ".tmp",
    ".temp",
    ".log",
    ".docx",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
}
FORBIDDEN_NAMES = {
    ".env",
    ".DS_Store",
    "Thumbs.db",
    "id_rsa",
    "id_dsa",
    "credentials.json",
}
FORBIDDEN_PARTS = {"__pycache__", ".ipynb_checkpoints", "node_modules", ".venv", "venv", "_build"}

TASK_RE = re.compile(r"^\| (T-\d{3}) \|")
STATUSES = {"[ ]", "[~]", "[!]", "[?]", "[x]", "[-]"}
PERSON_DIRS = {"H", "Y", "B", "N"}
SESSION_FIELDS = {"person", "name", "task", "goal", "started", "updated", "status"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.S)

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def check_root() -> None:
    for entry in sorted(ROOT.iterdir()):
        if entry.name not in ALLOWED_ROOT:
            fail(f"root: unexpected entry {entry.name!r} (see CONTRIBUTING.md §1)")


def check_required() -> None:
    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            fail(f"missing required file: {rel}")


def check_forbidden() -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.parts)
        if "__pycache__" in parts:
            continue  # generated; ignored by .gitignore and never tracked
        if parts & FORBIDDEN_PARTS:
            fail(f"forbidden directory/file: {path.relative_to(ROOT)}")
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(".git/"):
            continue
        if path.name in FORBIDDEN_NAMES:
            fail(f"forbidden file name: {rel}")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            if not (rel.startswith("deliverables/") and path.suffix.lower() == ".docx"):
                fail(f"forbidden file type: {rel}")
        if path.name in {"final", "new", "old", "misc", "temp", "notes", "backup", "copy"}:
            fail(f"forbidden vague name: {rel}")


def check_links() -> None:
    for path in ROOT.rglob("*.md"):
        parts = set(path.parts)
        if parts & {".git", "node_modules", "__pycache__"}:
            continue
        text = FENCE_RE.sub("", path.read_text(encoding="utf-8", errors="replace"))
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "www.")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0].replace("%20", " ")
            if not target or any(token in target for token in ("{", "}", "<", ">", "⟦", "⟧")):
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                fail(f"link escapes repository: {path.relative_to(ROOT)} -> {target}")
                continue
            if not resolved.exists():
                fail(f"broken link: {path.relative_to(ROOT)} -> {target}")


def parse_tracker() -> list[dict[str, str]]:
    rows = []
    path = ROOT / "plan/TRACKER.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        if not TASK_RE.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or not re.fullmatch(r"D[1-7]", cells[1]):
            continue  # a risk table or another table that happens to start with a task ID
        rows.append(
            {
                "id": cells[0],
                "day": cells[1],
                "task": cells[2],
                "owner": cells[3],
                "worker": cells[4],
                "status": cells[5],
                "deliverable": cells[6],
                "evidence": cells[7],
            }
        )
    return rows


def check_tracker() -> list[dict[str, str]]:
    rows = parse_tracker()
    if len(rows) < 20:
        fail(f"tracker: only {len(rows)} tasks found")
    seen = set()
    for row in rows:
        if row["id"] in seen:
            fail(f"tracker: duplicate task {row['id']}")
        seen.add(row["id"])
        if row["status"] not in STATUSES:
            fail(f"tracker: {row['id']} has invalid status {row['status']!r}")
        if not re.fullmatch(r"D[1-7]", row["day"]):
            fail(f"tracker: {row['id']} has invalid day {row['day']!r}")
        if row["owner"] not in {"H", "Y", "B", "N", "All"}:
            fail(f"tracker: {row['id']} has invalid owner {row['owner']!r}")
        if row["worker"] not in {"H", "Y", "B", "N", "All", "—", "-"}:
            fail(f"tracker: {row['id']} has invalid worker {row['worker']!r}")
    return rows


def check_day_files(rows: list[dict[str, str]]) -> None:
    known = {row["id"] for row in rows}
    for day in range(1, 8):
        path = ROOT / f"plan/sprint/D{day}.md"
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for task in sorted(set(re.findall(r"T-\d{3}", text))):
            if task not in known:
                fail(f"{path.relative_to(ROOT)}: references unknown task {task}")


def check_sessions() -> None:
    for path in sorted((ROOT / "sessions").glob("*/*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if path.parent.name == "conflicts":
            continue  # conflict packets, generated by scripts/sync.py
        if path.parent.name not in PERSON_DIRS:
            fail(f"session in unknown person folder: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            fail(f"session missing front matter: {rel}")
            continue
        end = text.find("\n---", 3)
        if end == -1:
            fail(f"session front matter not closed: {rel}")
            continue
        fields = {}
        for line in text[3:end].strip().splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip()
        missing = SESSION_FIELDS - set(fields)
        if missing:
            fail(f"session {rel}: missing fields {sorted(missing)}")
        if fields.get("person") != path.parent.name:
            fail(f"session {rel}: person {fields.get('person')!r} does not match folder")
        if fields.get("status") not in {"open", "blocked", "closed"}:
            fail(f"session {rel}: invalid status {fields.get('status')!r}")
        if not re.fullmatch(r"T-\d{3}", fields.get("task", "")):
            fail(f"session {rel}: invalid task {fields.get('task')!r}")


def check_ledger() -> None:
    path = ROOT / "contributions/LOG.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            fail("ledger is empty")
            return
        expected = ["date", "person", "task", "area", "minutes", "summary", "evidence", "verified_by"]
        if header != expected:
            fail(f"ledger header is {header}, expected {expected}")
            return
        for lineno, row in enumerate(reader, 2):
            if len(row) != len(expected):
                fail(f"ledger line {lineno}: {len(row)} columns, expected {len(expected)}")
            elif row[1] not in PERSON_DIRS:
                fail(f"ledger line {lineno}: invalid person {row[1]!r}")


def check_references() -> None:
    path = ROOT / "sources/references.md"
    text = path.read_text(encoding="utf-8")
    numbers = [int(n) for n in re.findall(r"^\[(\d+)\]\s", text, re.M)]
    if not numbers:
        fail("references: no numbered entries found")
        return
    expected = list(range(1, max(numbers) + 1))
    if sorted(numbers) != expected:
        missing = sorted(set(expected) - set(numbers))
        duplicate = sorted({n for n in numbers if numbers.count(n) > 1})
        fail(f"references: numbering not sequential (missing={missing}, duplicate={duplicate})")
    if len(numbers) < 25:
        fail(f"references: only {len(numbers)} entries; the plan requires 25–35")


def check_evidence_map() -> None:
    path = ROOT / "sources/evidence-map.md"
    text = path.read_text(encoding="utf-8")
    ids = re.findall(r"^\| (C-\d{3}|M-\d{3}) \|", text, re.M)
    if len(ids) < 20:
        fail(f"evidence-map: only {len(ids)} claim rows")
    if len(ids) != len(set(ids)):
        fail("evidence-map: duplicate claim IDs")
    refs = {int(n) for n in re.findall(r"^\[(\d+)\]\s", (ROOT / "sources/references.md").read_text(), re.M)}
    cited = {int(n) for n in re.findall(r"\[(\d{1,2})\]", text)}
    unknown = sorted(cited - refs)
    if unknown:
        fail(f"evidence-map: cites undefined reference(s) {unknown}")


def check_secrets() -> None:
    if scan_secrets is None:
        fail("secret scan could not be imported")
        return
    for rel, lineno, label, _masked in scan_secrets(staged=False):
        location = f"{rel}:{lineno}" if lineno else rel
        fail(f"possible secret at {location}: {label}")


def check_report_scaffold() -> None:
    required_sections = [
        "1.1",
        "1.2",
        "1.3",
        "1.4",
        "1.5",
        "2.1",
        "2.2",
        "2.3",
        "2.4",
        "3.1",
        "3.2",
        "3.3",
        "3.4",
        "3.5",
        "4.1",
        "4.2",
        "4.3",
        "4.4",
        "4.5",
        "4.6",
        "4.7",
        "5.1",
        "5.2",
        "5.3",
        "5.4",
        "5.5",
        "5.6",
        "6.1",
        "6.2",
        "6.3",
        "6.4",
        "6.5",
        "7.1",
        "7.2",
        "7.3",
        "7.4",
        "8.1",
        "8.2",
        "8.3",
    ]
    found = set()
    for path in (ROOT / "docs/report").glob("*.md"):
        found |= set(re.findall(r"^## (\d\.\d)\b", path.read_text(encoding="utf-8"), re.M))
    missing = [s for s in required_sections if s not in found]
    if missing:
        fail(f"report scaffold: missing subsection headings {missing}")
    if not (ROOT / "docs/report/README.md").read_text(encoding="utf-8").count("| FM-01 |") == 1:
        fail("report README: front-matter table missing")


def main() -> int:
    checks = [
        check_root,
        check_required,
        check_forbidden,
        check_links,
        check_sessions,
        check_ledger,
        check_references,
        check_evidence_map,
        check_report_scaffold,
        check_secrets,
    ]
    for check in checks:
        check()
    rows = check_tracker()
    check_day_files(rows)

    if errors:
        print(f"FAIL — {len(errors)} finding(s)")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("PASS — structure, links, tracker, sessions, ledger, references and secrets are clean")
    print(f"       {len(rows)} tasks, {len(list((ROOT / 'sessions').glob('*/*.md')))} sessions, "
          f"{len(list((ROOT / 'docs/report').glob('*.md')))} report files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
