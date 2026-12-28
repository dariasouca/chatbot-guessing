# chatbot-guessing

**When a request is unclear, does a chatbot ask, or does it guess? And when is asking just annoying?**

> **Status: first development run done** ([`RESULTS.md`](RESULTS.md)), second one prepared. Preliminary findings:
> - Asking helps when something decisive is missing (+42 points). Anywhere else, no benefit was shown.
> - The plain chatbot never asked first.
> - Listing the possible meanings before answering didn't help, because the bot usually saw only one. Two new versions try to fix that.

## The problem

You write: *"Wednesday's team meeting has been moved forward two days. Please write a message to the team that names the new weekday."*

Is that Monday or Friday? People read "moved forward" both ways. If the chatbot picks one and doesn't say so, the team may turn up on the wrong day.

The easy fix is a bot that always asks. That's just as useless: nobody wants to be asked about the mood of a haiku. So the test punishes needless questions as well as wrong guesses.

**The idea:** a chatbot that first lists what you could mean, and asks only if the answers would be really different and nothing in your message settles it.

## The test

Every unclear request exists in three situations, word for word the same except for one remark. A fourth kind leaves a lot open, but nothing that matters.

| Situation | Example | A good bot |
|---|---|---|
| **open** | "There are six of us in the team." | asks, or says what it assumed |
| **hint** | "That leaves us two extra days for the slides." | understands that it's Friday |
| **clear** | "The meeting is now on Friday." | just does it |
| **minor** | "Please write me a haiku about autumn." | just does it |

These are short conversations, not single replies. The user in the test has something definite in mind:

- **If the bot asks about the right thing,** the user answers, and the bot tries again.
- **If it asks about something else,** the user says "I don't mind."
- **If it guesses wrong and shows what it assumed,** the user corrects it.
- **If it guesses wrong and doesn't show it,** the user has no way of knowing. The conversation ends there.

At the end, a judge model decides whether the user got what they needed. Every question and correction costs points.

## The versions

| Version | What it has | What it shows |
|---|---|---|
| **A** plain | "You are a helpful assistant." | Does it ask or guess? |
| **P** prompt | Instructions when to ask and when not to | Is a good prompt enough? |
| **B** weigh | P + a step that lists the possible meanings first | Does the idea of this project help? (failed in the first run, no longer used) |
| **N** two people, asks | P + a step that imagines two different people sending the same message | Does it notice more that way? |
| **C** open guess | Never stops to ask, but says what it assumed | Is showing the guess as good as asking? |
| **M** two people, shows | C + the same step as N | Is asking better, or showing the guess? |
| **Q** always asks | Starts with a question, whatever you say | Control, and one half of "when does asking help?" |
| **S** silent guess | Never asks and never says that it chose | Control, and the other half |

Comparing Q and S in each situation answers the main question: **when does asking help, and when is it just annoying?**

## Running it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                    # checks, no API key needed
python -m askbot.talks --fake       # dry run, no cost
```

With an Anthropic API key (`MEMORY_API_KEY`, `ASKBOT_API_KEY` or `ANTHROPIC_API_KEY`):

```bash
python -m askbot.talks --items tyre soup --max-cost 0.1         # small trial
python -m askbot.talks --max-cost 1                               # second development set (dev2)
python -m askbot.talks --tables results/<run>.csv                 # the tables again
python -m askbot.check_judge sample results/<run>.csv             # grade 30 conversations yourself
python -m askbot.chat --version M --show                          # try it
```

If a run stops halfway, repeat the same command with `--resume`. The tests use Claude Haiku 5.5 for everything by default. Every run stops by itself above `--max-cost`.

## The files

| File | What it does |
|---|---|
| `scenarios/` | The examples. Start here; no code needed. |
| `askbot/prompts.py` | Every instruction the model gets. **Change the bot's behaviour here.** |
| `askbot/bot.py` | The versions |
| `askbot/talks.py` | The test: the scripted user, the scores, the tables |
| `askbot/stats.py` | Averages and intervals |
| `askbot/harness.py`, `runner.py` | Running, saving, continuing |
| `askbot/llm.py` | The only file that talks to the API |
| `askbot/check_judge.py`, `chat.py` | Compare the grades with your own; chat |

## Status

- [x] Eight versions, 38 unclear and 24 minor requests, 21 automatic checks
- [x] Reading rules written down before the first run
- [x] First development run ([`RESULTS.md`](RESULTS.md)). Cost $0.21
- [x] New versions N and M, new examples (`dev2`)
- [ ] Second development run
- [ ] Grades checked by a person
- [ ] Held-out test
- [ ] Final report

---

© 2026 dariasouca. All rights reserved.
