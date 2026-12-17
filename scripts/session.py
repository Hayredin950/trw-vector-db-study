#!/usr/bin/env python3
"""Session continuity tool.

The repository is the state. This script writes one session log per person per
session, regenerates the shared handoff board, and appends to the contribution
ledger. It does not need any network access and it does not touch secrets.

Commands
--------
  start     --person H --task T-011 --goal "..." [--branch ...]
  note      --person H --text "..."
  block     --person H --reason "..." [--who "..."]
  handoff   --person H --done "..." --next "..." [--files ...] [--evidence ...]
  resume    --person H
  board
  takeover  --person B --task T-018 --from H --reason "..."
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SESSIONS = ROOT / "sessions"
TRACKER = ROOT / "plan" / "TRACKER.md"
LEDGER = ROOT / "contributions" / "LOG.csv"
BOARD = SESSIONS / "HANDOFF.md"

PEOPLE = {
    "H": "Hayredin",
    "Y": "Yohannes",
    "B": "Bemnet",
    "N": "Nahom",
}
ALIASES = {v.lower(): k for k, v in PEOPLE.items()}
ALIASES.update({k.lower(): k for k in PEOPLE})

TASK_RE = re.compile(r"^\| (T-\d{3}) \|")
STATUSES = {"[ ]", "[~]", "[!]", "[?]", "[x]", "[-]"}


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(value: dt.datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def person_key(value: str) -> str:
    key = value.strip().lower()
    if key in ALIASES:
        return ALIASES[key]
    raise SystemExit(f"Unknown person {value!r}. Use one of H, Y, B, N or a full name.")


def person_dir(key: str) -> Path:
    path = SESSIONS / key
    path.mkdir(parents=True, exist_ok=True)
    return path


def session_files(key: str | None = None) -> list[Path]:
    if not SESSIONS.exists():
        return []
    pattern = f"{key}/*.md" if key else "*/*.md"
    return sorted(p for p in SESSIONS.glob(pattern) if p.parent.name in PEOPLE)


def parse_front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    data: dict[str, str] = {}
    for line in text[3:end].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def latest(key: str, open_only: bool = False) -> Path | None:
    files = session_files(key)
    if open_only:
        files = [p for p in files if parse_front_matter(read(p)).get("status") == "open"]
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)


def latest_for_task(task: str) -> tuple[Path, dict[str, str]] | None:
    best: tuple[Path, dict[str, str]] | None = None
    for path in session_files():
        front = parse_front_matter(read(path))
        if front.get("task") != task:
            continue
        if best is None or path.stat().st_mtime > best[0].stat().st_mtime:
            best = (path, front)
    return best


def parse_iso(value: str) -> dt.datetime | None:
    try:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None


def merge_files(existing: str, added: str) -> str:
    values = [item.strip() for item in existing.split(",") if item.strip()]
    for item in added.split(","):
        item = item.strip()
        if item and item not in values:
            values.append(item)
    return ",".join(values)


def set_front_matter(text: str, **changes: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end == -1:
        return text
    block = text[3:end].strip().splitlines()
    seen: set[str] = set()
    out: list[str] = []
    for line in block:
        if ":" in line:
            key = line.split(":", 1)[0].strip()
            if key in changes:
                out.append(f"{key}: {changes[key]}")
                seen.add(key)
                continue
        out.append(line)
    for key, value in changes.items():
        if key not in seen:
            out.append(f"{key}: {value}")
    return "---\n" + "\n".join(out) + "\n---" + text[end + 4:]


def section_append(text: str, heading: str, line: str) -> str:
    """Append a line under `## heading`, creating the section if needed."""
    marker = f"## {heading}"
    if marker not in text:
        return text.rstrip() + f"\n\n{marker}\n\n{line}\n"
    start = text.index(marker) + len(marker)
    nxt = text.find("\n## ", start)
    if nxt == -1:
        return text.rstrip() + f"\n{line}\n"
    head = text[:nxt].rstrip()
    return head + f"\n{line}\n" + text[nxt:]


def section_set(text: str, heading: str, body: str) -> str:
    marker = f"## {heading}"
    block = f"{marker}\n\n{body.strip()}\n"
    if marker not in text:
        return text.rstrip() + f"\n\n{block}"
    start = text.index(marker)
    nxt = text.find("\n## ", start + len(marker))
    if nxt == -1:
        return text[:start].rstrip() + f"\n\n{block}"
    return text[:start].rstrip() + f"\n\n{block}" + text[nxt:]


def section_text(text: str, heading: str) -> str:
    marker = f"## {heading}"
    if marker not in text:
        return ""
    start = text.index(marker) + len(marker)
    nxt = text.find("\n## ", start)
    chunk = text[start:nxt] if nxt != -1 else text[start:]
    return " ".join(line.strip() for line in chunk.splitlines() if line.strip())


def new_session(key: str, task: str, goal: str, branch: str = "", files: str = "") -> Path:
    stamp = now_utc()
    filename = f"{stamp.strftime('%Y-%m-%d-%H%M')}-{task}.md"
    path = person_dir(key) / filename
    counter = 2
    while path.exists():
        path = person_dir(key) / f"{stamp.strftime('%Y-%m-%d-%H%M')}-{task}-{counter}.md"
        counter += 1
    front = {
        "person": key,
        "name": PEOPLE[key],
        "task": task,
        "goal": goal.replace("\n", " ").strip(),
        "started": iso(stamp),
        "updated": iso(stamp),
        "status": "open",
        "branch": branch.strip(),
        "files": files.strip(),
    }
    body = "---\n" + "\n".join(f"{k}: {v}" for k, v in front.items()) + "\n---\n\n"
    body += f"# Session — {task}\n\n"
    body += f"**Goal:** {front['goal']}\n\n"
    for heading, placeholder in [
        ("Log", "- Session started."),
        ("Done", "- _nothing yet_"),
        ("Not done / why", "- _nothing yet_"),
        ("Next", "- _to be written at handoff_"),
        ("Files", "- _none yet_"),
        ("Evidence", "- _none yet_"),
        ("Blockers", "- _none_"),
    ]:
        body += f"## {heading}\n\n{placeholder}\n\n"
    write(path, body)
    return path


# ---------------------------------------------------------------- commands


def cmd_start(args: argparse.Namespace) -> int:
    key = person_key(args.person)
    task = args.task.upper()
    if not re.fullmatch(r"T-\d{3}", task):
        raise SystemExit("Task must look like T-011.")
    existing = latest(key, open_only=True)
    if existing and not args.force:
        print(f"An open session already exists: {existing.relative_to(ROOT)}")
        print("Use `note` or `handoff`, or pass --force to start another.")
        return 1

    rows = {row["id"]: row for row in tracker_rows()}
    row = rows.get(task)
    if row and row["status"] == "[x]" and not args.force:
        print(f"{task} is already done. Open a new task, or pass --force for a correction session.")
        return 1

    claim = latest_for_task(task)
    if claim and not args.force:
        claim_path, front = claim
        other = front.get("person", "?")
        updated = parse_iso(front.get("updated", ""))
        age_h = (now_utc() - updated).total_seconds() / 3600 if updated else 999
        if other != key and front.get("status") in {"open", "blocked"} and age_h < 6:
            print(f"{task} is being worked on by {PEOPLE.get(other, other)} "
                  f"({claim_path.relative_to(ROOT)}, updated {age_h:.1f} h ago).")
            print("Do not silently duplicate the work. Choose one:")
            print(f"  - help:   python scripts/session.py note --person {key} --text \"helping with ...\"")
            print(f"  - take:   python scripts/session.py takeover --person {key} --task {task} --from {other} --reason \"...\"")
            print("  - other:  pick a free task (`session.py resume`)")
            print("  - force:  pass --force only if you have agreed to share the task.")
            return 1

    path = new_session(key, task, args.goal, args.branch, args.files)
    if row is not None and row["status"] != "[x]":
        update_tracker(task, worker=key, status="[~]")
    print(f"Started {path.relative_to(ROOT)}")
    if row is not None and row.get("worker") not in {"", "—", "-", key, row.get("owner", "")}:
        print(f"Note: {task} was previously worked by {row['worker']}; keep the owner and credit both.")
    print(f"Tracker {task}: worker {key}, status [~]. Commit the log and the tracker together.")
    return 0


def cmd_note(args: argparse.Namespace) -> int:
    key = person_key(args.person)
    path = latest(key, open_only=True)
    if not path:
        raise SystemExit("No open session. Run `start` first.")
    text = read(path)
    text = section_append(text, "Log", f"- {iso(now_utc())}: {args.text.strip()}")
    changes = {"updated": iso(now_utc())}
    if args.files:
        front = parse_front_matter(text)
        changes["files"] = merge_files(front.get("files", ""), args.files)
    text = set_front_matter(text, **changes)
    write(path, text)
    print(f"Noted in {path.relative_to(ROOT)}")
    return 0


def cmd_block(args: argparse.Namespace) -> int:
    key = person_key(args.person)
    path = latest(key, open_only=True)
    if not path:
        raise SystemExit("No open session. Run `start` first.")
    text = read(path)
    text = set_front_matter(text, status="blocked", updated=iso(now_utc()))
    text = section_append(text, "Blockers", f"- {iso(now_utc())}: {args.reason.strip()}")
    if args.who:
        text = section_append(text, "Blockers", f"  - who can unblock: {args.who.strip()}")
    write(path, text)
    print(f"Marked blocked: {path.relative_to(ROOT)}")
    print("Update the tracker to [!] and tell the group. Anyone may help.")
    return 0


def derive_area(files: str, explicit: str) -> str:
    if explicit:
        return explicit
    first = files.split(",")[0].strip() if files else ""
    prefix = first.split("/")[0] if "/" in first else ""
    return {
        "docs": "docs",
        "sources": "sources",
        "benchmark": "bench",
        "results": "results",
        "scripts": "scripts",
        "plan": "plan",
        "sessions": "plan",
        "data": "data",
        "figures": "figures",
    }.get(prefix, "misc")


def append_ledger(row: dict[str, str]) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    header = ["date", "person", "task", "area", "minutes", "summary", "evidence", "verified_by"]
    exists = LEDGER.exists() and LEDGER.stat().st_size > 0
    with LEDGER.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, lineterminator="\n")
        if not exists:
            writer.writeheader()
        writer.writerow({name: row.get(name, "") for name in header})


def cmd_handoff(args: argparse.Namespace) -> int:
    key = person_key(args.person)
    path = latest(key, open_only=True)
    if not path:
        task = (args.task or "T-000").upper()
        path = new_session(key, task, args.done[:120] or "handoff")
    text = read(path)
    front = parse_front_matter(text)
    task = args.task.upper() if args.task else front.get("task", "T-000")

    text = section_set(text, "Done", args.done)
    text = section_set(text, "Not done / why", args.not_done or "_not recorded — ask the worker_")
    text = section_set(text, "Next", args.next)
    text = section_set(text, "Files", args.files or "_none_")
    text = section_set(text, "Evidence", args.evidence or "_none_")
    if args.blockers:
        text = section_set(text, "Blockers", args.blockers)
    text = section_append(text, "Log", f"- {iso(now_utc())}: handoff written by {PEOPLE[key]}.")
    front_files = parse_front_matter(text).get("files", "")
    changes = {
        "updated": iso(now_utc()),
        "status": "closed",
        "task": task,
    }
    if args.files:
        changes["files"] = merge_files(front_files, args.files)
    text = set_front_matter(text, **changes)
    write(path, text)

    stamp = now_utc().strftime("%Y-%m-%d")
    append_ledger(
        {
            "date": stamp,
            "person": key,
            "task": task,
            "area": derive_area(args.files, args.area),
            "minutes": str(args.minutes) if args.minutes is not None else "untimed",
            "summary": args.done.replace("\n", " ").strip(),
            "evidence": args.evidence.replace("\n", " ").strip(),
            "verified_by": args.verified_by or "",
        }
    )
    regenerate_board()
    print(f"Handoff written: {path.relative_to(ROOT)}")
    print(f"Ledger row appended: {LEDGER.relative_to(ROOT)}")
    print(f"Board regenerated: {BOARD.relative_to(ROOT)}")
    print("Commit the session log, the ledger and the tracker together.")
    return 0


def tracker_rows() -> list[dict[str, str]]:
    if not TRACKER.exists():
        return []
    rows = []
    for line in read(TRACKER).splitlines():
        if not TASK_RE.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            continue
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


def render_board() -> str:
    rows = tracker_rows()
    lines = [
        "# HANDOFF — where everyone stopped",
        "",
        "> Generated by `python scripts/session.py board`. Do not edit by hand: edit a session log,",
        "> then regenerate. A person with no session is shown as *no session yet*.",
        "",
        f"**Generated:** {iso(now_utc())} · **Sessions:** {len(session_files())} · "
        f"**Tasks:** {len(rows)}",
        "",
        "## Latest session per person",
        "",
        "| Person | Task | Status | Updated | Where they stopped / next action | Log |",
        "|---|---|---|---|---|---|",
    ]
    for key, name in PEOPLE.items():
        path = latest(key)
        if not path:
            lines.append(f"| **{name}** ({key}) | — | no session | — | Start one: `python scripts/session.py start --person {key} --task T-0xx --goal \"...\"` | — |")
            continue
        text = read(path)
        front = parse_front_matter(text)
        nxt = section_text(text, "Next") or "_not written_"
        nxt = nxt.replace("|", "/")[:160]
        rel = path.relative_to(SESSIONS).as_posix()
        lines.append(
            f"| **{name}** ({key}) | {front.get('task','—')} | {front.get('status','—')} | "
            f"{front.get('updated', front.get('started','—'))} | {nxt} | [{path.name}]({rel}) |"
        )

    open_files = [p for p in session_files() if parse_front_matter(read(p)).get("status") == "open"]
    lines += ["", "## Open sessions", ""]
    if open_files:
        for path in sorted(open_files, key=lambda p: p.stat().st_mtime, reverse=True):
            front = parse_front_matter(read(path))
            lines.append(
                f"- **{PEOPLE.get(front.get('person','?'), front.get('person','?'))}** — "
                f"{front.get('task','?')} — updated {front.get('updated','?')} — "
                f"[{path.name}]({path.relative_to(SESSIONS).as_posix()})"
            )
    else:
        lines.append("- none")

    lines += ["", "## Active claims and files", ""]
    if open_files:
        lines += ["| Task | Person | Updated | Files declared | Overlap? |", "|---|---|---|---|---|"]
        task_counts: dict[str, int] = {}
        for path in open_files:
            front = parse_front_matter(read(path))
            task_counts[front.get("task", "?")] = task_counts.get(front.get("task", "?"), 0) + 1
        for path in sorted(open_files, key=lambda p: p.stat().st_mtime, reverse=True):
            front = parse_front_matter(read(path))
            task = front.get("task", "?")
            files = front.get("files", "") or "_not declared — add with `note --files`_"
            flag = "**two workers**" if task_counts.get(task, 0) > 1 else "no"
            lines.append(
                f"| `{task}` | {PEOPLE.get(front.get('person','?'), front.get('person','?'))} | "
                f"{front.get('updated','?')} | {files.replace('|', '/')[:140]} | {flag} |"
            )
    else:
        lines.append("- no open session")

    free = [r for r in rows if r["status"] == "[ ]"]
    lines += ["", "## Unclaimed tasks", ""]
    if free:
        for row in free:
            lines.append(f"- `{row['id']}` (D{row['day'].lstrip('D')}) — {row['task']} — owner {row['owner']}")
    else:
        lines.append("- none")

    blocked = [r for r in rows if r["status"] == "[!]"]
    lines += ["", "## Blocked tasks", ""]
    if blocked:
        for row in blocked:
            lines.append(f"- `{row['id']}` — {row['task']} — worker {row['worker']}")
    else:
        lines.append("- none")

    lines += [
        "",
        "## How to continue someone else",
        "",
        "1. Read their latest log (link above), then `python scripts/session.py resume <X>`.",
        "2. Claim or help; if you take over, run `takeover` with a reason (see `CONTRIBUTING.md` §5).",
        "3. Keep the owner in the tracker; put yourself in **Worker**.",
        "",
    ]
    return "\n".join(lines)


def regenerate_board() -> None:
    SESSIONS.mkdir(parents=True, exist_ok=True)
    write(BOARD, render_board())


def cmd_board(_: argparse.Namespace) -> int:
    regenerate_board()
    print(f"Board regenerated: {BOARD.relative_to(ROOT)}")
    print(BOARD.read_text(encoding="utf-8"))
    return 0


def cmd_resume(args: argparse.Namespace) -> int:
    who = args.person or getattr(args, "person_pos", "")
    if not who:
        raise SystemExit("Which person? `python scripts/session.py resume H` (H, Y, B or N)")
    key = person_key(who)
    regenerate_board()
    print(f"# Resume — {PEOPLE[key]} ({key})")
    print()
    print(f"Board: {BOARD.relative_to(ROOT)}")
    print()
    print("## Your last three sessions")
    files = sorted(session_files(key), key=lambda p: p.stat().st_mtime, reverse=True)[:3]
    if not files:
        print("- none yet")
    for path in files:
        front = parse_front_matter(read(path))
        print(f"- {front.get('started','?')} · {front.get('task','?')} · {front.get('status','?')} · {path.name}")
        nxt = section_text(read(path), "Next")
        if nxt:
            print(f"  next: {nxt[:220]}")
    print()
    print("## Every member's latest handoff")
    for other, name in PEOPLE.items():
        path = latest(other)
        if not path:
            print(f"- **{name}**: no session yet")
            continue
        front = parse_front_matter(read(path))
        nxt = section_text(read(path), "Next") or "not written"
        print(f"- **{name}** ({front.get('task','?')}, {front.get('status','?')}): {nxt[:240]}")
    print()
    print("## Free tasks you can claim now")
    free = [r for r in tracker_rows() if r["status"] == "[ ]"]
    if not free:
        print("- none")
    for row in free[:12]:
        print(f"- `{row['id']}` D{row['day'].lstrip('D')} — {row['task']} — {row['deliverable']}")
    print()
    print("Start with: `python scripts/session.py start --person "
          f"{key} --task <T-ID> --goal \"...\"`")
    return 0


def update_tracker(task: str, worker: str | None = None, status: str | None = None,
                   evidence: str | None = None) -> bool:
    if not TRACKER.exists():
        return False
    lines = read(TRACKER).splitlines()
    changed = False
    for index, line in enumerate(lines):
        if not TASK_RE.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] != task:
            continue
        if len(cells) < 8:
            continue
        if worker:
            cells[4] = worker
        if status:
            cells[5] = status
        if evidence:
            suffix = f"; {evidence}" if cells[7] and cells[7] != "—" else evidence
            cells[7] = suffix
        lines[index] = "| " + " | ".join(cells) + " |"
        changed = True
    if changed:
        write(TRACKER, "\n".join(lines) + "\n")
    return changed


def cmd_takeover(args: argparse.Namespace) -> int:
    key = person_key(args.person)
    previous = person_key(args.sender)
    task = args.task.upper()
    rows = {row["id"]: row for row in tracker_rows()}
    if task not in rows:
        raise SystemExit(f"{task} is not in plan/TRACKER.md")
    if previous == key:
        raise SystemExit("Takeover must be by a different person.")

    existing = latest(key, open_only=True)
    if existing:
        path = existing
        text = read(path)
    else:
        path = new_session(key, task, f"Takeover of {task} from {PEOPLE[previous]}")
        text = read(path)
    text = section_append(
        text,
        "Log",
        f"- {iso(now_utc())}: takeover of `{task}` from **{PEOPLE[previous]}** ({previous}). "
        f"Reason: {args.reason.strip()}",
    )
    text = section_append(text, "Blockers", "- _takeover recorded; current blocker: see previous log_")
    text = set_front_matter(text, updated=iso(now_utc()), status="open", task=task)
    write(path, text)
    update_tracker(task, worker=key, status="[~]", evidence=f"takeover {previous}->{key} {now_utc().date()}")
    regenerate_board()
    print(f"Takeover recorded in {path.relative_to(ROOT)}")
    print(f"Tracker {task}: worker {key}, status [~], owner kept as {rows[task]['owner']}.")
    print("Credit both people in the final Appendix E.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Session continuity for the TRW repository.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("start", help="start a session")
    p.add_argument("--person", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--goal", required=True)
    p.add_argument("--branch", default="")
    p.add_argument("--files", default="", help="comma-separated paths you expect to touch")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("note", help="append a timestamped note")
    p.add_argument("--person", required=True)
    p.add_argument("--text", required=True)
    p.add_argument("--files", default="", help="add paths to the claim")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("block", help="mark the open session blocked")
    p.add_argument("--person", required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--who", default="")
    p.set_defaults(func=cmd_block)

    p = sub.add_parser("handoff", help="close the session and write the handoff")
    p.add_argument("--person", required=True)
    p.add_argument("--task", default="")
    p.add_argument("--done", required=True)
    p.add_argument("--next", required=True)
    p.add_argument("--not-done", default="")
    p.add_argument("--files", default="")
    p.add_argument("--evidence", default="")
    p.add_argument("--blockers", default="")
    p.add_argument("--minutes", type=int)
    p.add_argument("--area", default="")
    p.add_argument("--verified-by", default="")
    p.set_defaults(func=cmd_handoff)

    p = sub.add_parser("resume", help="print what a person should do next")
    p.add_argument("person_pos", nargs="?", default="", help="H, Y, B or N")
    p.add_argument("--person", default="")
    p.set_defaults(func=cmd_resume)

    p = sub.add_parser("board", help="regenerate sessions/HANDOFF.md")
    p.set_defaults(func=cmd_board)

    p = sub.add_parser("takeover", help="record a takeover and update the tracker")
    p.add_argument("--person", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--from", dest="sender", required=True)
    p.add_argument("--reason", required=True)
    p.set_defaults(func=cmd_takeover)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
