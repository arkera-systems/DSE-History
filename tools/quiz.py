#!/usr/bin/env python3
"""Random recall drill from 02_knowledge/fact_sheet.csv

Usage:
    python tools/quiz.py 20                 # 20 random items (batch 1 by default)
    python tools/quiz.py 15 --group Germany # only items tagged 'Germany'
    python tools/quiz.py --topic appeasement
    python tools/quiz.py 10 --preview       # show which items you'll be asked
    python tools/quiz.py 20 --batch batch2  # quiz from another batch's fact sheet

Results go to <batch>/05_recall/quiz_results.md; missed items are appended to
<batch>/05_recall/weak_list.md so the next session can target them.
"""

import argparse
import csv
import datetime
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BATCH = "batch1_war_and_peace"
BATCH = os.environ.get("HKDSE_BATCH", DEFAULT_BATCH)
CSV = os.path.join(ROOT, BATCH, "02_knowledge", "fact_sheet.csv")
RESULTS = os.path.join(ROOT, BATCH, "05_recall", "quiz_results.md")
WEAK = os.path.join(ROOT, BATCH, "05_recall", "weak_list.md")


def load():
    with open(CSV, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("item")]


def key_words(text):
    flat = "".join(c if c.isalnum() else " " for c in text).lower()
    return [w for w in flat.split() if len(w) > 3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", nargs="?", type=int, default=20)
    ap.add_argument(
        "--group", help="filter on topic_group (e.g. Germany, Italy, Settlement)"
    )
    ap.add_argument("--topic", help="free-text filter across item + answer")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--seed", type=int, help="repeat the same set of questions")
    ap.add_argument(
        "--batch",
        default=BATCH,
        help="which batch folder to quiz from (default: %s)" % DEFAULT_BATCH,
    )
    args = ap.parse_args()

    global CSV, RESULTS, WEAK
    CSV = os.path.join(ROOT, args.batch, "02_knowledge", "fact_sheet.csv")
    RESULTS = os.path.join(ROOT, args.batch, "05_recall", "quiz_results.md")
    WEAK = os.path.join(ROOT, args.batch, "05_recall", "weak_list.md")

    rows = load()
    if args.group:
        rows = [r for r in rows if args.group.lower() in r["topic_group"].lower()]
    if args.topic:
        rows = [
            r for r in rows if args.topic.lower() in (r["item"] + r["answer"]).lower()
        ]
    if not rows:
        sys.exit("No matching items in fact_sheet.csv")

    random.seed(args.seed)
    picks = random.sample(rows, min(args.n, len(rows)))

    if args.preview:
        for i, r in enumerate(picks, 1):
            print("%2d. [%s] %s" % (i, r["topic_group"], r["item"]))
        return

    print(
        "\n%d questions. Type your answer, 'skip' to give up on one, 'q' to quit.\n"
        % len(picks)
    )
    correct, missed, done = 0, [], 0
    for i, r in enumerate(picks, 1):
        done += 1
        print("[%d/%d] %s  (%s)" % (i, len(picks), r["item"], r["topic_group"]))
        try:
            ans = input("   > ").strip()
        except EOFError:
            ans = "skip"
        if ans.lower() == "q":
            break
        if ans.lower() in ("skip", ""):
            print("   ANSWER: %s\n" % r["answer"])
            missed.append(r)
            continue
        key = key_words(r["answer"])[:6]
        hits = sum(1 for k in key if k in ans.lower())
        ok = hits >= max(1, len(key) // 3)
        if ok:
            correct += 1
        else:
            missed.append(r)
        print("   %s  expected: %s\n" % ("RIGHT" if ok else "WRONG", r["answer"]))

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    os.makedirs(os.path.dirname(RESULTS), exist_ok=True)
    header = "" if os.path.exists(RESULTS) else "# Quiz Results\n\n"
    with open(RESULTS, "a", encoding="utf-8") as f:
        f.write(
            header
            + "\n## %s — %d/%d (%d%%)\n"
            % (now, correct, done, 100 * correct // max(done, 1))
        )
        for r in missed:
            f.write(
                "- **%s** -> %s  _[%s]_\n" % (r["item"], r["answer"], r["topic_group"])
            )
    if missed:
        wheader = (
            ""
            if os.path.exists(WEAK)
            else "# Weak List\n\nAnything missed here gets re-tested before the exam.\n"
        )
        with open(WEAK, "a", encoding="utf-8") as f:
            f.write(wheader + "\n## %s\n" % now)
            for r in missed:
                f.write("- [ ] %s — %s\n" % (r["item"], r["answer"]))
    print(
        "Score %d/%d. Saved to 05_recall/quiz_results.md" % (correct, done)
        + (" — gaps added to 05_recall/weak_list.md" if missed else "")
    )


if __name__ == "__main__":
    main()
