#!/usr/bin/env python3
"""Log a finished block into 00_plan/progress_tracker.csv

Usage:
    python tools/log_session.py 3 70 4 "appeasement reasons; Munich consequences" "source drill: 1938 cartoon"
Or run with no arguments for an interactive version.
Pass --batch NAME to log into another batch's tracker (default: batch1_war_and_peace).
"""
import csv, os, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BATCH = "batch1_war_and_peace"
BATCH = os.environ.get("HKDSE_BATCH", DEFAULT_BATCH)
if "--batch" in sys.argv:  # pop --batch NAME from argv before positional parsing
    i = sys.argv.index("--batch")
    BATCH = sys.argv[i + 1]
    del sys.argv[i:i + 2]
TRACK = os.path.join(ROOT, BATCH, "00_plan", "progress_tracker.csv")
LOG = os.path.join(ROOT, BATCH, "00_plan", "session_log.md")


def main():
    with open(TRACK, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())
    by_block = {r["block"]: r for r in rows}

    if len(sys.argv) >= 2:
        block, actual, rating = sys.argv[1], sys.argv[2], sys.argv[3]
        gaps = sys.argv[4] if len(sys.argv) > 4 else ""
        nxt = sys.argv[5] if len(sys.argv) > 5 else ""
    else:
        for r in rows:
            print("  block %s: %s (planned %s min)" % (r["block"], r["topic"], r["planned_min"]))
        block = input("Block number: ").strip()
        actual = input("Actual minutes spent: ").strip()
        rating = input("Self-rating 1-5: ").strip()
        gaps = input("Top gaps (short): ").strip()
        nxt = input("Next action: ").strip()

    r = by_block.get(block)
    if not r:
        sys.exit("No block '%s' in the tracker." % block)
    r["actual_min"], r["self_rating_1to5"] = actual, rating
    r["top_3_gaps"], r["next_action"] = gaps, nxt
    planned = int(r["planned_min"]) if r["planned_min"].isdigit() else 0
    if planned and actual.isdigit():
        r["exit_test_passed_y_n"] = "y" if int(actual) >= planned * 0.8 else "n (short on time)"

    with open(TRACK, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("\n## %s — Block %s: %s\nDid: %s min (planned %s)\nGaps found: %s\nNext: %s\n"
                % (stamp, block, r["topic"], actual, planned, gaps or "-", nxt or "-"))
    print("Logged block %s — %s min, rating %s. Tracker + session log updated." % (block, actual, rating))


if __name__ == "__main__":
    main()
