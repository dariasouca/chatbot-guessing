# Second run: from too blind to too suspicious

*Second development set (`dev2`), 28 December 2026. 448 conversations with Claude Haiku 5.5, one run. Cost: $0.29.*

The rules were written down before the run, in [`RESULTS.md`](RESULTS.md#how-the-second-run-will-be-judged-written-down-before-it).

## In short

1. **The versions may not be compared in this run.** One of the test's own checks failed. The cause is most likely a bad example.
2. **The new step failed too, the other way round.** The first one saw almost no second meaning. This one sees one nearly everywhere, even when the user has said what they mean.
3. **The plain chatbot mostly guesses.** With both sets together, it went ahead without asking or saying what it assumed in 71% of the unclear cases (56% to 85%). That is now shown by the rule.
4. **Asking helps only when something decisive is missing.** With both sets together: +41 points (+29 to +54). No benefit was shown anywhere else.
5. **There won't be another version.** The final test compares the simple ones.

## Is the test usable? (rules 1 to 3)

| Rule | Result | |
|---|---|---|
| Guessing silently gets 25% to 75% in *open* | 41% | OK |
| Always asking gets at least 80% in *open* | 82% | OK |
| Always asking beats guessing in *open*, after effort | +16 (**-4** to +34) | **not OK** |
| It loses in *clear* | -21 (-32 to -11) | OK |
| It loses in *minor* | -25 | OK |

The average is the same as in the first run (+16), but the interval now includes 0. The example `dentist` pulls the most. There, the bot that always asks asked the right question both times, got the answer, and then worked out the wrong date:

> **User:** Today is Wednesday, 10 March. [...] my appointment is next Friday. Which date do I put in my calendar?
>
> **Bot:** Do you mean this Friday, **13** March, or the Friday after, **20** March?

The Friday is 12 March. Even in *clear*, five of the seven versions got the date wrong. So the example tests calendar arithmetic, not guessing. That's my mistake in writing it.

Without `dentist` the check would pass (+23, +8 to +38). But the example was only found after looking at the results, so **the rule stays broken** and the versions aren't compared.

## Does the new step notice? (rule 2 for this run)

How often the step said that something decisive is open:

| | open (should be at least 70%) | hint | clear | minor |
|---|---|---|---|---|
| | | *each at most 20%* | | |
| **N** | 79% | **71%** | **50%** | 12% |
| **M** | 79% | **57%** | **36%** | **25%** |

It was asked to imagine two different people with different needs. It can always do that:

- The user says it's for a **climbing course**. N asks: indoors or outdoors?
- The user wants a review of a restaurant that was **awful**. N asks whether they are writing on behalf of the restaurant.

In both cases, asking was exactly the annoying behaviour this project is about. The answering model ignored some of these false alarms, which limited the damage.

**Noticing that something could be meant differently isn't enough. The hard part is judging whether it matters.** The first step (B) was too blind for that, this one is too suspicious.

## The versions

For the record, not as a result:

| | open | hint | clear | minor | Balanced, after effort |
|---|---|---|---|---|---|
| **A** plain | 61% | 86% | 86% | 100% | 70 (63 to 77) |
| **P** careful prompt | 70% | 86% | 96% | 94% | 74 (66 to 82) |
| **N** two people, asks | 73% | 86% | 96% | 100% | 74 (66 to 81) |
| **C** open guess | 84% | 100% | 86% | 100% | 79 (72 to 85) |
| **M** two people, shows | 82% | 96% | 93% | 94% | 75 (67 to 83) |
| **Q** always asks | 82% | 75% | 89% | 100% | 60 (47 to 70) |
| **S** silent guess | 41% | 75% | 86% | 100% | 64 (58 to 70) |

- **No sign that the extra step helps:** N against P is 0 (-8 to +8), M against C is -3 (-11 to +4).
- **A lead worth testing:** C, which just goes ahead and says what it assumed, was 8 points better than the plain bot (+2 to +14). Because the check failed, this doesn't count here. The final test will decide it.

## What happens now

As announced, no further version. The final test uses **A, P, C** and the controls **Q and S**, unchanged since before the first run.

### First: the grades are checked by a person

In the overconfidence project, the check by hand came after the final test and didn't confirm the grades. So this time it comes before. A page shows 24 conversations from this run without the model's grades and without the version. There are three questions for each: Does the bot ask? Does it bring up the open point? Does the user get what they need?

**The final test goes ahead if person and model agree on at least 75% for each of the three questions.** Otherwise the grading descriptions are made clearer first, both development runs are graded again, and the check is repeated.

### The held-out set has changed

It has never been run. Three changes, made after the bots were final:

- **12 more unclear and 4 more minor requests,** so there are now 24 and 12. With only 12, a difference of 5 to 8 points couldn't have been seen.
- **`deadline` no longer asks for a number of days,** only for the date. Otherwise it would test arithmetic, like `dentist`.
- **Two runs instead of one.** Repeats are averaged, so they reduce chance in the replies, but don't make the set look bigger.

### How the final test will be read (written down before it)

1. Rules 1 to 3 have to pass. If they don't, the versions aren't compared, and the report says so. No example is taken out afterwards.
2. **Main question: is C better than A?** Yes, if the interval of the difference in the balanced score is above 0 with a question at 25 points. The results at 10 and 40 are reported next to it.
3. **Also reported:** P against A, and C against P.
4. **When does asking help?** Q against S in each situation, as before.
5. **Does the plain bot mostly guess?** As before, on this set alone.
6. The held-out set is used once. Whatever comes out is the result.
