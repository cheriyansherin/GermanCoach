#!/usr/bin/env python3
"""Compute Irene's automatic progress numbers from the repo.

Usage: python3 scripts/metrics.py [YYYY-MM-DD]   (default: today)

Reads vocab/leitner.md and the sessions/YYYY-MM-DD.md file names, then prints
a Markdown block to paste into progress/metrics.md ("Auto numbers").
"""
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = date(2026, 12, 7)          # roadmap Week 1
EXAM = date(2027, 4, 15)           # placeholder until the exact day is booked


def parse_leitner():
    rows = []
    for line in (ROOT / "vocab/leitner.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or not cells[4].isdigit():
            continue
        due = datetime.strptime(cells[5], "%d.%m.%Y").date()
        rows.append({"word": cells[0], "box": int(cells[4]), "due": due})
    return rows


def session_dates():
    out = []
    for p in (ROOT / "sessions").glob("*.md"):
        try:
            out.append(datetime.strptime(p.stem, "%Y-%m-%d").date())
        except ValueError:
            pass
    return sorted(set(out))


def streaks(days, today):
    current = 0
    d = today if today in days else today - timedelta(days=1)
    while d in days:
        current += 1
        d -= timedelta(days=1)
    best = run = 0
    prev = None
    for d in days:
        run = run + 1 if prev and d - prev == timedelta(days=1) else 1
        best = max(best, run)
        prev = d
    return current, best


def main():
    today = datetime.strptime(sys.argv[1], "%Y-%m-%d").date() if len(sys.argv) > 1 else date.today()
    words = parse_leitner()
    days = session_dates()
    boxes = {b: sum(1 for w in words if w["box"] == b) for b in range(1, 6)}
    due = [w for w in words if w["due"] <= today]
    overdue = [w for w in due if w["due"] < today]
    cur, best = streaks(set(days), today)
    since_start = (today - START).days + 1
    week = min(max((today - START).days // 7 + 1, 1), 18)
    in_box3_plus = sum(boxes[b] for b in (3, 4, 5))

    print(f"_Auto numbers as of {today:%d.%m.%Y} (python3 scripts/metrics.py)_\n")
    print("| Metric | Value |")
    print("|---|---|")
    print(f"| Roadmap week | {week} of 16 (+2 buffer) |")
    print(f"| Days to exam (~{EXAM:%d.%m.%Y}) | {(EXAM - today).days} |")
    print(f"| Study days | {len(days)} of {since_start} since {START:%d.%m.} ({len(days) * 100 // since_start}%) |")
    print(f"| Current streak / best | {cur} / {best} days |")
    print(f"| Last session | {days[-1]:%d.%m.%Y} |" if days else "| Last session | none |")
    print(f"| Words in system | {len(words)} |")
    print(f"| Leitner boxes 1·2·3·4·5 | {boxes[1]} · {boxes[2]} · {boxes[3]} · {boxes[4]} · {boxes[5]} |")
    print(f"| Words known (Box 3+) | {in_box3_plus} |")
    print(f"| Due today | {len(due)} ({len(overdue)} overdue) |")


if __name__ == "__main__":
    main()
