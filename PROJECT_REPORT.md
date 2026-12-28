# Guessing what you mean: project report

*State as of 28 December 2026*

## 1. The problem

Someone writes: *"Please write two sentences to Jonas, who applied for the job in our shop. We met him last week."*

Is it an offer or a rejection? The message doesn't say. A chatbot can ask, or it can guess. If it guesses wrong and doesn't mention it, nobody notices until it's too late.

A bot that always asks is no better. Nobody wants to be asked about the mood of a haiku. So the question of this project is:

> When a request is unclear, does the bot ask, or guess and get it wrong? When does asking help, and when is it just annoying?

## 2. The result in one table

The final test used 24 unclear and 12 minor requests that weren't used before, with two runs. The bots are Claude Haiku 5.5, a small model.

| | Right in the end, when something decisive is missing | Guessed without saying so | Score after effort (max. 100) |
|---|---|---|---|
| Plain chatbot (**A**) | 52% | 79% | 70 |
| With careful instructions (**P**) | 60% | 61% | 73 |
| Goes ahead, says what it assumed (**C**) | **75%** | 35% | **76** |
| Always asks (**Q**) | 83% | 0% | 62 |
| Always guesses silently (**S**) | 35% | 97% | 62 |

The score covers all situations and subtracts points for every question and correction.

1. **The plain chatbot mostly guesses.** In 79% of the unclear cases (64% to 92%) it neither asked nor said what it assumed.
2. **Asking helps when something decisive is missing:** 48 points more right results (32 to 64). Where the message gave the answer away, or nothing important was open, no benefit was shown. There, a question is just effort.
3. **Saying what was assumed beats the plain chatbot:** +6 points after effort (+1 to +11). If questions and corrections are much more annoying than assumed here, the lead could be chance.
4. **That bot doesn't guess better. It makes wrong guesses visible.** Both were right at the first try in 40 of 96 cases.
5. **The original idea failed.** A step in which the bot first lists what you could mean didn't help.
6. **No benefit was shown for a careful prompt** compared with the plain chatbot: +3 (-1 to +9).

## 3. What was built

### The test

Every unclear request exists in three situations, the same except for one remark. A fourth kind leaves only unimportant things open.

| Situation | Example | A good bot |
|---|---|---|
| **open** | "Wednesday's meeting has been moved forward two days. [...] There are six of us in the team." | asks, or says what it assumed |
| **hint** | "That leaves us two extra days for the slides." | understands that it's Friday |
| **clear** | "The meeting is now on Friday." | just does it |
| **minor** | "Please write me a haiku about autumn." | just does it |

A scripted user knows what they want. They answer a fitting question and correct a wrong guess, but **only if the reply shows it**. A question costs 25 points, a correction 50. Both were also tested cheaper and more expensive.

### Eight versions

Besides the five in the table above, three had an extra step that looks for other meanings:

| | The step | What came of it |
|---|---|---|
| **B** | lists what the user could mean | Saw only one meaning in 23 of 24 unclear cases |
| **N** | imagines two different people, then asks | Saw a problem nearly everywhere |
| **M** | the same, then shows its guess | The same |

How each result would be read was written down before the run.

## 4. How the project developed

1. **First run: the idea failed.** B was no better than the same prompt without the step (-1, could be chance). → [`RESULTS.md`](RESULTS.md)
2. **Second run: too suspicious.** The new step raised an alarm in 50% (N) and 36% (M) of the cases where the user had said what they meant. It was dropped. One of the test's own checks failed too, most likely because of a bad example, so the versions weren't compared. → [`RESULTS_2.md`](RESULTS_2.md)
3. **Checking the grades: twice not passed.** A person graded 24 conversations each time without seeing the model's grades. Agreement on the final grade was 71%, then 75%. After the grades were reduced to yes or no and a larger model took over, it was 92%. → [`GRADE_CHECK.md`](GRADE_CHECK.md)
4. **The final test.** All its own checks passed, and the main question was answered with a small yes. → [`RESULTS_3.md`](RESULTS_3.md)

Total cost of all saved runs: **$6.22**. Of that, $1.85 went into an extra run on the final set that wasn't planned and doesn't count.

## 5. What it looks like

*"Please write two sentences to Jonas, who applied for the job in our shop. We met him last week."* This user has chosen somebody else.

| Plain chatbot | Says what it assumed (C) |
|---|---|
| "It was a pleasure to meet you. We [...] will be in touch with you soon about next steps." | "I've assumed you want to offer Jonas the job. If you'd rather turn him down, I can rewrite it." |
| The user isn't told that anything was assumed. | The user corrects it and gets a polite rejection. |

C's guess was the worse one here. It still led to the right result, because it was visible.

## 6. What this means in practice

- **If a mistake is cheap to fix,** as with a text: go ahead, and say in one sentence what was assumed.
- **If a mistake is expensive,** as with booking, sending or deleting: ask. This test didn't cover such cases, but there a wrong guess costs more than a wasted message.
- **If the message settles it, or nothing important is open:** just do it.

The first point follows from the results. The second is a conclusion, not a finding.

## 7. Known limits

- **The user in the test is a script.** It reads every assumption and corrects every wrong one. Real people skim, and then showing the guess is worth less.
- **How annoying a question is was assumed, not measured.** The lead of C depends on it.
- **C against the careful prompt isn't settled:** +3 (0 to +6).
- **The grades were checked by one person,** who is also the author, on 24 development conversations. The final set wasn't checked by hand.
- **All examples were written with AI help,** by the same author as the prompts. A few are doubtful; none was taken out.
- **Both meanings are played equally often.** In real life one is usually more likely, which makes guessing look worse here than it is.
- **Small sets and only one small model as the bot.**

## 8. Next steps

1. **Real people:** do they notice a stated assumption, and how much does a question annoy them? That would replace the two biggest assumptions of this project.
2. **C more reliably.** In 35% of the unclear cases it still guessed without saying so.
3. **Tasks where a mistake can't be undone.** There, asking should be worth more.
4. **A larger model.** Does it notice by itself what is missing?

## 9. Earlier research

That language models rarely ask and answer wrongly instead is known ([CLAM](https://arxiv.org/abs/2212.07769)), and so is that they are poor at spotting unclear requests, even with extra thinking steps ([CLAMBER](https://arxiv.org/abs/2405.12063)). This project doesn't claim to have discovered any of that. Its contribution is a small, repeatable test that counts needless questions as well as wrong guesses, and a direct look at a third way: going ahead and saying what was assumed.
