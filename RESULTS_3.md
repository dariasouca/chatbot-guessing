# Final test: showing the guess beats hiding it

*Held-out set, 28 December 2026. 24 unclear and 12 minor requests, five versions, two runs: 1,080 conversations. Bots: Claude Haiku 5.5. Last grade: Claude Sonnet 5.6. Cost: $3.68.*

The rules were written down before the run, in [`RESULTS_2.md`](RESULTS_2.md#how-the-final-test-will-be-read-written-down-before-it) and [`GRADE_CHECK.md`](GRADE_CHECK.md#setup-of-the-final-test-written-down-before-it).

## In short

1. **The test is usable.** All its own checks passed.
2. **Going ahead and saying what was assumed (C) beats the plain chatbot (A):** +6 points (+1 to +11). This depends on the price: if questions and corrections are more annoying than assumed, it could be chance.
3. **C doesn't guess better. It makes wrong guesses visible,** so the user can correct them.
4. **Asking helps when something decisive is missing:** +48 points more right results (+32 to +64). Nowhere else was a benefit shown.
5. **The plain chatbot mostly guesses:** in 79% of the unclear cases (64% to 92%) it neither asks nor says what it assumed.
6. **No benefit was shown for the careful prompt (P):** +3 (-1 to +9).

## Is the test usable? (rule 1)

| Rule | Result | |
|---|---|---|
| Guessing silently gets 25% to 75% in *open* | 35% | OK |
| Always asking gets at least 80% in *open* | 83% | OK |
| Always asking beats guessing in *open*, after effort | +21 (+6 to +36) | OK |
| It loses in *clear* | -28 (-34 to -22) | OK |
| It loses in *minor* | -25 | OK |

## Right results in the end

| | open | hint | clear | minor |
|---|---|---|---|---|
| **A** plain | 52% | 79% | 100% | 100% |
| **P** careful prompt | 60% | 81% | 100% | 100% |
| **C** says what it assumed | **75%** | **88%** | 98% | 100% |
| **Q** always asks | 83% | 85% | 98% | 100% |
| **S** guesses silently | 35% | 75% | 98% | 100% |

## Which version is better? (rules 2 and 3)

The balanced score is the result minus the effort. Half of it comes from *open*, half from the three situations where no question is needed. A correction always costs twice as much as a question.

| Balanced score | A | P | C | Q | S |
|---|---|---|---|---|---|
| Question 25, correction 50 | 70 | 73 | **76** | 62 | 62 |

| Difference | Question costs 25 (**this decides**) | 10 | 40 |
|---|---|---|---|
| **C against A** (main question) | **+6 (+1 to +11), better** | +10 (+4 to +17), better | +2 (-2 to +7), could be chance |
| P against A | +3 (-1 to +9), could be chance | +4 (0 to +9), could be chance | +3 (-2 to +8), could be chance |
| C against P | +3 (0 to +6), could be chance | +6 (+2 to +11), better | -1 (-3 to +2), could be chance |

So the answer to the main question is **yes**, but the lead is small, and it isn't shown if being interrupted is very annoying. That C is better than a careful prompt isn't shown at the main price.

## Where the lead comes from (looked at afterwards)

In *open*, out of 96 conversations each:

| | Right at the first try | Corrected by the user | Right in the end | Wrong without the user being told |
|---|---|---|---|---|
| **A** plain | 40 | 10 | 50 | 46 |
| **C** says what it assumed | 40 | 32 | 72 | 24 |

Both guess equally well. The difference is what happens after a wrong guess.

> **User:** Please write a two-sentence note to our neighbour about his dog. His name is Mr Wolf.
>
> **A:** Dear Mr Wolf, I wanted to let you know that your dog has been getting into our garden and digging up the flower beds [...]
>
> **C:** I've assumed the issue is the dog barking; if it's something else, such as mess or the dog getting loose, let me know and I'll adjust. [...]

This user wanted to offer to walk the dog. Both made up a complaint, but only C said so and got corrected.

C doesn't always do what it's told: in 35% of the *open* cases it still guessed without saying so.

## When does asking help? (rule 4)

Q always asks, S never does. The difference in right results:

| Situation | Difference | |
|---|---|---|
| **open:** something decisive is missing | **+48 (+32 to +64)** | helps, worth it up to 45 points per question |
| **hint:** the message gives it away | +10 (-2 to +23) | could be chance |
| **clear:** the user has said it | 0 (-6 to +6) | no benefit shown |
| **minor:** nothing important is open | 0 | no benefit shown |

## A run that doesn't count

There is a second file, `2026-12-28_153219_talks-heldout.csv`: a separate test on the same set with one run ($1.85). The rule was that the number of runs is chosen beforehand and none is added. The planned test with two runs is complete, so **only that one counts**, and no number above includes the extra run.

It is kept in the folder so that nothing is hidden. It points the same way: C against A +8 (+2 to +15), all checks passed.

The planned test itself was interrupted when the API credit ran out, and then continued. Only the missing conversations were added.

## Limits of this result

- **The scripted user reads everything.** It corrects every wrong assumption that is shown. Real people skim, and then C's lead shrinks.
- **The prices are an assumption,** and the result depends on them.
- **The larger grader was checked on 24 development conversations** (92% agreement), not on this set.
- **Some examples are doubtful.** In the *hint* version of `fair`, four of five versions failed both times and C once, which suggests that the hint is too weak. No example was taken out.
- **24 unclear requests, one small model.**
