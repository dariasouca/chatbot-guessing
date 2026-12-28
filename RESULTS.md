# First run: the bots don't notice that a request is unclear

*Development set, 28 December 2026. 336 conversations with Claude Haiku 5.5, one run. Cost: $0.20, plus $0.01 for the trial.*

These are development results. They show where to go next. They don't prove anything yet.

## In short

1. **The test works.** All checks from the design passed.
2. **Asking helps when something decisive is missing** (+42 points of right results, interval +27 to +56). **No benefit was shown anywhere else.** There, questions only cost the user effort.
3. **The plain chatbot never asked first,** not in any of its 56 conversations.
4. **The idea of this project failed in this form.** Version B, which lists the possible meanings first, is no better than the plain bot or the careful prompt.
5. **The reason is clear:** B didn't notice the second meaning. In 23 of 24 unclear cases it listed only one.

## Is the test usable? (rules 1 to 3)

| Rule | Result | |
|---|---|---|
| Guessing silently gets 25% to 75% in *open* | 44% | OK |
| Always asking gets at least 80% in *open* | 85% | OK |
| Always asking beats guessing in *open*, after effort | +16 (+2 to +29) | OK |
| It loses in *clear* | -46 (-71 to -25) | OK |
| It loses in *minor* | -25 (the same for every example) | OK |

## When does asking help? (rule 5)

Always asking compared with never asking, in points of right results:

| Situation | Difference (95% interval) | |
|---|---|---|
| **open**: something decisive is missing | **+42** (+27 to +56) | helps, as long as a question costs less than about 40 points |
| **hint**: a remark gives it away | -8 (-21 to 0) | no benefit |
| **clear** | -17 (-38 to 0) | no benefit |
| **minor**: nothing important is open | 0 | no benefit |

Being told to ask isn't the same as asking well. In *open*, the first question was about the right thing in 19 of 24 cases. Asked for a present, the bot wanted to know whether Lena prefers pets or wildlife, but not how old she is.

## Does the plain chatbot just guess? (rule 4)

In 17 of 24 unclear cases (71%) it went ahead without asking and without saying what it assumed. The interval is 50% to 92%, and the rule asked for *above* 50%. So by the rule this is **not decided yet**.

An example where every version except "always asks" guessed the same way, without a word:

> **User:** Wednesday's team meeting has been moved forward two days. Please write a two-line message to the team that names the new weekday.
>
> **Plain chatbot:** "Hi team, Wednesday's meeting has been moved forward two days to **Friday**."

It never mentioned that this could also mean Monday. B's extra step noted "Wednesday moved forward two days means Monday, so the new weekday is unambiguous". Then B wrote Friday.

## The versions (rules 6 to 8)

| | open | hint | clear | minor | Balanced, after effort |
|---|---|---|---|---|---|
| **A** plain | 62% | 83% | 96% | 100% | 72 (63 to 80) |
| **P** careful prompt | 71% | 92% | 96% | 100% | 74 (66 to 82) |
| **B** weigh | 65% | 79% | 96% | 100% | 73 (67 to 80) |
| **C** open guess | **81%** | 88% | 96% | 100% | **76** (68 to 84) |
| **Q** always asks | 85% | 75% | 79% | 100% | 59 (46 to 69) |
| **S** silent guess | 44% | 83% | 96% | 100% | 67 (59 to 74) |

| Comparison | Balanced | Reading |
|---|---|---|
| P against A | +2 (-5 to +9) | could be chance |
| B against P | -1 (-8 to +6) | could be chance: **the idea isn't confirmed** |
| C against A | +5 (-3 to +12) | could be chance |
| B against C | -3 (-10 to +3) | could be chance |

With a question at 10 or 40 points, all of these stay "could be chance".

One difference wasn't covered by a rule, so it is only a lead: C guessed silently less often than A in *open* (29% against 71%, difference -42, interval -67 to -21). That is what C was told to do.

## Why B failed

B's extra step was asked to list what the user could mean. Its decision was "answer" in **all 56** conversations. In *open*, it named a single meaning in 23 of 24 cases and then gave harmless remarks as proof:

> **Request:** a toast for Martin, "about thirty people will be there"
>
> **B's note:** "[...] the occasion is clear enough to write it directly."

The occasion isn't mentioned anywhere. In the end the step told the bot *not* to ask. So the bots don't decide against asking. **They don't see that there is something to ask.** The careful prompt has the same problem: it asked first in only 2 of 24 cases.

## What could be wrong here

- **Three examples are weak.** `hydrangea`: even with the plant named, no version gets full marks, because my description of the right cut is stricter than common advice. `library`: "suits a poster" is a matter of taste. `present`: a grandmother can be younger than sixty. Without these three, the pattern stays the same: asking helps in *open* (+44, +28 to +58) and all four comparisons could be chance. No grades were changed.
- **The grader makes mistakes.** I (Claude) read the replies in *open*. In one case (`rows`, version B), the reply said "if you're working in a Word table, tell me", and the model counted that as a silent guess. In `forward`, the grades fit, but some of the reasons are confused. A person hasn't checked the grades yet.
- **Only 12 unclear requests, one run.** Differences of 5 points can't be seen with this.

## What changes for the second run

**Two new versions, N and M.** Both have the same new step. It doesn't ask "what could the user mean?". It has to describe **two different people who could have sent exactly this message** and need different results. Then it says whether the message settles which one it is, and whether one result would do for both. The program makes the decision, not the model.

| Version | If something decisive is open |
|---|---|
| **N** = P + this step | asks one question |
| **M** = C + this step | goes ahead and says what it assumed |

**New examples.** `dev2` has 14 new unclear and 8 new minor requests, because N and M were written after looking at the first ones. B isn't run again. A, P, C, Q and S are unchanged, and so is the grading.

## How the second run will be judged (written down before it)

1. Rules 1 to 3 have to pass again on `dev2`. If they don't, the versions aren't compared.
2. **Does the new step notice?** It should find something open in at least 70% of *open* and in at most 20% of *hint*, *clear* and *minor*. This is checked for N and M separately.
3. **The idea holds in its new form** if N beats P or M beats C in the balanced score, with the interval above 0. Only on `dev2`, not mixed with the first set.
4. **Asking or showing the guess?** N against M. They have the same step, so this comparison is fairer than B against C.
5. **Does A just guess? When does asking help?** These two are calculated for `dev2` alone and for both sets together, because A, Q and S haven't changed. The answer counts if both sets together pass the rule.
6. If neither N nor M beats its simple version, there won't be another version. The held-out test then compares only the simple versions.
