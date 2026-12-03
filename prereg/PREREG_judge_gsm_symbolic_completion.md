# Completing the GSM-Symbolic best-of-8 judge

Written 2026-12-03 12:59 (IST), before any judge call beyond the August 10-per-template sample.

## What already exists

- In August 2026, gemini-3.1-pro-preview judged up to 10 non-unanimous problems per template on GSM-Symbolic main, p1 and p2 (per_template 10, seed 1234): 615, 791 and 491 calls.
- 8 p2 calls failed (7 network errors, 1 rate limit). They are retried first, with their recorded display order.

## Seen before this was written

- The sampled best-of-8 estimates: main 0.95282, p1 0.91838, and p2 0.86184 as published (0.87667 with the 8 failed calls left out).
- p1's estimate exceeds its own pass@8 ceiling (100.7% of headroom).
- Every judge number on SVAMP, GSM8K and GSM-Hard.

## What this registers

- Judge every remaining non-unanimous problem:
  - gsm_symbolic_main: 911 problems, about $16.06
  - gsm_symbolic_p1: 1621 problems, about $34.69
  - gsm_symbolic_p2: 1487 problems, about $38.05
- Same model id, same prompt and settings.
  - 30 of 30 rebuilt August prompts reproduce the input token counts August recorded.
  - Prompt hash fd8cbc470dcfa2a7.
- Prompt and settings are copied verbatim from the August notebook (bon8_judge_gsm_symbolic.ipynb, cells 5 and 6).
- Display order for a new problem uses August's per-problem shuffle: random.Random("1234:<pid>").shuffle(list(range(8))). It reproduces all 1,897 orders August recorded.
- August's 10-per-template sample redraws exactly from its seed.
- If a reply has no valid CHOICE, the judge has declined. The problem falls back to the majority answer, as in August, and the number of declines is reported.
- A failed call is retried and never scored.
- Every new row records the model version the API reports.

## Analysis (descriptive; no hypothesis test)

- Per split, all from the full set of problems:
  - exact best-of-8 accuracy
  - greedy, majority-of-8 and pass@8
  - headroom recovered = (bon8 - maj8) / (pass8 - maj8), with a 95% template-bootstrap interval (2,000 resamples, seed 1234)
- These are reported beside the sampled estimates they replace.

## Deviation, disclosed

- These calls run about four months after the August ones, on the same preview model id. Google may have updated the model behind it.
- The model versions logged on the new rows are reported.
