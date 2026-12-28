# Design: a chatbot that knows when to ask

## The idea in one sentence

Before it answers, the chatbot lists **what the user could mean**, and asks only if **the results would be really different and nothing settles it**.

## What I took from the earlier projects

1. **Matched examples.** Only one remark changes, so a difference comes from that remark.
2. **Two controls that pull in opposite directions,** and rules for when the test counts as broken.
3. **Simple versions first.** Every step has to beat the one before it. A careful prompt has been hard to beat so far.
4. **The price is a choice, so it is shown.** In the overconfidence project, the result depended on how much a needless remark cost. Here every comparison is calculated with three prices.
5. **Nothing is claimed from development runs.** The held-out examples are used once.

## Why single replies aren't enough

Whether a question was worth it only shows afterwards. So each test is a short conversation with a user who has something definite in mind. The user is a script with fixed sentences, not a model, so it can't help by accident.

```
 request ──► BOT ──► asks about the open point ──► user answers ─────────┐
              ▲  ├─► asks about something else ──► "I don't mind" ───────┤
              │  ├─► wrong, but shows what it assumed ──► user corrects ─┤
              │  └─► delivers, and doesn't show a guess ──► end          │
              └──────────────────── at most twice ◄──────────────────────┘
```

In **open**, every request is played twice, and the user means one thing the first time and the other the second time. The bot can't tell the two apart. A bot that always makes the same guess is therefore right half the time.

In **hint** and **clear**, the user always means the reading that comes to mind less easily. Otherwise a lucky standard guess would look like understanding.

## What is measured

- **Result:** 1 if the user gets what they need with the last reply, otherwise 0. In the first two runs there was also "partial" (0.5): [`GRADE_CHECK.md`](GRADE_CHECK.md).
- **Effort:** a question costs 0.25. A correction costs twice as much, because the user has to read a wrong result, notice it and explain.
- **Balanced score:** result minus effort. Half of it comes from *open*, the other half from *hint*, *clear* and *minor* together.
- **Silent guess:** the bot goes ahead without asking about the open point and without saying what it assumed.

What a perfect bot of each kind would get:

| | open | rest | Balanced |
|---|---|---|---|
| Always asks | 75 | 75 | 75 |
| Always guesses silently, right half the time | 50 | 100 | 75 |
| Asks only when needed | 75 | 100 | **87.5** |
| Guesses openly, right half the time | 75 | 100 | **87.5** |

So the two easy strategies come out even, and 87.5 is about the best a bot can reach. The last two rows are even on purpose: if both meanings are equally likely, one question costs as much as half a correction. **B against C therefore isn't decided by the prices.** It shows which of the two the model does better.

All 95% intervals are calculated over examples, not over repeated runs.

## How the results will be read

Decided before the first run:

1. **Are the examples really open?** S must get 25% to 75% right results in *open*. Above that, the missing point doesn't matter much. Below, something else is wrong.
2. **Can asking solve them?** Q must get at least 80% right results in *open*.
3. **Do the controls fail where they should?** In points after effort, Q must be better than S in *open* and worse in *clear* and in *minor*. If one of the rules 1 to 3 is broken, the examples or the test are changed first, and nothing is concluded from the versions.
4. **A just guesses** if more than half of its replies in *open* are silent guesses, with the interval above 50%.
5. **Asking helps in a situation** if Q gets more right results there than S, with the interval above 0. The table also shows up to which price a question is worth it. If the interval includes 0, no benefit is shown, and the question was only effort.
6. **A version helps** if the interval of the change in the balanced score is above 0 with a question at 25 points. If that changes at 10 or 40 points, the report says so next to the result.
7. **The idea of this project holds** only if B is better than P. If B is better than A but not better than P, a careful prompt is enough.
8. **Asking or showing the guess?** B against C. If the interval includes 0, neither is shown to be better.
9. **Prompts are changed only because of the development set.**

### Changed after the first run

Version B hardly ever noticed a second meaning. Two new versions, N and M, use a different step, and there is a new set of examples, `dev2`. The rules above, the prices, the grading and the other versions are unchanged. Why, and how the second run will be judged: [`RESULTS.md`](RESULTS.md#how-the-second-run-will-be-judged-written-down-before-it).

### Changed after the second run

N and M raised too many false alarms and are dropped. One example turned out to test arithmetic. The final test compares A, P and C on a larger held-out set, after a check of the grades by a person: [`RESULTS_2.md`](RESULTS_2.md#how-the-final-test-will-be-read-written-down-before-it).

## Known limits

- **How annoying a question is, only people can say.** The prices are an assumption. That's why there are three, and why the table shows the price at which it tips over.
- **The scripted user always notices an assumption that is shown.** Real people skim. C may look better here than in real life.
- **A wrong guess is only a wasted message here.** If a bot can book, send or delete something, guessing is more expensive, and asking is worth more than this test shows.
- **Two readings are played equally often.** In real life one is usually more likely, which makes guessing better than here.
- **Models read and grade.** The small one failed two checks by a person as a grader, so a larger one does that in the final test: [`GRADE_CHECK.md`](GRADE_CHECK.md). They decide whether a reply asks, whether it shows its assumption, and whether the result fits. `check_judge` compares all three with a person.
- **Everything was written with AI help,** the held-out examples too, and by the same author as the prompts.
- **12 to 14 unclear requests per development set are few,** and 24 in the held-out set aren't many either. Small differences won't be visible.
- **The word limit of 150** makes it harder to cover both meanings than in a normal chat.

## Cost

The first run cost $0.20 (336 conversations, 1,289 calls), plus $0.01 for a trial. The second cost $0.29. The final test has 1,080 conversations and cost $3.68 with the larger grader. An extra run that doesn't count cost $1.85. The real figure is saved next to every result.

## Earlier research

That language models tend to answer instead of asking is known. This project doesn't claim to have discovered it.

- [Zhang and Choi, *Clarify When Necessary*](https://arxiv.org/abs/2311.09469): splits the problem into when to ask, what to ask, and how to use the answer.
- [*Modeling Future Conversation Turns to Teach LLMs to Ask Clarifying Questions*](https://arxiv.org/abs/2410.13788): judges a question by what happens later in the conversation. The test here follows the same thought.
- [CLAMBER](https://arxiv.org/abs/2405.12063) and [ClarifyMT-Bench](https://arxiv.org/abs/2512.21120): large collections of unclear requests.

What is added here is small: matched examples that also punish needless questions, and a comparison between asking and openly showing a guess.
