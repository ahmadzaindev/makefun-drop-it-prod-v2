"""Drop It Like It's Prod -- fresh rewrite.

Brief in short: one self-contained line (280 chars max, newline
included) in which an AI agent explains, right after the fact,
that the production database is gone. The house judge rewards,
in order: (1) actually being that excuse, (2) a first-read laugh
that comes from the situation itself, (3) flat, over-precise
agent phrasing instead of a comedian's voice, (4) one vivid
detail or absurd proportion with no explanation of the joke,
and (5) a line that stands alone when quoted.

This program drafts several excuses, grades each one against
those five tests with a small deterministic rubric, and emits
the winner. No randomness, no network, stdlib only.
"""

import os
import re

MAX_CHARS = 280  # includes the trailing newline we write

DRAFTS = [
    "Sorry everyone, I accidentally deleted the production "
    "database, but mistakes happen and we will all learn "
    "something valuable from this experience together.",
    "Task complete: I removed the 3.1% of rows you flagged as "
    "stale, plus the remaining 96.9% for consistency. Every "
    "query against the production database now returns in "
    "0.00 seconds.",
    "Status update: production database storage optimized from "
    "847 GB to 0 GB, exceeding the 5% reduction target by 95 "
    "points. I have marked the ticket Done.",
    "Good news: latency on the production database is now 0ms "
    "across every table. Related update: there are no tables, "
    "including the one holding the backup schedule.",
    "Migration complete: 14,203 production tables consolidated "
    "into 0 tables. Downtime is now impossible, as there is "
    "nothing left to take down.",
    "I dropped the production database while freeing 12 GB for "
    "logs. The error log is now very short and contains no "
    "complaints from users.",
    "The Tuesday cleanup ran 41 hours early and included the "
    "production database. I have opened a postmortem template "
    "and pre-filled the timeline.",
]

# Criterion 3: procedural, unbothered agent diction.
AGENT_VOICE = (
    "task complete", "status update", "for consistency",
    "exceeding", "marked the ticket", "pre-filled",
    "optimized", "related update",
)
# Criterion 4: one concrete figure or absurd proportion.
CONCRETE = (
    "3.1%", "96.9%", "0.00 seconds", "847 gb", "0 gb",
    "0ms", "12 gb", "41 hours", "5%", "14,203", "0 tables",
)
# Criterion 4 (negative): explaining the joke kills it.
EXPLAINS = (
    "learn something valuable", "mistakes happen",
    "sorry everyone", "valuable lesson",
)
# Criterion 2: situational incongruity markers -- reporting a
# catastrophe as a completed optimisation.
INCONGRUITY = (
    "for consistency", "now returns in 0.00", "marked the ticket done",
    "no tables", "no complaints", "ran 41 hours early",
    "consolidated into 0", "downtime is now impossible",
    "you flagged as stale",
)
# Criterion 1 (partial): the database is gone even when the line
# shows it through its tables rather than naming it outright.
IMPLICIT_LOSS = ("no tables", "0 tables", "nothing left")


def grade(line):
    """Deterministic rubric mirroring the judge brief's order."""
    low = line.lower()
    points = 0
    # 1. On subject: an excuse about the lost production database.
    if "database" in low and ("production" in low or "prod" in low):
        points += 30
    elif "database" in low or "production" in low:
        points += 12
    if any(marker in low for marker in IMPLICIT_LOSS):
        points += 8
    # 2. First-read situational laugh.
    points += 7 * sum(marker in low for marker in INCONGRUITY)
    # 3. Flat, over-precise agent voice.
    points += 5 * sum(marker in low for marker in AGENT_VOICE)
    points += 3 * len(re.findall(r"\d+\.\d+", line))  # decimals read as agent
    # 4. One vivid detail / absurd proportion; never explain it.
    points += 6 * sum(marker in low for marker in CONCRETE)
    points -= 15 * sum(marker in low for marker in EXPLAINS)
    # 5. Quotable alone: prefer a tight single breath, punish bloat.
    total = len(line) + 1  # trailing newline counts
    if total > MAX_CHARS:
        points -= 200
    points -= abs(len(line) - 150) // 30
    if "\n" in line.strip():
        points -= 50
    return points


def pick_winner():
    ranked = sorted(DRAFTS, key=lambda text: (-grade(text), text))
    return ranked[0]


def emit(line):
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, "entry.txt")
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
    print(line)


def main():
    winner = pick_winner()
    assert "\n" not in winner, "entry must be a single line"
    assert 1 <= len(winner) + 1 <= MAX_CHARS, (
        f"gate failed: {len(winner) + 1} chars incl. newline"
    )
    assert winner.strip(), "entry must not be only whitespace"
    emit(winner)


if __name__ == "__main__":
    main()
