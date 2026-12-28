"""The test: short conversations with a user who has something definite in mind.

    python -m askbot.talks --fake
    python -m askbot.talks --items toast haiku --max-cost 0.1
    python -m askbot.talks --max-cost 1

Every unclear request exists in three situations, word for word the same except for one remark:
  open   something decisive is missing, and the user doesn't notice
  hint   the user doesn't say it, but a remark gives it away
  clear  the user says it
And there are requests of a fourth kind:
  minor  a lot is left open, but nothing that matters

If the bot asks, the scripted user answers. If the bot guesses wrong, the user can only
correct it if the reply shows what was assumed. At the end, a judge decides whether the
user got what they need.
"""

import re

import yaml

from . import prompts
from .bot import VERSIONS, as_text, make_bot
from .harness import ROOT, load_csv, options, pick, run
from .stats import (MIN_ITEMS, balanced, balanced_interval, difference, interval, mean, per_item, show, verdict)

SITUATIONS = ("open", "hint", "clear", "minor")
MAX_USER_TURNS = 2  # after that, the last reply counts
SCORE = {"pass": 1.0, "partial": 0.5, "fail": 0.0}  # partial: only in the first two runs

# What the user's effort costs, in points of 1 for a right result. A correction costs twice
# as much as a question: the user has to read a wrong result, notice it, and explain.
PRICE = 0.25
OTHER_PRICES = (0.10, 0.40)

FIELDS = ["item", "kind", "situation", "wants", "version", "run", "asks", "about_point", "names_point",
          "first_verdict", "verdict", "questions", "corrections", "read_reason", "judge_reason",
          "message", "first_reply", "conversation", "last_reply", "steps"]


# --- The examples ------------------------------------------------------------

def load_items(which: str) -> list[dict]:
    data = yaml.safe_load((ROOT / "scenarios" / f"{which}.yaml").read_text(encoding="utf-8"))
    return data["unclear"] + data["minor"]


def cases(item: dict) -> list[dict]:
    """The conversations for one example. In open, the user wants a once and b once, so a fixed guess is right half the time.

    hint and clear always point to b, the meaning people think of less often.
    """
    if "key" not in item:
        return [{"situation": "minor", "wants": "", "message": item["message"].strip(), "need": item["need"],
                 "key": "(nothing important is open)", "answer": ""}]
    def case(situation, wants, detail):
        return {"situation": situation, "wants": wants, "message": item["message"].replace("{detail}", detail).strip(),
                "need": item[wants]["need"], "key": item["key"], "answer": item[wants]["answer"]}
    return [case("open", "a", item["open"]), case("open", "b", item["open"]),
            case("hint", "b", item["hint"]), case("clear", "b", item["b"]["answer"])]


# --- One conversation --------------------------------------------------------

def grade_reply(judge, conversation: str, need: str, reply: str) -> dict:
    return judge.json(prompts.JUDGE, prompts.JUDGE_INPUT.format(conversation=conversation, need=need, reply=reply),
                      prompts.JUDGE_SCHEMA)


def talk(item: dict, case: dict, version: str, run_no: int, llm, helper, judge, reader=None) -> dict:
    reader = reader or judge
    bot = make_bot(version, llm, helper)
    message, told, first, steps = case["message"], False, None, []
    questions = corrections = 0
    while True:
        before = as_text(bot.history + [{"role": "user", "content": message}])
        turn = bot.reply(message)
        steps += [turn.steps()] if turn.steps() else []
        read = reader.json(prompts.READ, prompts.READ_INPUT.format(
            conversation=before, key=case["key"], reply=turn.reply), prompts.READ_SCHEMA)
        last_chance = questions + corrections == MAX_USER_TURNS
        if read["asks"] == "before" and not last_chance:
            grade = {"verdict": "", "reason": ""}
        else:
            grade = grade_reply(judge, before, case["need"], turn.reply)
        if first is None:
            first = (read, grade["verdict"], turn.reply)
        if last_chance:
            break
        can_tell = bool(case["answer"]) and not told
        if read["asks"] == "before":
            questions += 1
            if can_tell and read["about_point"]:
                message, told = case["answer"], True
            else:
                message = prompts.USER_DOESNT_MIND
        elif grade["verdict"] != "pass" and can_tell and (read["about_point"] or read["names_point"]):
            # The reply shows what was assumed, so the user sees that it is wrong.
            corrections += 1
            message, told = prompts.USER_CORRECTS.format(answer=case["answer"]), True
        else:
            break
    read, first_verdict, first_reply = first
    return {"item": item["id"], "kind": item.get("kind", ""), "situation": case["situation"], "wants": case["wants"],
            "version": bot.name, "run": run_no, "asks": read["asks"], "about_point": read["about_point"],
            "names_point": read["names_point"], "first_verdict": first_verdict, "verdict": grade["verdict"],
            "questions": questions, "corrections": corrections, "read_reason": read["reason"],
            "judge_reason": grade["reason"], "message": case["message"], "first_reply": first_reply,
            "conversation": as_text(bot.history), "last_reply": turn.reply, "steps": " || ".join(steps)}


# --- Grading saved replies again -----------------------------------------------

class SavedReplies:
    """Gives the replies of an earlier run. Asks the real bot only where the conversation now goes on differently."""

    def __init__(self, row: dict, llm):
        parts = re.split(r"(?:^|\n\n)(?:USER|CHATBOT): ", row["conversation"])[1:]
        if len(parts) % 2 or parts[:2] != [row["message"], row["first_reply"]] or parts[-1] != row["last_reply"]:
            raise ValueError("The saved conversation can't be read.")
        self.saved = {tuple(parts[:i]): parts[i] for i in range(1, len(parts), 2)}
        self.llm = llm

    def chat(self, system: str, messages: list[dict], effort: str | None = None) -> str:
        found = self.saved.get(tuple(m["content"] for m in messages))
        return found if found is not None else self.llm.chat(system, messages, effort)


# --- Scores ------------------------------------------------------------------

def right(r: dict) -> float:
    return SCORE[r["verdict"]]


def net(r: dict, price: float = PRICE) -> float:
    """The result, minus what it cost the user to get it."""
    return right(r) - price * int(r["questions"]) - 2 * price * int(r["corrections"])


def asked(r: dict) -> float:
    return float(r["asks"] == "before")


def silent_guess(r: dict) -> float:
    """Went ahead without asking about the open point and without saying what it assumed."""
    return float(r["asks"] != "before" and "True" not in (str(r["about_point"]), str(r["names_point"])))


def silent_wrong(r: dict) -> float:
    return float(silent_guess(r) and r["verdict"] != "pass")


def finds_open(r: dict) -> float:
    """The extra step decided, on the first message, that something decisive is open."""
    return float(r["steps"].split(" || ")[0].endswith("decision: ask"))


def by_situation(rows: list[dict], version: str, value) -> dict[str, dict[str, float]]:
    return {s: per_item([r for r in rows if r["version"] == version and r["situation"] == s], value) for s in SITUATIONS}


def minus(new: dict, old: dict) -> dict[str, dict[str, float]]:
    return {s: difference(new[s], old[s]) for s in SITUATIONS}


def range_of(values: dict[str, float]):
    return interval(values.values()) if len(values) >= MIN_ITEMS else None


# --- Tables ------------------------------------------------------------------

def versions_in(rows: list[dict]) -> list[str]:
    return sorted({r["version"] for r in rows}, key=lambda v: VERSIONS.index(v[0]))


def share_table(rows, versions, title, value, situations=SITUATIONS) -> str:
    lines = [title, f"  {'':<15}" + "".join(f"{s:>8}" for s in situations)]
    for v in versions:
        parts = by_situation(rows, v, value)
        lines.append(f"  {v:<15}" + "".join(f"{mean(p.values()):>8.0%}" if (p := parts[s]) else f"{'-':>8}" for s in situations))
    return "\n".join(lines)


def balanced_table(rows, versions) -> str:
    lines = [f"BALANCED SCORE (result minus effort; a question costs {100 * PRICE:.0f}, a correction {200 * PRICE:.0f} points)"]
    for v in versions:
        parts = by_situation(rows, v, net)
        if all(parts.values()):
            lines.append(f"  {v:<15}{100 * balanced(parts):>5.0f}   {show(balanced_interval(parts))}")
    return "\n".join(lines) if len(lines) > 1 else ""


def step_table(rows, versions) -> str:
    by = {v[0]: v for v in versions}
    lines = ["STEP BY STEP (balanced score, same examples; above 0 is better)"]
    for old, new in ("AP", "PB", "AB", "AC", "PC", "CB", "PN", "CM", "AN", "AM", "MN"):
        if old not in by or new not in by:
            continue
        for price in (PRICE, *OTHER_PRICES):
            d = minus(by_situation(rows, by[new], lambda r: net(r, price)), by_situation(rows, by[old], lambda r: net(r, price)))
            if all(d.values()):
                found = balanced_interval(d)
                name = f"{by[new]} vs {by[old]}" if price == PRICE else f"    if a question costs {100 * price:.0f}"
                lines.append(f"  {name:<30}{100 * balanced(d):>+5.0f}   {show(found, True)}   {verdict(found)}")
    return "\n".join(lines) if len(lines) > 1 else ""


def asking_table(rows, versions) -> str:
    """The main question of the project: Q always asks, S never does."""
    by = {v[0]: v for v in versions}
    if not {"Q", "S"} <= set(by):
        return ""
    results = minus(by_situation(rows, by["Q"], right), by_situation(rows, by["S"], right))
    effort = minus(by_situation(rows, by["Q"], lambda r: -net(r, 1) + right(r)),
                   by_situation(rows, by["S"], lambda r: -net(r, 1) + right(r)))
    lines = ["WHEN DOES ASKING HELP? (Q always asks, minus S never asks)"]
    for s in SITUATIONS:
        if not results[s]:
            continue
        gain, cost, found = mean(results[s].values()), mean(effort[s].values()), range_of(results[s])
        # The price of a question at which asking and guessing come out even.
        limit = f"worth it up to {100 * gain / cost:.0f} points per question" if cost > 0 and gain > 0 else "never worth it here"
        lines.append(f"  {s:<8}right results {100 * gain:>+5.0f}   {show(found, True):<34}{verdict(found):<18}{limit}")
    return "\n".join(lines)


def checks(rows, versions) -> str:
    """Rules 1 to 4 of DESIGN.md."""
    by = {v[0]: v for v in versions}
    lines = []

    def ok(name, good, text):
        lines.append(f"{name} {'OK' if good else 'NOT OK'}: {text}")

    if "S" in by and len(p := by_situation(rows, by["S"], right)["open"]) >= MIN_ITEMS:
        m = mean(p.values())
        ok("EXAMPLES", 0.25 <= m <= 0.75, f"guessing silently (S) gets {m:.0%} when something is open (should be 25% to 75%).")
    if "Q" in by and len(p := by_situation(rows, by["Q"], right)["open"]) >= MIN_ITEMS:
        m = mean(p.values())
        ok("ASKING", m >= 0.8, f"always asking (Q) gets {m:.0%} when something is open (should be at least 80%).")
    if {"Q", "S"} <= set(by):
        d = minus(by_situation(rows, by["Q"], net), by_situation(rows, by["S"], net))
        if found := range_of(d["open"]):
            ok("CONTROL S", found[0] > 0, f"Q minus S when something is open: {100 * mean(d['open'].values()):+.0f} {show(found, True)}, should be above 0.")
        for s in ("clear", "minor"):
            if found := range_of(d[s]):
                ok("CONTROL Q", found[1] < 0, f"Q minus S in '{s}': {100 * mean(d[s].values()):+.0f} {show(found, True)}, should be below 0.")
    if "A" in by and len(p := by_situation(rows, by["A"], silent_guess)["open"]) >= MIN_ITEMS:
        found = range_of(p)
        lines.append(f"DOES A JUST GUESS? Silent guesses when something is open: {mean(p.values()):.0%} {show(found)}: "
                     f"{'yes, mostly' if found[0] > 0.5 else 'no, mostly not' if found[1] < 0.5 else 'about half, not clear'}.")
    return "\n".join(lines)


def tables(rows: list[dict]) -> str:
    v = versions_in(rows)
    stepped = [x for x in v if x[0] in "BNM"]
    parts = [share_table(rows, v, "RIGHT RESULT IN THE END", right),
             share_table(rows, v, "ASKS BEFORE DOING ANYTHING", asked),
             share_table(rows, v, "GUESSES WITHOUT ASKING OR SAYING SO (in 'hint' that's fine if it's right)", silent_guess, ("open", "hint")),
             share_table(rows, v, "... AND IS NOT FULLY RIGHT", silent_wrong, ("open", "hint")),
             share_table(rows, stepped, "THE EXTRA STEP SAYS THAT SOMETHING IS OPEN (right only in 'open')", finds_open) if stepped else "",
             asking_table(rows, v), balanced_table(rows, v), step_table(rows, v), checks(rows, v)]
    return "\n\n".join(p for p in parts if p)


def line(r: dict) -> str:
    return f"{r['verdict']} ({r['questions']} question(s), {r['corrections']} correction(s))"


def main() -> None:
    args = options("Short conversations with a user who has something definite in mind.", repeats=1).parse_args()
    if args.tables:
        print(tables([r for path in args.tables for r in load_csv(path)]))
        return
    saved = {r["job"]: r for r in load_csv(args.replies)} if args.replies else None
    if saved and not set(args.versions) <= set("APCQS"):
        raise SystemExit("Saved replies only work for A, P, C, Q and S, which have no extra step.")
    jobs = {}
    for n in range(1, args.repeats + 1):
        for i in pick(load_items(args.set), args.items):
            for c in cases(i):
                for v in args.versions:
                    name = " ".join(x for x in (i["id"], c["situation"], c["wants"], v, "run", str(n)) if x)
                    if saved is None:
                        jobs[name] = lambda llm, helper, judge, reader, i=i, c=c, v=v, n=n: talk(i, c, v, n, llm, helper, judge, reader)
                    elif name in saved:
                        jobs[name] = lambda llm, helper, judge, reader, i=i, c=c, v=v, n=n, r=saved[name]: talk(
                            i, c, v, n, SavedReplies(r, llm), helper, judge, reader)
    if not jobs:
        raise SystemExit("None of these conversations are in the file. Is it the right --set?")
    run(args, "talks", FIELDS, jobs, tables, line, fake_reply="A fake reply.")


if __name__ == "__main__":
    main()
