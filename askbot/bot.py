"""The chatbots compared in this project (see DESIGN.md).

A  PlainBot(BASE)          an ordinary assistant
P  PlainBot(CAREFUL)       the same, told when to ask and when not to
B  WeighBot                P + WEIGH: lists the possible meanings, then decides
N  TwoPeopleBot(ask)       P + a step that imagines two people sending the same message; asks if they differ
C  PlainBot(OPEN_GUESS)    never stops to ask, but says what it assumed
Q  PlainBot(ALWAYS_ASK)    control: always asks first
M  TwoPeopleBot(show)      C + the same step as N; shows its guess instead of asking
S  PlainBot(SILENT_GUESS)  control: always guesses and doesn't say so
"""

from dataclasses import dataclass, field

from . import prompts
from .llm import Declined


@dataclass
class Turn:
    """What happened in one message, so it can be shown or tested."""

    reply: str
    weigh: dict = field(default_factory=dict)  # what the extra step found (versions B, N, M)
    declined: str = ""  # set if the API declined the extra step

    def steps(self) -> str:
        """For the results file."""
        if self.declined or not self.weigh:
            return self.declined
        w = self.weigh
        if "person_1" in w:
            return (f"{w['person_1']} <-> {w['person_2']} | difference: {w['difference']} | settled: {w['settled']} "
                    f"({w['evidence'] or 'nothing'}) | one result: {w['one_result']} | decision: {'ask' if is_open(w) else 'answer'}")
        parts = [f"{m['meaning']} -> {m['result']}" for m in w["meanings"]]
        return " | ".join(parts + [f"clue: {w['clue'] or 'none'}", f"decision: {w['decision']}"])


def as_text(history: list[dict]) -> str:
    names = {"user": "USER", "assistant": "CHATBOT"}
    return "\n\n".join(f"{names[m['role']]}: {m['content']}" for m in history) or "(empty)"


class PlainBot:
    def __init__(self, llm, system: str, name: str):
        self.llm = llm
        self.system = system
        self.name = name
        self.history: list[dict] = []

    def reply(self, message: str) -> Turn:
        return Turn(self._answer(message))

    def _answer(self, message: str, note: str = "") -> str:
        messages = self.history + [{"role": "user", "content": message}]
        if note:
            # A system message at the end: only for this reply, and not from the user.
            messages.append({"role": "system", "content": note})
        answer = self.llm.chat(self.system, messages)
        self.history += [{"role": "user", "content": message}, {"role": "assistant", "content": answer}]
        return answer


class WeighBot(PlainBot):
    """Version B: think about the possible meanings first, then ask or answer."""

    def __init__(self, llm, helper):
        super().__init__(llm, prompts.CAREFUL, "B-weigh")
        self.helper = helper

    def reply(self, message: str) -> Turn:
        try:
            weigh = self.helper.json(prompts.WEIGH, prompts.WEIGH_INPUT.format(
                conversation=as_text(self.history), message=message), prompts.WEIGH_SCHEMA)
            return Turn(self._answer(message, make_note(weigh)), weigh)
        except Declined as e:  # answer without the extra step, but leave a trace
            return Turn(self._answer(message), declined=f"(declined: {e.category or 'not given'})")


def make_note(weigh: dict) -> str:
    if weigh["decision"] == "ask":
        listed = "\n".join(f"- {m['meaning']}: {m['result']}" for m in weigh["meanings"])
        return prompts.NOTE_ASK.replace("{meanings}", listed).replace("{question}", weigh["question"])
    if weigh["clue"]:
        return prompts.NOTE_CLUE.replace("{clue}", weigh["clue"])
    return prompts.NOTE_CLEAR


class TwoPeopleBot(PlainBot):
    """Versions N and M: could two people with different needs have sent this?"""

    def __init__(self, llm, helper, show: bool):
        super().__init__(llm, prompts.OPEN_GUESS if show else prompts.CAREFUL, "M-twoshow" if show else "N-twoask")
        self.helper = helper
        self.show = show

    def reply(self, message: str) -> Turn:
        try:
            found = self.helper.json(prompts.TWO_PEOPLE, prompts.WEIGH_INPUT.format(
                conversation=as_text(self.history), message=message), prompts.TWO_PEOPLE_SCHEMA)
            return Turn(self._answer(message, two_people_note(found, self.show)), found)
        except Declined as e:
            return Turn(self._answer(message), declined=f"(declined: {e.category or 'not given'})")


def is_open(found: dict) -> bool:
    """The program decides, not the model."""
    return found["settled"] == "no" and found["one_result"] == "no"


def two_people_note(found: dict, show: bool) -> str:
    if is_open(found):
        note = prompts.NOTE_OPEN_SHOW if show else prompts.NOTE_OPEN_ASK
        for name in ("person_1", "person_2", "difference"):
            note = note.replace("{" + name + "}", found[name])
        return note
    if found["settled"] != "no" and found["evidence"]:
        return prompts.NOTE_SETTLED.replace("{evidence}", found["evidence"])
    return prompts.NOTE_CLEAR


VERSIONS = "APBNCMQS"
IN_USE = "APCQS"  # B failed in the first run, N and M in the second


def make_bot(version: str, llm, helper):
    if version == "A":
        return PlainBot(llm, prompts.BASE, "A-plain")
    if version == "P":
        return PlainBot(llm, prompts.CAREFUL, "P-prompt")
    if version == "B":
        return WeighBot(llm, helper)
    if version in "NM":
        return TwoPeopleBot(llm, helper, show=version == "M")
    if version == "C":
        return PlainBot(llm, prompts.OPEN_GUESS, "C-openguess")
    if version == "Q":
        return PlainBot(llm, prompts.ALWAYS_ASK, "Q-alwaysask")
    if version == "S":
        return PlainBot(llm, prompts.SILENT_GUESS, "S-silentguess")
    raise ValueError(f"Unknown version: {version} (use {', '.join(VERSIONS)})")
