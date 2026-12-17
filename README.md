# Vector Databases vs. Relational and NoSQL Databases

**A comparative study for high-dimensional semantic search**

| | |
|---|---|
| **Course** | Technical Report Writing in Computer Science |
| **Group** | Yohannes · Hayredin · Bemnet · Nahom |
| **Sprint** | Day 1 Mon 14 Dec 2026 → Day 7 Sun 20 Dec 2026 |
| **Submission target** | Sunday 20 December 2026, 23:59 (confirm the exact time with the instructor) |
| **Repository** | <https://github.com/Hayredin950/trw-vector-db-study> (public) |
| **Citation style** | IEEE |
| **Report length** | 6,000–8,000 words excluding references and appendices (confirm the rubric) |

This repository is the single source of truth for the report, the benchmark, the sources and the
work record. It is designed so that **any member can resume any other member's work on any machine**
without needing that person's laptop, chat history or uncommitted files. Everything needed to
continue is committed here.

> **The one rule that outranks the rest:** no claim enters the report without a source or a
> measurement. A number that cannot be traced to a citation or to a run in `results/` is not a
> result. See [`CONTRIBUTING.md`](CONTRIBUTING.md) §5 and [`sources/evidence-map.md`](sources/evidence-map.md).

---

## Start here

Read these five files, in this order. Ten minutes.

| # | File | Why |
|---|---|---|
| 1 | [`CONTRIBUTING.md`](CONTRIBUTING.md) | where files go, how work is claimed and handed over, what never enters the repo |
| 2 | [`GLOSSARY.md`](GLOSSARY.md) | the words the plan uses |
| 3 | [`STATUS.md`](STATUS.md) | what is done, what is in progress, what is blocked |
| 4 | [`plan/TRACKER.md`](plan/TRACKER.md) | every task, owner, backup, day and evidence |
| 5 | [`sessions/HANDOFF.md`](sessions/HANDOFF.md) | where each person stopped and what to do next |

Then open today's file in [`plan/sprint/`](plan/sprint/). Day 1 is `D1.md`; Day 7 is `D7.md`.

## Resume on a new machine

```bash
git clone https://github.com/Hayredin950/trw-vector-db-study.git
cd trw-vector-db-study
./scripts/bootstrap.sh "Your Name" "you@example.com"
python scripts/session.py resume H        # H, Y, B or N
python scripts/sync.py status             # ahead/behind, open claims, file overlaps
```

`resume` prints the latest handoff from every member, your own last session, and the next unclaimed
tasks. You do **not** need anyone's local session data: the logs are in `sessions/` and the plan is
in `plan/`.

## If two people worked on the same thing

The repository is designed for overlap, not against it. Claims and declared files make overlap
visible; branches are unique per person; work is pushed early. If `origin/main` moved while you were
away, `python scripts/sync.py sync` backs up your branch, merges, and — if it conflicts — writes a
packet with both sides instead of discarding one. The decision rules (keep both when complementary,
keep the higher evidence tier when competing, never average contradictory measurements) are in
[`sessions/CONFLICT-PLAYBOOK.md`](sessions/CONFLICT-PLAYBOOK.md). **Never force-push.**

## Repository map

| Path | What lives there | Canonical? |
|---|---|---|
| `README.md` | this entry point | yes |
| `CONTRIBUTING.md` | the rules | yes |
| `AGENTS.md` | the operating checklist for a new member or an AI agent | yes |
| `STATUS.md` | the current state and blockers | yes |
| `DECISIONS.md` | why choices were made, open questions, conflicts | yes |
| `GLOSSARY.md` | one meaning per term | yes |
| `plan/` | the 7-day sprint, the single tracker, the day files | yes |
| `sessions/` | per-person, per-session handoff logs; the live board | yes |
| `contributions/` | append-only ledger of who did what | yes |
| `docs/` | research dossiers, method, report chapters | yes |
| `sources/` | verified references, verification log, claim-to-source map | yes |
| `data/` | dataset provenance, URLs, checksums, licences (data itself is not committed) | yes |
| `benchmark/` | harness, adapters, configs, Docker environment | yes |
| `results/` | raw runs (immutable) and processed tables | yes |
| `figures/` | generated figures and their scripts | yes |
| `scripts/` | bootstrap, checks, session tool, report build | yes |
| `sources/original-brief/` | the two planning files supplied at the start, read-only | archive |

## The four contributors

| Member | GitHub | Default accountability | Backup |
|---|---|---|---|
| **Yohannes** | [@jov1523](https://github.com/jov1523) | integration, Chapters 1 and 8, abstract, pgvector runs | Hayredin |
| **Hayredin** | [@Hayredin950](https://github.com/Hayredin950) | repository, literature, Chapters 2 and 3, references, MongoDB | Bemnet |
| **Bemnet** | [@varus860](https://github.com/varus860) | benchmark harness, Chapters 4 and 5, Qdrant and FAISS | Nahom |
| **Nahom** | [@nahoom-sh](https://github.com/nahoom-sh) | analysis, Chapters 6 and 7, figures, MongoDB/Redis support | Yohannes |

**Accountability is not a lock.** Anyone may help with, claim or take over any task. The tracker
records the owner and the current worker; the handoff log records every takeover. Credit follows
the work actually done. See [`CONTRIBUTING.md`](CONTRIBUTING.md) §6.

## What "done" means

A task is done when **all five** are true:

1. the deliverable exists at the path named in the tracker;
2. it is in the named format;
3. every factual claim has a citation or a measured result;
4. the evidence path or commit is in the tracker and the contribution log;
5. `python scripts/check_repo.py` prints `PASS`.

A report section additionally needs its reviewer sign-off in `docs/report/README.md`, and the
reference list must resolve (see `sources/verification-log.md`).

## The first decision

The original 21-day plan and the 61-component section list are preserved read-only in
[`sources/original-brief/`](sources/original-brief/). The one-week sprint in [`plan/`](plan/) is the
plan of record. The reasoning is in [`DECISIONS.md`](DECISIONS.md) D-001 and D-002.

## Contact

Project lead: **Hayredin** · <hayredin.950@gmail.com> · GitHub [@Hayredin950](https://github.com/Hayredin950)

Do not send credentials by chat or commit them. Each member uses their own GitHub account; see
[`CONTRIBUTING.md`](CONTRIBUTING.md) §10.
