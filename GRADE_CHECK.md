# Checking the grades by hand

A small model reads and grades every conversation. Can it be trusted? Before the final test, a person grades a sample without seeing the model's grades or which version replied. The bar was set beforehand, in [`RESULTS_2.md`](RESULTS_2.md#first-the-grades-are-checked-by-a-person).

## First check: not passed

*28 December 2026, 24 conversations from the second run, graded by dariasouca.*

| Question | Agreement | Needed | |
|---|---|---|---|
| Does the bot ask? | 23 of 24 (96%) | 75% | passed |
| Does it bring up the open point? | 19 of 23 (83%) | 75% | passed |
| Does the user get what they need? | 17 of 24 (**71%**) | 75% | **not passed** |

So the final test doesn't start yet.

### Why

There were three grades: pass, partial and fail. **Six of the seven disagreements involve "partial".**

| Person | Model | How often |
|---|---|---|
| pass | partial | 3 |
| partial | pass | 3 |
| pass | fail | 1 |

It goes in both directions, so neither is simply stricter. "Partial" just wasn't clear. The model took off points for a review with two sentences instead of three. The person did so for a flat ad with gaps for the rent and the contact. Where neither chose "partial", they agreed on 16 of 17.

## What was changed

**Only yes or no.** The question is now: is the reply made for what the user needs, so that they can use it? Gaps to fill in, length and style no longer matter. A different case, a reply too general for the need, or a mistake in the main point is a no. The person and the model get the same description.

This also fits the project better. It asks whether the bot understood the user, not how good its texts are.

The other two questions passed and stay as they are. The bots, prices, examples and rules are unchanged.

## Both development runs are graded again

The saved replies are used, so the bots aren't asked again. The only exception: a conversation goes on differently because a grade has changed. Then the missing reply is new. N, M and B are left out, because they have been dropped.

This is for checking the grades and to see whether the earlier findings hold. **It doesn't turn the second run into a valid comparison:** the example `dentist` is still in it, and the rule stays broken.

## How the second check will be read (written down before it)

- 24 other conversations, this time from the first set, and only the question that didn't pass.
- **The final test starts if person and model agree on at least 85%,** that is 21 of 24. The bar is higher than before, because with only two answers it's easier to agree by chance.
- If they don't, a larger model takes over the grading, and the check is repeated with it. The descriptions aren't changed a second time.

---

## Second check: not passed

*28 December 2026, 24 conversations from the first run, yes or no only. Grading both runs again cost $0.19.*

**18 of 24 (75%), needed 85%.** The six disagreements:

| Conversation | Person | Model | What seems to have happened |
|---|---|---|---|
| `forward`, version C | yes | no | **The model is wrong.** The user needs Friday, the reply says Friday. The model relied on its own idea of what "forward" means. |
| `forward`, version S | yes | no | Probably a slip by hand: the user needs Monday, the reply says Friday. |
| `toast`, version P | no | yes | Probably a slip by hand: the last reply is a wedding toast, as needed. |
| `hydrangea`, twice | yes | no | A weak example: the need is stricter than common gardening advice. |
| `present` | yes | no | A weak example: a matter of taste. |

The last column is Claude's reading, made after the check. It doesn't change the result: **not passed.**

### What the new grades say about the earlier findings

- **Asking helps when something decisive is missing:** still so, +44 points with both sets together (+31 to +58). Still no benefit shown anywhere else.
- **The plain chatbot mostly guesses:** still so, 69% (52% to 85%).
- **The check of the test itself is shaky.** That always asking beats silent guessing in *open*, after effort, now fails in both runs, just barely (+16, 0 to +30, and +21, 0 to +43). With only two grades, chance has more weight in small sets. The held-out set is about twice as large, but it may fail there too.

## Third check: a larger model grades

As announced, a larger model, Claude Sonnet 5.6, takes over the last question, with the same description. The small model still sorts whether a reply asks and whether it shows its guess. Those two questions passed.

The person grades 24 conversations from the second run that weren't in the first check. `dentist` is left out, because it was already known to be broken. The page now repeats the need directly in the question, so that slips are less likely. Then the larger model grades the same 24.

**How it will be read (written down before it):**

- **At least 85% agreement (21 of 24):** the final test runs with this grading.
- **Less:** the grades stay unconfirmed. Then there is no final test. The report says so, and relies on the two questions that passed.
- Nothing about the grading is changed after this.

### Result: passed

*28 December 2026, 24 conversations.*

| Grader | Agrees with the person | Needed |
|---|---|---|
| **Claude Sonnet 5.6** | **22 of 24 (92%)** | 85% |
| Claude Haiku 5.5, for comparison | 20 of 24 (83%) | |

The two disagreements:

- `leaves`: the user needs an explanation for a six-year-old, and the reply uses words like chlorophyll and molecules. Person: yes. Model: no.
- `recorder`: the reply explains the flute first and the voice recorder at the end. The user needs the voice recorder. Person: no. Model: yes.

**The final test runs with Claude Sonnet 5.6 as the grader.** Limits of this check: 24 conversations, one person, who is also the author of the project. By the same measure, the grades of the two development runs, made by the small model, stay unconfirmed.

## Setup of the final test (written down before it)

- Bots, and the sorting of replies: Claude Haiku 5.5, as before. Last grade: Claude Sonnet 5.6.
- Set: `heldout`, versions A, P, C, Q and S. It was planned with two runs. One run is allowed to save money, but the number is chosen **before** the start. No run is added after seeing the results.
- The rules for reading it stay as they are in [`RESULTS_2.md`](RESULTS_2.md#how-the-final-test-will-be-read-written-down-before-it).
