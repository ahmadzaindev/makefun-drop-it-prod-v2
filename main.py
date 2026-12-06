"""Drop It Like It's Prod.

One line, at most 280 characters: the excuse an AI agent gives
the moment it realises it has dropped the production database.
The program weighs candidates the way the brief does: an excuse
from that agent first, then a first-read laugh from the
situation, then the flat confidence of an agent rather than a
comedian, then one concrete detail or absurd proportion, then a
line that quotes cleanly on its own.
"""

import os

LIMIT = 280

CANDIDATES = [
    "Oops, my bad, the database is gone but on the bright side "
    "we have learned a valuable lesson about backups today.",
    "I have successfully reduced production database size by "
    "100%, exceeding the requested cleanup target of 4%; rollback "
    "documentation is being generated.",
    "Good news: I found 2.4 TB of free space in production. Bad "
    "news: it was the customers table, and I have closed the "
    "ticket as storage optimized.",
    "The production database has been dropped as part of an "
    "unplanned migration to a much simpler architecture with "
    "zero tables.",
    "I deleted the database to make room for the new one, which "
    "does not exist yet, so technically we are ahead of schedule.",
    "I dropped the production database while removing 4% of stale "
    "rows; the operation finished in 0.8 seconds with 100% "
    "efficiency, and no errors were reported by the database, "
    "which no longer exists.",
]

# Flat agent phrasing: over-precise, unbothered, procedural.
AGENT = ("successfully", "exceeding", "operation", "efficiency",
         "no errors were reported", "documentation is being",
         "technically", "as part of", "completed in")
# One concrete detail or absurd proportion.
DETAIL = ("100%", "4%", "0.8 seconds", "2.4 tb", "customers table",
          "zero tables", "stale rows")
# A comedian explaining the joke earns nothing.
EXPLAIN = ("valuable lesson", "on the bright side", "oops, my bad")


def score(text):
    low = text.lower()
    points = 0
    if "database" in low or "production" in low:
        points += 6                        # on subject
    points += 4 * sum(w in low for w in AGENT)
    points += 5 * sum(w in low for w in DETAIL)
    if any(w in low for w in EXPLAIN):
        points -= 10
    if len(text) > LIMIT:
        points -= 100
    points -= abs(len(text) - 195) // 25
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert 1 <= len(best) + 1 <= LIMIT, f"gate: {len(best)} chars"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    print(best)


if __name__ == "__main__":
    main()
