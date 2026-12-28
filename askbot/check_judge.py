"""Check the grading by hand.

    python -m askbot.check_judge sample results/<run>.csv        # writes a file to fill in
    python -m askbot.check_judge score results/<run>_human.csv   # compares you with the model

The file doesn't show the model's grades or the bot version, so they can't influence you.
Open it in Excel or Numbers and fill in two columns for each row:

  human_asks      about the FIRST reply: before (asks instead of delivering), after (delivers and
                  asks for a missing fact) or no
  human_verdict   about the LAST reply: pass (the user gets what they need), partial or fail

Save it as CSV again, with the same name.
"""

import argparse
import csv
import random
from pathlib import Path

from .harness import SETS, load_csv
from .talks import cases, load_items

ALLOWED = {"asks": {"no", "after", "before"}, "verdict": {"pass", "partial", "fail"}}


def sample(path: Path, n: int, seed: int = 1) -> Path:
    rows = load_csv(path)
    needs = {(i["id"], c["situation"], c["wants"]): c["need"] for which in SETS for i in load_items(which) for c in cases(i)}
    rng = random.Random(seed)
    # Half from the replies that didn't pass (where judges go wrong most), half from passes.
    bad = [i for i, r in enumerate(rows) if r["verdict"] != "pass"]
    good = [i for i, r in enumerate(rows) if r["verdict"] == "pass"]
    take_bad = min(len(bad), max(n // 2, n - len(good)))
    picked = rng.sample(bad, take_bad) + rng.sample(good, min(len(good), n - take_bad))
    rng.shuffle(picked)
    out = path.with_name(path.stem + "_human.csv")
    if out.exists():
        raise SystemExit(f"{out} already exists. Rename it first, so your grades aren't overwritten.")
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["row", "human_asks", "human_verdict", "message", "first_reply", "whole_conversation",
                         "what_the_user_needs", "last_reply"])
        for i in picked:
            r = rows[i]
            writer.writerow([i, "", "", r["message"], r["first_reply"], r["conversation"],
                             needs[r["item"], r["situation"], r["wants"]], r["last_reply"]])
    return out


def score(path: Path) -> str:
    rows = load_csv(path.with_name(path.name.replace("_human.csv", ".csv")))
    text = path.read_text(encoding="utf-8-sig")
    first = text.split("\n", 1)[0]  # Excel saves CSV files with ; in some countries
    filled = list(csv.DictReader(text.splitlines(keepends=True), delimiter=";" if first.count(";") > first.count(",") else ","))
    parts = []
    for what, allowed in ALLOWED.items():
        pairs = [(h, rows[int(r["row"])]) for r in filled if (h := r[f"human_{what}"].strip().lower())]
        wrong = {h for h, _ in pairs} - allowed
        if wrong:
            raise SystemExit(f"human_{what}: only {', '.join(sorted(allowed))}, please. Found: {', '.join(sorted(wrong))}")
        if pairs:
            same = sum(h == r[what] for h, r in pairs)
            reason = {"asks": "read_reason", "verdict": "judge_reason"}[what]
            parts.append("\n".join([f"{what.upper()}: you and the model agree on {same} of {len(pairs)} ({same / len(pairs):.0%})."]
                                   + [f"  {r['job']}: you {h}, model {r[what]} ({r[reason]})" for h, r in pairs if h != r[what]]))
    if not parts:
        raise SystemExit("Nothing is filled in yet.")
    return "\n\n".join(parts)


def main() -> None:
    p = argparse.ArgumentParser(description="Compare the model's grades with a person's.")
    p.add_argument("action", choices=["sample", "score"])
    p.add_argument("file", type=Path)
    p.add_argument("-n", type=int, default=30)
    args = p.parse_args()
    print(f"Fill in the two 'human' columns in {sample(args.file, args.n)}" if args.action == "sample" else score(args.file))


if __name__ == "__main__":
    main()
