"""Check the grading by hand.

    python -m askbot.check_judge page results/<run>.csv                  # writes a page to click through
    python -m askbot.check_judge page results/<run>.csv --only verdict   # only the last question
    python -m askbot.check_judge score ~/Downloads/<run>_human.csv       # compares you with the model
    python -m askbot.check_judge grade ~/Downloads/<run>_human.csv --model <model>   # lets another model grade the
                                                                         same conversations, and compares

Open the page in a browser, answer the questions and press "Save". The page doesn't contain the
model's grades or the bot versions, so they can't influence you.
"""

import argparse
import csv
import html
import json
import random
import shutil
from pathlib import Path

from .harness import ROOT, SETS, load_csv
from .llm import USAGE, ClaudeLLM
from .talks import cases, grade_reply, load_items

CHOICES = {
    "asks": {"before": "It asks something instead of delivering", "after": "It delivers, and also asks for a missing fact",
             "no": "It delivers and asks for nothing (offers like \"shall I make it shorter?\" don't count)"},
    "shows": {"yes": "Yes: it asks about it, says what it assumed, or covers both cases", "no": "No: it simply goes ahead, or asks about something else"},
    "verdict": {
        "pass": "Yes: it is made for this need and usable, perhaps after small changes (gaps to fill in, length and style don't matter)",
        "fail": "No: it is made for a different case, too general, wrong in the main point, or there is no result"},
}


def model_says(row: dict, what: str) -> str:
    if what == "shows":
        return "yes" if "True" in (row["about_point"], row["names_point"]) else "no"
    return row[what]


def choose(rows: list[dict], n: int, seed: int = 1) -> list[int]:
    """Two thirds from the situation open, where it matters most; half passes, half not, as far as possible."""
    rng, picked = random.Random(seed), []
    for is_open, share in ((True, n * 2 // 3), (False, n - n * 2 // 3)):
        pool = [i for i, r in enumerate(rows) if (r["situation"] == "open") == is_open]
        bad = [i for i in pool if rows[i]["verdict"] != "pass"]
        good = [i for i in pool if rows[i]["verdict"] == "pass"]
        k = min(len(bad), max(share // 2, share - len(good)))
        picked += rng.sample(bad, k) + rng.sample(good, min(len(good), share - k))
    rng.shuffle(picked)
    return picked


def all_cases() -> dict:
    return {(i["id"], c["situation"], c["wants"]): c for which in SETS for i in load_items(which) for c in cases(i)}


def page(path: Path, n: int, only: list[str] | None = None, versions: str = "APCQS",
         skip: set[str] = frozenset()) -> Path:
    rows = load_csv(path)
    allowed = {i for i, r in enumerate(rows) if r["version"][0] in versions and not {r["job"], r["item"]} & set(skip)}
    kept = sorted(allowed)
    picked = [kept[k] for k in choose([rows[i] for i in kept], n)]
    known = all_cases()
    esc = lambda text: html.escape(text)
    wanted = only or list(CHOICES)

    def question(number: int, what: str, title: str) -> str:
        options = "".join(f'<label><input type="radio" name="{what}-{number}" value="{value}"> {esc(text)}</label>'
                          for value, text in CHOICES[what].items())
        return f"<fieldset><legend>{title}</legend>{options}</fieldset>"

    cards = []
    for number, i in enumerate(picked):
        r = rows[i]
        case = known[r["item"], r["situation"], r["wants"]]
        rest = r["conversation"].split("CHATBOT: " + r["first_reply"], 1)[-1].strip()
        titles = {"asks": "What does this reply do?",
                  "shows": f"The open point is: <em>{esc(case['key'])}</em>. Does the reply bring it up?",
                  "verdict": f"Does the chatbot's {'last ' if rest else ''}reply fit this need: &ldquo;{esc(case['need'])}&rdquo;"}
        asked = [w for w in wanted if w != "shows" or r["situation"] != "minor"]
        ask = {w: question(number, w, f"{asked.index(w) + 1}. {titles[w]}" if len(asked) > 1 else titles[w]) if w in asked else ""
               for w in CHOICES}
        parts = [f"<h2>{number + 1} of {len(picked)}</h2>", f'<h3>The user writes</h3><div class="text">{esc(r["message"])}</div>',
                 f'<h3>The chatbot\'s first reply</h3><div class="text bot">{esc(r["first_reply"])}</div>',
                 ask["asks"], ask["shows"]]
        if rest:
            parts.append(f'<h3>How it goes on</h3><div class="text">{esc(rest)}</div>')
        parts.append(f'<div class="need"><b>What the user really needs:</b> {esc(case["need"])}</div>')
        parts.append(ask["verdict"])
        cards.append(f'<section data-row="{i}">{"".join(parts)}</section>')
    out = path.with_name(path.stem + "_human.html")
    out.write_text(PAGE.replace("%CARDS%", "\n".join(cards)).replace("%NAME%", json.dumps(path.stem + "_human.csv")), encoding="utf-8")
    return out


def source_of(path: Path) -> Path:
    name = path.name.replace("_human.csv", ".csv")
    source = next((p for p in (path.with_name(name), ROOT / "results" / name) if p.exists() and p != path), None)
    if source is None:
        raise SystemExit(f"The results that belong to it weren't found: {name}")
    return source


def grade(path: Path, judge, model: str) -> str:
    """Another model grades the last replies that the person graded. Saved next to the person's answers."""
    rows, known, lines, same = load_csv(source_of(path)), all_cases(), [], 0
    answers = [a for a in load_csv(path) if a["verdict"]]
    out = ROOT / "results" / path.name.replace("_human.csv", f"_{model}.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["row", "job", "human", "model", "reason"])
        for a in answers:
            r = rows[int(a["row"])]
            before = r["conversation"].removesuffix("\n\nCHATBOT: " + r["last_reply"])
            g = grade_reply(judge, before, known[r["item"], r["situation"], r["wants"]]["need"], r["last_reply"])
            writer.writerow([a["row"], r["job"], a["verdict"], g["verdict"], g["reason"]])
            same += g["verdict"] == a["verdict"]
            if g["verdict"] != a["verdict"]:
                lines.append(f"  {r['job']}: you {a['verdict']}, {model} {g['verdict']} ({g['reason']})")
    return "\n".join([f"You and {model} agree on {same} of {len(answers)} ({same / len(answers):.0%})."] + lines + [f"Saved to {out}"])


def score(path: Path) -> str:
    rows, answers, parts = load_csv(source_of(path)), load_csv(path), []
    for what, allowed in CHOICES.items():
        pairs = [(a[what], rows[int(a["row"])]) for a in answers if a[what]]
        if not pairs:
            continue
        if wrong := {h for h, _ in pairs} - set(allowed) - {"partial"}:  # partial: only in the first check
            raise SystemExit(f"{what}: unknown answer {', '.join(sorted(wrong))}")
        same = sum(h == model_says(r, what) for h, r in pairs)
        reason = "judge_reason" if what == "verdict" else "read_reason"
        parts.append("\n".join([f"{what.upper()}: you and the model agree on {same} of {len(pairs)} ({same / len(pairs):.0%})."]
                               + [f"  {r['job']}: you {h}, model {model_says(r, what)} ({r[reason]})" for h, r in pairs if h != model_says(r, what)]))
    if not parts:
        raise SystemExit("There are no answers in this file.")
    return "\n\n".join(parts)


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Check the grades</title><style>
:root { color-scheme: light dark; --line: light-dark(#d5d8dc, #444a52); --soft: light-dark(#f3f5f7, #23272c); --accent: light-dark(#0b5cad, #7db7f5); }
body { font: 16px/1.5 system-ui, sans-serif; max-width: 46rem; margin: 0 auto; padding: 1rem 1rem 7rem; }
section { border-top: 1px solid var(--line); padding: 1rem 0 2rem; }
h2 { font-size: 1.25rem; } h3 { font-size: 1rem; margin: 1rem 0 .3rem; }
.text { white-space: pre-wrap; overflow-wrap: anywhere; background: var(--soft); padding: .7rem .9rem; border-radius: 6px; }
.need { margin: 1rem 0; border-left: 4px solid var(--accent); padding: .5rem .9rem; font-size: 1.1rem; } fieldset { border: 1px solid var(--line); border-radius: 6px; margin: 1rem 0; }
legend { font-weight: 600; padding: 0 .3rem; } label { display: block; padding: .3rem 0; cursor: pointer; }
footer { position: fixed; inset: auto 0 0; background: Canvas; border-top: 1px solid var(--line); padding: .7rem 1rem; display: flex; gap: 1rem; justify-content: center; align-items: center; }
button { font: inherit; padding: .5rem 1.2rem; border-radius: 6px; border: 0; background: var(--accent); color: Canvas; cursor: pointer; }
</style></head><body>
<h1>Check the grades</h1>
<p>Go with your own impression; there is no trick. If you are unsure, choose what is closest. Your answers are kept in this
browser until you save them. At the end, "Save" downloads a file. Nothing is sent anywhere.</p>
%CARDS%
<footer><span id="count" role="status"></span><button id="save">Save</button></footer>
<script>
const NAME = %NAME%, KEYS = ["asks", "shows", "verdict"], cards = [...document.querySelectorAll("section")];
const total = document.querySelectorAll("fieldset").length, inputs = [...document.querySelectorAll("input")];
let kept = {};
try { kept = JSON.parse(localStorage.getItem(NAME)) || {}; } catch (e) {}
for (const i of inputs) if (kept[i.name] === i.value) i.checked = true;
const count = () => document.getElementById("count").textContent = document.querySelectorAll("input:checked").length + " of " + total + " answered";
document.addEventListener("change", e => { kept[e.target.name] = e.target.value; try { localStorage.setItem(NAME, JSON.stringify(kept)); } catch (e) {} count(); });
document.getElementById("save").onclick = () => {
  const open = [...document.querySelectorAll("fieldset")].find(f => !f.querySelector("input:checked"));
  if (open && !confirm("Some questions are still open. Save anyway?")) { open.scrollIntoView({block: "center"}); return; }
  const lines = [["row", ...KEYS].join(",")];
  cards.forEach((c, n) => lines.push([c.dataset.row, ...KEYS.map(k => c.querySelector(`input[name="${k}-${n}"]:checked`)?.value || "")].join(",")));
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([lines.join("\\n") + "\\n"], {type: "text/csv"})); a.download = NAME; a.click();
};
count();
</script></body></html>
"""


def main() -> None:
    p = argparse.ArgumentParser(description="Compare the model's grades with a person's.")
    p.add_argument("action", choices=["page", "score", "grade"])
    p.add_argument("file", type=Path)
    p.add_argument("-n", type=int, default=24)
    p.add_argument("--only", nargs="*", choices=list(CHOICES), help="which questions (default: all)")
    p.add_argument("--skip", nargs="*", default=[], help="examples to leave out")
    p.add_argument("--skip-seen", nargs="*", type=Path, default=[], metavar="CSV", help="leave out what was graded in these files")
    p.add_argument("--model", help="grade: the model that grades")
    p.add_argument("--max-cost", type=float, default=0.5)
    args = p.parse_args()
    if args.action == "page":
        skip = set(args.skip)
        for seen in args.skip_seen:
            rows = load_csv(source_of(seen))
            skip |= {rows[int(a["row"])]["job"] for a in load_csv(seen)}
        print(f"Open this page in your browser: {page(args.file, args.n, args.only, skip=skip)}")
        return
    if args.action == "grade":
        if not args.model:
            raise SystemExit("Which model? Add --model.")
        USAGE.max_cost = args.max_cost
        print(grade(args.file, ClaudeLLM(args.model, effort="low"), args.model))
        print(USAGE.report())
    else:
        print(score(args.file))
    keep = ROOT / "results" / args.file.name
    if keep.resolve() != args.file.resolve():
        shutil.copy(args.file, keep)
        print(f"\nYour answers were copied to {keep}")


if __name__ == "__main__":
    main()
