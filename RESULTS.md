# RESULTS

Append-only log of what each registered run in `prereg/` found, written once the run has finished and been checked.
Add new entries at the bottom. Never edit an old entry; correct it with a new one (and in `CORRECTIONS.md` if a published number changes).

## 2026-12-13: P9, Pro at thinking level LOW: certified error equivalent to August's on all three datasets

**Registration.** `prereg/PREREG_pro_low_thinking.md` (sha256 `4770de0b…`, commit 2be08c0), written on 4 Dec 2026 before any call.

**What was run.** `pro_low_thinking.ipynb`, run `20261212_215644`. The calls ran from 22:01 IST on 12 Dec to 00:22 IST on 13 Dec 2026.
- `gemini-3.1-pro-preview` at thinking level LOW. As in August: prompt p1-v1 (hash `feb83e15f6b228ef`), temperature 0, at most 32,768 output tokens.
- The checking pipeline was unchanged: translators t1, t2, t3, t6; Z3 with a 10 s limit; k≥3; answers read with `extract_final_v2`.
- Before any call:
  - Gate A reproduced all 9 published (correct, certified, certified-wrong) cells for Qwen, Flash-Lite and Pro by fresh Z3.
  - 30 of 30 prompts matched the input token counts August's rows recorded.
  - The registration's hash matched.
- All 3,638 problems were answered. No call failed, no reply stopped at the output limit, and every reply has a FINAL line.
- Every row gives the model version only as `gemini-3.1-pro-preview`; the API reports no build.
- Cost: $23.62 (cap $60).
- The level took effect. Mean thinking tokens, low against August's high: SVAMP 173 vs 422, GSM8K 265 vs 567, GSM-Hard 638 vs 2,208.

**M1 (primary).**
- R = certified-wrong / certified, at k≥3 over t1, t2, t3, t6.
- The test is TOST at α = 0.05 per side, on the Miettinen–Nurminen interval.
- The paired variance ratios (0.110, 0.000 and 0.058) are below 1, so the interval is not widened.

| Dataset | High (August) | Low | R_low − R_high | 90% interval | D_min | Margin | TOST p | Decision |
|---|---|---|---|---|---|---|---|---|
| SVAMP | 5/577 (0.87%) | 4/577 (0.69%) | −0.17 pp | [−1.16, +0.77] | 1.16 | ±2 | 0.0042 | equivalent |
| GSM8K | 7/475 (1.47%) | 7/474 (1.48%) | +0.00 pp | [−1.40, +1.40] | 1.40 | ±2 | 0.0134 | equivalent |
| GSM-Hard | 41/421 (9.74%) | 38/411 (9.25%) | −0.49 pp | [−3.87, +2.89] | 3.87 | ±5 | 0.0147 | equivalent |

- The registered prediction, equivalent on all three, is supported.
- **Must hold (P7 Part A): held.** Every certified-wrong answer at low lies in its dataset's F_3: 4, 7 and 38 answers, against limits of 14, 19 and 62.

**Secondary.**
- **S1, against Qwen:** equivalent on all three.
  - 90% intervals: SVAMP [−0.97, +0.91], GSM8K [−1.44, +1.38], GSM-Hard [−2.43, +4.55].
  - TOST p: 0.0024, 0.0148 and 0.0315.
- **S2, accuracy, high → low:** SVAMP 97.80% → 97.60%, GSM8K 98.26% → 97.95%, GSM-Hard 81.27% → 80.89% (1,072 → 1,067 correct). On GSM-Hard the predicted direction held, by 5 problems.
- **S3, certified-wrong sets:** they barely change. SVAMP keeps 4 of its 5 and GSM8K all 7. GSM-Hard keeps 37 of its 41 and gains 1 new one (`gsm_hard/1315`).
- **S5, GSM-Hard at the gold's stored precision** (correct / certified / certified-wrong): high 1,058/421/45, low 1,048/411/42.
- S4 (k = 1 to 4) and S6 (budget) are in `results.json`.

**Reading it.**
- **"Equivalent" means within absolute margins.** The intervals' upper ends still allow R at low to reach about 1.9× August's on SVAMP and GSM8K (1.64% against 0.87%, 2.88% against 1.47%), and 1.3× on GSM-Hard (12.63% against 9.74%).
- **Lowering the level was a weak change.** Thinking fell 53–71%, but accuracy moved only 0.2–0.4 pp and most answers stayed the same. So P9 rules out Pro's thinking budget as what drives the swap result. It doesn't test capability.
- **The two runs are four months apart** on the same preview model id, and no build is reported. The comparison therefore includes any model update since August, as the registration discloses.

**Checked.** Independently, from the raw rows, on 13 Dec:
- Fresh Z3 re-certified all 7,276 Pro answers. It ran on a different machine and a different Z3 version (5.4.1, against the laptop's 5.3.1). It reproduced every count, high and low.
- A separate Miettinen–Nurminen implementation reproduced every interval and TOST p above. It was first validated on Newcombe (1998) example (a) and on the four published flatness-TOST intervals.

**Files.**
- Rows: `ckpt/raw_gen_gemini_low_{svamp,gsm8k,gsm_hard}.jsonl`
- Spend: `ckpt/gen_low_spend.json`
- Outputs: `out/pro_low/20261212_215644/` (`results.json`, `m1_s1.csv`, `s2_effects.csv`, `manifest.json`)
- The August files are unchanged.
