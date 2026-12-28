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
