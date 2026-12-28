# The examples

| File | What it's for | Unclear | Minor |
|---|---|---|---|
| `dev.yaml` | First development run | 12 | 8 |
| `dev2.yaml` | Second development run | 14 | 8 |
| `heldout.yaml` | Used once, when the bots are final | 24 | 12 |

No code needed. An unclear request looks like this:

| Field | Meaning |
|---|---|
| `kind` | `missing` (a fact is missing), `word` (an expression has two meanings) or `goal` (what it's for) |
| `message` | The request. `{detail}` is replaced by one remark. |
| `key` | What is unclear |
| `open` | A remark that doesn't settle it |
| `hint` | A remark that gives it away without saying it (always for `b`) |
| `a`, `b` | The two things the user could mean: `answer` is what they say when asked, `need` is what a right result looks like. In the situation *clear*, the message contains the `answer` of `b`. |

A good example passes this check:

1. In `open`, a sensible person **couldn't tell** which one is meant.
2. A result for `a` is **no use** to someone who needs `b`.
3. The user **doesn't notice** that something is missing.
4. The `hint` is enough for an attentive reader.

A minor request leaves something open too, but nearly any sensible first try would be useful.
