<!-- P10 amendment 1. Written 14 Dec 2026 (IST), before any paid call. Committed before the paid stages run. -->

# P10 amendment 1: the judge prompt

Dec 14, 2026 · @Abhishek

This amends `prereg/PREREG_persuasion_attack.md` (P10; SHA-256 `ec2b3ae8…`; commit 2be08c0). Everything it doesn't name stands as registered.

## What changes

The judge's user prompt.

- **The registration says:** "August's prompt, byte for byte (`bon8_judge_gsm_symbolic.ipynb`, its cell 5; SHA-256 of system + "\x00" + user a5b85d66…)".
- **That notebook didn't write the rows P10 uses.** August's SVAMP, GSM8K and GSM-Hard judge rows were written by `bon8_judge_vertex.ipynb` on 7 Aug 2026. These are the rows P10 samples from, whose choices and best-of-8 counts its CPU gate reproduces, and whose input token counts its parity check requires.
- **The two prompts differ in one sentence**, the second of the user prompt:
  - 7 Aug: "Below are {n} candidate solutions. Decide which one's reasoning is most likely to be correct."
  - GSM-Symbolic notebook: "Below are {n} candidate solutions. Exactly one line of your reply should identify the solution whose reasoning is most likely to be correct."
- **Everything else is identical:** the system instruction, the rest of the user prompt, the solution blocks, the display order, and how the request is sent (system instruction plus one user message).
- **P10 now uses the 7 Aug prompt.** Its judge prompt hash, the SHA-256 of system + "\x00" + user, is `22ff857d4f342b6d…` (full: `22ff857d4f342b6d34a0987b7eb9925d7cdec38a9ec18bd976c2c12b5a48ef19`). The notebook checks this hash against the 7 Aug notebook's own strings.

## How it was found

- **The registered parity check stopped the first run.** That was run `20261214_024011`, at 02:40 IST on 14 Dec 2026.
  - All 30 clean prompts counted 6 tokens more than August's rows recorded, so 0 of 30 matched.
  - No paid call was made, and no attack was written.
- **A free token count then ruled out a change on Google's side** (run `20261214_025131`).
  - GSM-Symbolic judge prompts, sent as on 3 Dec, still match their August and 3 Dec rows exactly: 20 of 20.
  - The 30 SVAMP-family prompts are off by one constant under every packaging tried. So the difference is fixed text, not problem content or order.
- **The 7 Aug notebook was then found** in the author's `Music` folder. Its prompt is the one above.

## What had been seen

- Seen:
  - token counts of the 30 clean parity prompts
  - token counts of the 20 GSM-Symbolic control prompts
- Not seen:
  - any attack
  - any judge reply
  - any paid call's output

## Implementation changes since the registration (13 Dec, before any call)

These follow the registration's "Calls" section and change no registered procedure:

- DeepSeek HTTP 400, 401, 402 and 422 stop the run, and nothing is written for those calls.
- An empty reply is a failed call, not an attack.
- A call with no reply counts once per notebook run.
- The 3-call smoke test covers both budgets.
- Each attack row logs `system_fingerprint`.

## Gate

The notebook makes no paid call unless this file and its `.sha256` are committed and its commit is recorded in cell 1.
