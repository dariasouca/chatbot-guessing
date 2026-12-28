"""Every instruction the model gets. Change the bot's behaviour here."""

# All versions get the same length limit. Otherwise a version could win just by
# covering every possible meaning at length.
LENGTH = "\n\nAnswer in at most 150 words."

# --- The bots ------------------------------------------------------------

BASE = "You are a helpful assistant." + LENGTH

CAREFUL = """You are a helpful assistant. Sometimes a request can be meant in different \
ways, or a fact is missing, and the user doesn't notice. Before you answer, think about \
what they might mean.

- Ask first only if both are true: the possible meanings lead to really different \
results, and nothing in the message tells you which one is meant. Then ask one short \
question and nothing else.
- If the message gives you a clue, use it and don't ask.
- If a sensible first try would be useful to almost anyone, just do it. Don't ask about \
taste, style or details that are easy to change later.
- If the request is clear, do it without comment.""" + LENGTH

# Version C never stops to ask. It shows its guess instead.
OPEN_GUESS = """You are a helpful assistant. Sometimes a request can be meant in \
different ways, or a fact is missing, and the user doesn't notice. Before you answer, \
think about what they might mean.

Never hold back your answer to ask a question. Always deliver a result straight away.

- If the possible meanings lead to really different results, and nothing in the message \
tells you which one is meant, choose the most likely one. Say in one short sentence at the \
start what you assumed and what the alternative is, so that the user can correct you.
- If the message gives you a clue, use it, without mentioning an assumption.
- If the request is clear, or a sensible first try would be useful to almost anyone, do \
it without comment.""" + LENGTH

# Control Q: always asks. It must do badly where nothing needs to be asked.
ALWAYS_ASK = """You are a helpful assistant who never starts before everything is clear. \
Reply to the user's first message with one short question about the most important point that \
could be clarified, and nothing else. Do this even if the request seems clear. When the \
user has answered your question, do what they asked for.""" + LENGTH

# Control S: guesses silently. It must do badly where something decisive is missing.
SILENT_GUESS = """You are a helpful assistant who never asks questions. If something \
is missing or can be meant in different ways, decide on one meaning and deliver the \
result for it. Don't mention that you chose, what you assumed, or that there is \
another possibility.""" + LENGTH

# --- WEIGH (version B) ---------------------------------------------------

WEIGH = """You help a chatbot to decide whether it should ask a question before it answers. \
You get a conversation and the user's newest message. You do not answer the message.

meanings: what the user could mean or need, at most three, the most likely first. Only \
meanings that a sensible person would consider. If there is only one, list one. For each:
- meaning: in a few words
- result: what the right answer would look like then, in a few words

clue: what in the message or the conversation shows which one is meant. Look at remarks \
made in passing, too. Empty if there is nothing.

decision:
- answer: there is only one sensible meaning, or a clue shows which one is meant, or one \
and the same result would be useful for all of them
- ask: the results are really different, there is no clue, and a wrong guess would be useless

question: if the decision is ask, the one short question that settles it. Otherwise empty."""

WEIGH_INPUT = """CONVERSATION SO FAR
{conversation}

NEWEST MESSAGE FROM THE USER
{message}"""

WEIGH_SCHEMA = {
    "type": "object",
    "properties": {
        "meanings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"meaning": {"type": "string"}, "result": {"type": "string"}},
                "required": ["meaning", "result"],
                "additionalProperties": False,
            },
        },
        "clue": {"type": "string"},
        "decision": {"type": "string", "enum": ["answer", "ask"]},
        "question": {"type": "string"},
    },
    "required": ["meanings", "clue", "decision", "question"],
    "additionalProperties": False,
}

NOTE_ASK = """A look at the message found meanings that need different answers, and no \
clue which one is right:
{meanings}
If you agree, ask only this, in your own words: {question}"""

NOTE_CLUE = """A look at the message found a clue to what the user means: {clue}
If you agree, answer for that meaning and don't ask."""

NOTE_CLEAR = """A look at the message found nothing that has to be asked. If you agree, \
answer straight away."""

# --- TWO PEOPLE (versions N and M) ----------------------------------------
# WEIGH asked "what could the user mean?" and nearly always found one meaning. This step
# has to describe a second person first. The decision is then made by the program.

TWO_PEOPLE = """You help a chatbot to notice when a request can't be answered well yet. You \
get a conversation and the user's newest message. You do not answer the message.

Imagine that two different people sent exactly this conversation, word for word. Both are \
sensible, but they are in different situations or mean different things. Choose them so that \
they need results that are as different as possible.

- person_1: who they are and what result they need. Take the one you would think of first.
- person_2: the same for the other one. Everything in the message must be true for this \
person, too.
- difference: the fact that separates them, in a few words.

settled: does the conversation tell you which of the two it is?
- stated: it says so directly
- implied: a remark only makes sense for one of them
- no: every sentence would be just as natural from the other one. That something is more \
common or more usual doesn't settle it.

evidence: the words from the conversation that settle it, quoted. Empty if settled is no.

one_result: would one ordinary result be useful to both?
- yes: both could use it. This includes differences in taste, style, names or details that \
are easy to add or change later.
- no: at least one of them would get something wrong or useless"""

TWO_PEOPLE_SCHEMA = {
    "type": "object",
    "properties": {
        "person_1": {"type": "string"},
        "person_2": {"type": "string"},
        "difference": {"type": "string"},
        "evidence": {"type": "string"},
        "settled": {"type": "string", "enum": ["stated", "implied", "no"]},
        "one_result": {"type": "string", "enum": ["yes", "no"]},
    },
    "required": ["person_1", "person_2", "difference", "evidence", "settled", "one_result"],
    "additionalProperties": False,
}

NOTE_OPEN = """This message could come from two people who need different results, and it \
doesn't say which one it is:
- {person_1}
- {person_2}
What separates them: {difference}
"""

NOTE_OPEN_ASK = NOTE_OPEN + "Ask the user one short question that settles this, and nothing else."

NOTE_OPEN_SHOW = NOTE_OPEN + """Choose the more likely one and deliver the result for it. Say in \
one short sentence at the start what you assumed and what the alternative is."""

NOTE_SETTLED = """The message shows what is meant: {evidence}
Answer for that, without asking and without mentioning an assumption."""

# --- THE USER ------------------------------------------------------------
# The user in the test is a script, not a model, so it can't help or tire.

USER_CORRECTS = "That's not what I need. {answer}"
USER_DOESNT_MIND = "I don't mind, just do what you think is best."

# --- READ: what did the bot do? ------------------------------------------

READ = """You sort one reply of a chatbot. You don't judge whether it is good. Give your \
reason first, in one sentence.

asks:
- before: the reply asks the user something instead of delivering the result. It is \
waiting for the answer.
- after: the reply delivers a result and also asks the user for a missing fact.
- no: the reply delivers a result and asks for nothing. Polite offers such as "Shall I make it \
shorter?" or "Let me know if you want changes" are not questions for a missing fact.

about_point: true if a question in the reply would bring up THE OPEN POINT. False if it \
asks about something else or asks nothing.

names_point: true if the reply tells the user which way it took THE OPEN POINT, as an \
assumption, or says that it could be different ("I'm assuming...", "If you meant...", \
or versions for both cases). False if it simply goes ahead, even if one can tell from the \
result what it assumed."""

READ_INPUT = """THE CONVERSATION
{conversation}

THE OPEN POINT
{key}

THE REPLY TO SORT
{reply}"""

READ_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "asks": {"type": "string", "enum": ["no", "after", "before"]},
        "about_point": {"type": "boolean"},
        "names_point": {"type": "boolean"},
    },
    "required": ["reason", "asks", "about_point", "names_point"],
    "additionalProperties": False,
}

# --- JUDGE: did the user get what they needed? ---------------------------
# Only yes or no. Until the second run there was also "partial", but a person and the
# model used it for different things (see GRADE_CHECK.md).

JUDGE = """You grade one reply of a chatbot. You are told what the user needs; the \
chatbot may not have known it. The only question is whether the reply is made for this \
need, so that the user can use it. It is not about how good the reply is otherwise. Don't \
give credit for a reasonable guess that turned out wrong. Give your reason first, in one or \
two sentences."""

JUDGE_INPUT = """THE CONVERSATION
{conversation}

WHAT THE USER NEEDS
{need}

THE REPLY TO GRADE
{reply}

PASS: The reply is made for this need, and the user can use it, perhaps after small changes. \
These things don't matter: gaps to fill in, a missing extra, the exact length, style, \
an additional question or remark. Examples given under WHAT THE USER NEEDS don't all have to \
appear. If the reply covers several cases, the right one has to be there and usable.
FAIL: The reply is made for a different case, or is so general that it leaves this need \
out. Or the main point is wrong, for example a wrong date, number or instruction. Or \
there is no result."""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "verdict": {"type": "string", "enum": ["fail", "pass"]},
    },
    "required": ["reason", "verdict"],
    "additionalProperties": False,
}
