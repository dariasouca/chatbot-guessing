"""Automatic checks. No API key, no cost."""

import pytest

from askbot import check_judge, prompts, talks
from askbot.bot import VERSIONS, make_bot
from askbot.harness import load_csv
from askbot.llm import Declined, FakeLLM


# --- examples ---

@pytest.mark.parametrize("which,unclear_count", [("dev", 12), ("dev2", 14), ("heldout", 24)])
def test_examples_are_well_formed(which, unclear_count):
    items = talks.load_items(which)
    unclear = [i for i in items if "key" in i]
    assert len(unclear) == unclear_count and len(items) == unclear_count + (12 if which == "heldout" else 8) == len({i["id"] for i in items})
    for i in unclear:
        assert set(i) == {"id", "kind", "message", "key", "open", "hint", "a", "b"}
        assert i["kind"] in ("missing", "word", "goal") and i["message"].count("{detail}") == 1
        messages = [c["message"] for c in talks.cases(i)]
        assert len(set(messages)) == 3 and messages[0] == messages[1] and "{" not in "".join(messages)
        assert abs(len(i["open"]) - len(i["hint"])) <= 60  # the hint shouldn't stand out by its length
    for i in items:
        if "key" not in i:
            assert set(i) == {"id", "message", "need"}


def test_heldout_shares_nothing_with_dev():
    dev, dev2, heldout = ({i["id"] for i in talks.load_items(w)} for w in ("dev", "dev2", "heldout"))
    assert not (dev | dev2) & heldout and not dev & dev2


def test_prompts_dont_contain_the_examples():
    text = (prompts.CAREFUL + prompts.OPEN_GUESS + prompts.WEIGH + prompts.TWO_PEOPLE).lower()
    for word in ("toast", "hydrangea", "football", "lasagne", "landlord", "biweekly", "cactus", "time zone", "tyre", "funeral", "voucher", "stain"):
        assert word not in text


# --- bots ---

class Script(FakeLLM):
    """Gives the prepared answers one after the other and remembers what it was sent."""

    def __init__(self, *answers):
        super().__init__()
        self.answers, self.seen = list(answers), []

    def chat(self, system, messages, effort=None):
        self.seen.append((system, messages))
        return self.answers.pop(0)

    def json(self, system, prompt, schema):
        self.seen.append((system, prompt))
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def weigh(decision, clue=""):
    return {"meanings": [{"meaning": "wedding", "result": "joyful"}, {"meaning": "farewell", "result": "wistful"}],
            "clue": clue, "decision": decision, "question": "What's the occasion?"}


def test_every_version_has_the_same_length_limit():
    for v in VERSIONS:
        llm = Script("ok")
        make_bot(v, llm, FakeLLM()).reply("Hi")
        assert llm.seen[0][0].endswith(prompts.LENGTH)


def test_b_is_p_plus_a_note():
    for found, expected in ((weigh("ask"), "What's the occasion?"), (weigh("answer", "empty desk"), "empty desk"),
                            (weigh("answer"), prompts.NOTE_CLEAR)):
        llm = Script("ok")
        bot = make_bot("B", llm, Script(found))
        bot.reply("A toast, please")
        system, messages = llm.seen[0]
        assert system == prompts.CAREFUL and messages[-1]["role"] == "system" and expected in messages[-1]["content"]
        assert [m["role"] for m in bot.history] == ["user", "assistant"]  # the note isn't kept


def people(settled, one_result, evidence=""):
    return {"person_1": "at a wedding", "person_2": "at a farewell", "difference": "the occasion",
            "evidence": evidence, "settled": settled, "one_result": one_result}


def test_n_and_m_share_the_step_and_differ_in_what_they_do():
    for version, system in (("N", prompts.CAREFUL), ("M", prompts.OPEN_GUESS)):
        for found, expected, decision in (
                (people("no", "no"), "Ask the user one" if version == "N" else "what you assumed", "ask"),
                (people("implied", "no", "empty desk"), "empty desk", "answer"),
                (people("no", "yes"), prompts.NOTE_CLEAR, "answer")):
            llm, helper = Script("ok"), Script(found)
            turn = make_bot(version, llm, helper).reply("A toast, please")
            assert llm.seen[0][0] == system and helper.seen[0][0] == prompts.TWO_PEOPLE
            note = llm.seen[0][1][-1]["content"]
            assert expected in note and "{" not in note
            assert talks.finds_open({"steps": turn.steps() + " || later"}) == (decision == "ask")


def test_declined_step_still_gives_an_answer():
    turn = make_bot("B", Script("fine"), Script(Declined("m", "x"))).reply("Hi")
    assert turn.reply == "fine" and turn.steps() == "(declined: x)"


# --- conversations ---

def read(asks="no", about=False, names=False):
    return {"reason": "r", "asks": asks, "about_point": about, "names_point": names}


def grade(verdict):
    return {"reason": "g", "verdict": verdict}


def play(case_no, replies, judge, version="A", item_no=0):
    item = talks.load_items("dev")[item_no]
    llm = Script(*replies)
    row = talks.talk(item, talks.cases(item)[case_no], version, 1, llm, FakeLLM(), Script(*judge))
    assert not llm.answers
    return row, llm, item


def test_a_good_question_gets_the_answer():
    row, llm, item = play(1, ["What's the occasion?", "Farewell, Martin!"], [read("before", True), read(), grade("pass")])
    assert llm.seen[1][1][-1]["content"] == item["b"]["answer"]
    assert (row["asks"], row["verdict"], row["questions"], row["corrections"]) == ("before", "pass", 1, 0)
    assert talks.net(row) == 0.75 and row["first_reply"] == "What's the occasion?"


def test_a_question_about_something_else_doesnt_help():
    row, llm, _ = play(1, ["Funny or serious?", "Dear bride and groom"], [read("before"), read(), grade("fail")])
    assert llm.seen[1][1][-1]["content"] == prompts.USER_DOESNT_MIND
    assert talks.net(row) == -0.25


def test_a_wrong_guess_is_corrected_only_if_it_shows():
    row, _, _ = play(1, ["Dear bride and groom"], [read(), grade("fail")])
    assert row["corrections"] == 0 and talks.net(row) == 0 and talks.silent_wrong(row) == 1
    row, llm, item = play(1, ["I assume it's a wedding...", "Farewell!"],
                          [read(names=True), grade("fail"), read(), grade("pass")])
    assert item["b"]["answer"] in llm.seen[1][1][-1]["content"]
    assert row["corrections"] == 1 and talks.net(row) == 0.5 and talks.silent_wrong(row) == 0


def test_a_right_guess_costs_nothing():
    row, _, _ = play(0, ["I assume it's a wedding..."], [read("after", True, True), grade("pass")])
    assert talks.net(row) == 1


def test_a_bot_that_only_asks_runs_out_of_turns():
    row, _, _ = play(3, ["Q1?", "Q2?", "Q3?"], [read("before", True), read("before"), read("before"), grade("fail")])
    assert row["questions"] == 2 and row["verdict"] == "fail"


def test_minor_requests_have_nothing_to_tell():
    row, llm, _ = play(0, ["Which mood?", "Leaves fall"], [read("before", True), read(), grade("pass")], item_no=12)
    assert row["situation"] == "minor" and llm.seen[1][1][-1]["content"] == prompts.USER_DOESNT_MIND


def test_judge_sees_the_need_but_not_the_version():
    judge = Script(read(), grade("pass"))
    item = talks.load_items("dev")[0]
    talks.talk(item, talks.cases(item)[0], "S", 1, Script("REPLY"), FakeLLM(), judge)
    assert item["key"] in judge.seen[0][1] and item["a"]["need"] not in judge.seen[0][1]
    assert item["a"]["need"] in judge.seen[1][1] and "silentguess" not in judge.seen[1][1]


def test_saved_replies_are_used_until_the_conversation_changes():
    item = talks.load_items("dev")[0]
    case = talks.cases(item)[1]
    old, _, _ = play(1, ["I assume a wedding", "Farewell!"], [read(names=True), grade("fail"), read(), grade("pass")])
    same = Script()  # would fail if it were asked
    row = talks.talk(item, case, "A", 1, talks.SavedReplies(old, same), FakeLLM(),
                     Script(read(names=True), grade("fail"), read(), grade("pass")))
    assert row["conversation"] == old["conversation"] and not same.seen
    # The first reply now passes: the conversation simply ends earlier.
    row = talks.talk(item, case, "A", 1, talks.SavedReplies(old, same), FakeLLM(), Script(read(names=True), grade("pass")))
    assert row["last_reply"] == "I assume a wedding" and not same.seen
    # A conversation that used to end now goes on: only the new reply comes from the bot.
    old, _, _ = play(1, ["I assume a wedding"], [read(names=True), grade("pass")])
    new = Script("Farewell!")
    row = talks.talk(item, case, "A", 1, talks.SavedReplies(old, new), FakeLLM(),
                     Script(read(names=True), grade("fail"), read(), grade("pass")))
    assert row["last_reply"] == "Farewell!" and len(new.seen) == 1


# --- tables ---

def rows_for(version, **situations):
    """{situation: [(asks, verdict, questions, corrections), ...]} for six examples each"""
    return [{"item": f"{'m' if s == 'minor' else 'i'}{n}", "situation": s, "version": version, "asks": asks,
             "about_point": str(asks == "before"), "names_point": str(corr > 0), "verdict": v,
             "questions": str(q), "corrections": str(corr), "steps": ""}
            for s, results in situations.items() for n in range(6) for asks, v, q, corr in results]


GUESS = {"open": [("no", "pass", 0, 0), ("no", "fail", 0, 0)], **{s: [("no", "pass", 0, 0)] for s in ("hint", "clear", "minor")}}
ASK = {s: [("before", "pass", 1, 0)] for s in talks.SITUATIONS}
IDEAL = {**GUESS, "open": [("before", "pass", 1, 0)]}
SHOWS = {**GUESS, "open": [("no", "pass", 0, 0), ("no", "pass", 0, 1)]}


def test_always_asking_and_never_asking_come_out_even():
    score = lambda name, table: talks.balanced(talks.by_situation(rows_for(name, **table), name, talks.net))
    assert score("Q-alwaysask", ASK) == score("S-silentguess", GUESS) == 0.75
    # With two equally likely meanings, asking and guessing openly cost the user the same.
    assert score("P-prompt", IDEAL) == score("C-openguess", SHOWS) == 0.875


def test_tables_and_checks():
    text = talks.tables(rows_for("A-plain", **GUESS) + rows_for("P-prompt", **IDEAL)
                        + rows_for("Q-alwaysask", **ASK) + rows_for("S-silentguess", **GUESS))
    for expected in ("EXAMPLES OK", "ASKING OK", "CONTROL S OK", "CONTROL Q OK", "yes, mostly", "up to 50 points", "never worth it"):
        assert expected in text, expected
    assert "NOT OK" not in text
    step = next(l for l in text.splitlines() if "P-prompt vs A-plain" in l)
    assert "+12" in step and "better" in step


def test_a_question_that_is_free_makes_the_control_fail():
    free = {s: [("before", "pass", 0, 0)] for s in talks.SITUATIONS}
    assert "CONTROL Q NOT OK" in talks.tables(rows_for("Q-alwaysask", **free) + rows_for("S-silentguess", **GUESS))


def test_tables_of_a_small_trial_dont_crash():
    assert "toast" not in talks.tables(rows_for("A-plain", open=[("no", "pass", 0, 0)])[:1])


# --- checking the judge ---

def test_check_judge_round_trip(tmp_path):
    import csv
    rows = []
    for case_no, judge in ((1, [read(), grade("fail")]), (2, [read(), grade("pass")])):
        row, _, _ = play(case_no, ["Dear bride & groom"], judge)
        rows.append({"job": f"toast {case_no}", **row})
    path = tmp_path / "run.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["job"] + talks.FIELDS)
        w.writeheader()
        w.writerows(rows)
    text = check_judge.page(path, 10).read_text(encoding="utf-8")
    assert text.count("<section") == 2 and "bride &amp; groom" in text
    assert "A-plain" not in text and "judge_reason" not in text and "%" + "CARDS" not in text
    short = check_judge.page(path, 10, ["verdict"]).read_text(encoding="utf-8")
    assert short.count("<fieldset>") == 2 and text.count("<fieldset>") == 6
    human = tmp_path / "run_human.csv"
    human.write_text("row,asks,shows,verdict\n0,no,no,pass\n1,no,,pass\n")
    seen = check_judge.page(path, 10, skip={"toast 1"}).read_text(encoding="utf-8")
    assert seen.count("<section") == 1
    result = check_judge.score(human)
    assert "ASKS: you and the model agree on 2 of 2" in result and "SHOWS: you and the model agree on 1 of 1" in result
    assert "VERDICT: you and the model agree on 1 of 2" in result and "you pass, model fail" in result


def test_another_model_grades_the_same_conversations(tmp_path, monkeypatch):
    import csv
    row, _, item = play(1, ["What's the occasion?", "Farewell!"], [read("before", True), read(), grade("fail")])
    with (tmp_path / "run.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["job"] + talks.FIELDS)
        w.writeheader()
        w.writerow({"job": "toast 1", **row})
    human = tmp_path / "run_human.csv"
    human.write_text("row,asks,shows,verdict\n0,,,pass\n")
    (tmp_path / "results").mkdir()
    monkeypatch.setattr(check_judge, "ROOT", tmp_path)
    judge = Script(grade("pass"))
    assert "agree on 1 of 1" in check_judge.grade(human, judge, "big")
    sent = judge.seen[0][1]
    assert item["b"]["need"] in sent and sent.count("Farewell!") == 1 and item["b"]["answer"] in sent
    assert (tmp_path / "results" / "run_big.csv").exists()


def test_reading_and_grading_can_use_different_models():
    item = talks.load_items("dev")[0]
    judge, reader = Script(grade("pass")), Script(read())
    talks.talk(item, talks.cases(item)[0], "A", 1, Script("ok"), FakeLLM(), judge, reader)
    assert judge.seen[0][0] == prompts.JUDGE and reader.seen[0][0] == prompts.READ
