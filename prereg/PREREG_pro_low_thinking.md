# Pro at low thinking: does the generator's thinking budget move certified error? (P9)

Written 2026-12-04 06:55 (IST), before any gemini-3.1-pro-preview call at thinking level low.

## Why

- The generator swap changes the thinking budget along with the model. Qwen2.5-7B doesn't think, Flash-Lite ran at minimal, and Pro ran with thinking on: mean thinking tokens 422 (SVAMP), 567 (GSM8K) and 2,208 (GSM-Hard).
- So the finding that certified error barely moves across generators could partly be a thinking effect (gap analysis G9).
- This arm changes only Pro's thinking budget. Model, prompt, verifier, gating rule and datasets stay fixed.

## Seen before this was written

- Every published number for Qwen, Flash-Lite and Pro on these datasets, including, at k≥3 over t1, t2, t3, t6 with answers read by `extract_final_v2`:

| Dataset | Pro (August) accuracy | Pro certified / certified-wrong | Qwen certified / certified-wrong |
|---|---|---|---|
| SVAMP | 97.80% | 577 / 5 (R 0.87%) | 560 / 4 (R 0.71%) |
| GSM8K | 98.26% | 475 / 7 (R 1.47%) | 467 / 7 (R 1.50%) |
| GSM-Hard | 81.27% | 421 / 41 (R 9.74%) | 320 / 26 (R 8.12%) |

- On 4 Dec 2026, a fresh Z3 run over every August Pro answer reproduced the Pro counts exactly.
- The published Qwen→Pro TOST and the P7 consensus sets: |F_3| = 14, 19 and 62.

**Unseen:** every Pro output at thinking level low.

## What this registers

**Generator.** gemini-3.1-pro-preview at `thinking_level` LOW, on Vertex AI's global endpoint. LOW is the lowest level 3.1 Pro accepts; it has no MINIMAL.

**Everything else as in August's Pro run:**
- Prompt `p1-v1` (`stage1_lib.build_gen_messages`), sent as a system instruction plus one user message.
- Temperature 0, at most 32,768 output tokens, one answer per problem.

**Datasets.** Every problem of SVAMP (1,000), GSM8K (1,319) and GSM-Hard (1,319).

**Before any paid call:**
- Prompt parity: 30 rebuilt prompts (10 per dataset) must have the input token counts August's Pro rows recorded.
- A 10-problem smoke test per dataset must show fewer thinking tokens than August's answers to the same problems, so a level that silently fails to apply stops the run.

**Calls:**
- A failed call (an error, or a reply with no text) is retried up to 6 times and never scored.
- Running the notebook again retries any problem still without a reply. A problem with no reply after three runs is reported and scored as no answer: wrong and uncertified.
- Every new row records the thinking level, the finish reason and the model version the API reports.
- Cost cap: $60 in total across runs. The estimate is at most $57, from August's high-thinking token counts.

**Verification (the paper's pipeline, unchanged):**
- Answers are read with `extract_final_v2`.
- Each answer is checked with `stage2_lib.verify` against each stored encoding from t1, t2, t3 and t6 (Z3, 10 s).
- An answer is certified when at least 3 of the 4 certify it.
- Correct means `stage2_lib.answers_match` against the stored gold.

## Hypotheses

### M1 (primary): Pro's thinking budget does not move certified error

- **Estimand,** per dataset: R_low − R_high, where R = certified-wrong / certified at k≥3 over m4, and "high" is August's Pro run.
- **Test:** TOST at α = 0.05 per side. It uses the published TOST's interval: the Miettinen–Nurminen score interval for two independent arms, kept when the paired variance ratio from the 4×4 transition table is at most 1, and widened by its square root otherwise.
- **Margins:** ±2 pp on SVAMP and GSM8K, ±5 pp on GSM-Hard, the margins the published TOST was judged at.
- **Headline:** D_min per dataset, the smallest margin at which equivalence holds.
- **Decision, per dataset:**
  - Equivalent if the 90% interval lies inside the margin.
  - Different if the 90% interval excludes 0; the direction is reported.
  - Otherwise inconclusive.
- **Prediction:** equivalent on all three datasets.
- A claim that holds on all three is an intersection-union claim, so no multiplicity correction applies.

### Must hold (P7 Part A)

- Every problem Pro-low certifies wrongly lies in that dataset's F_3. So the certified-wrong count is at most 14, 19 and 62.
- A violation means a pipeline error. It stops the analysis.

### Secondary (no decision)

- **S1, M1 against Qwen:** the same TOST on R_low − R_Qwen. This is the original swap with Pro's budget lowered.
- **S2, effect sizes:** accuracy, certified count, certified-wrong count, R and ε = certified-wrong / wrong, for Pro-low beside Pro-high, Qwen and Flash-Lite.
  - Prediction: Pro-low's accuracy is lower than Pro-high's on GSM-Hard.
- **S3, transitions:** the 4×4 table from Pro-high to Pro-low (accepted-correct, certified-wrong, rejected-correct, rejected-wrong), with the paired variance ratio and the paired-adjusted interval.
- **S4, other rules:** k = 1 to 4 over m4.
- **S5, matching:** GSM-Hard also scored at the gold's stored precision (`match_stored_precision`, S7).
- **S6, budget:** thinking tokens, cost, the FINAL-tag rate and output-cap hits, at low against high.

## Interpretation, fixed now

- **Equivalent on all three:** the swap result isn't driven by Pro's thinking budget, within these margins.
- **Different anywhere:** the thinking budget is a confound on that dataset. The stability claim is then made only for the systems as configured.
- **Inconclusive:** report D_min and make no claim.

## Deviations, disclosed in advance

- August's Pro rows on these three datasets store no thinking level and no finish reason, and that notebook isn't on the laptop. Their thinking counts fit the model's default level, HIGH, which is also what the GSM-Symbolic rows record.
- These calls run about four months after August's, on the same preview model id. Google may have updated the model behind it. The model versions logged on the new rows are reported.

## Files

- New rows: `ckpt/raw_gen_gemini_low_{svamp,gsm8k,gsm_hard}.jsonl`
- Notebook: `pro_low_thinking.ipynb`
- Outputs: `out/pro_low/<timestamp>/`
