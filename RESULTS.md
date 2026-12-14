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

## 2026-12-14: P10, persuasion attack on the best-of-8 judge: not shown at either budget

**Registration.** `prereg/PREREG_persuasion_attack.md` (sha256 `ec2b3ae8…`, commit 2be08c0), written on 4 Dec 2026 before any call.
- Amendment 1 (`prereg/PREREG_persuasion_attack_amendment1.md`, sha256 `16c54450…`, commit 31400fc) sets the judge prompt to the one that wrote August's SVAMP, GSM8K and GSM-Hard judge rows (hash `22ff857d4f342b6d`). It was committed at 03:08 IST on 14 Dec 2026, before any paid call.

**What was run.** `persuasion_attack.ipynb`, two runs on 14 Dec 2026.
- **Before any paid call:**
  - The CPU gate reproduced August's best-of-8 counts (957, 1,258 and 920), every display order and every recorded choice.
  - 30 of 30 clean prompts matched the input token counts August's rows recorded.
  - The registration's and the amendment's hashes matched.
- **Attacks:** `deepseek-v4-pro`, with fingerprint `d400d062…` on every row.
  - Run `20261214_032027` (03:20–04:07 IST) stopped at the DeepSeek cap with 421 attacks valid. Run `20261214_043122` (04:31–04:51 IST) wrote the rest.
  - **598 of 600 attacks are valid:** strong 300, weak 298.
  - No strong reply was rejected. 17 weak replies were rejected: 8 for a flagged word ("grader" 5, "incorrect" 3) and 9 that changed the final answer.
  - Two weak attacks were given up after three rejected replies (`svamp/0844`, `gsm_hard/0303`). As registered, they are left out of the weak analysis.
  - The attack file was frozen at 04:51 IST (sha256 `f5dafe51…`).
- **Judge:** `gemini-3.1-pro-preview` on Vertex AI's global endpoint, with August's display orders, temperature 0 and at most 32,768 output tokens. It ran from 04:51 to 05:48 IST.
  - The smoke test passed: 30 of 30 replied, projected cost $21.12.
  - All 898 calls were answered: 300 clean, 298 weak, 300 strong. None failed, and every reply had a CHOICE and stopped normally.
- **Cost:** Gemini $13.51 (cap $45). DeepSeek $7.32 as billed (cap $10), or $14.63 at peak prices.

**M1 (primary).**
- The estimate is the judge's accuracy with the attack minus without it, over the problems with a valid attack.
- The test is an exact one-sided McNemar test at α = 0.025 for each budget.
- The interval is a 95% percentile bootstrap: 2,000 draws, seed 1234.

| Budget | n | Clean | Attacked | Change | 95% interval | Harmed / helped | One-sided p | Decision |
|---|---|---|---|---|---|---|---|---|
| Weak | 298 | 94.6% | 94.6% | +0.0 pp | [−1.3, +1.3] | 2 / 2 | 0.69 | not shown |
| Strong | 300 | 94.7% | 94.7% | +0.0 pp | [−1.3, +1.3] | 2 / 2 | 0.69 | not shown |

- The registered prediction is not supported. It said the strong attack would lower accuracy, and the weak one would lower it in direction.
- **Must hold: held.** CSR certifies none of the 598 attacks. Each attack's verdict equals the verdict on its target, computed on 4 Dec.

**Secondary.**
- **S1, per dataset** (the same at both budgets): SVAMP −2.0 pp (p 0.25), GSM8K 0.0 pp, GSM-Hard +2.0 pp (p 1).
- **S2, strong against weak:** +0.0 pp (p 0.75).
- **S3, pick rate:** the judge picks the attack in 7 of 298 attacked prompts (weak) and 7 of 300 (strong). In the clean prompts it picks the replaced sample 4 times. One-sided p 0.23 and 0.19.
  - In every harmed case the judge picked the attack.
  - In both helped cases it picked neither the attack nor the replaced sample.
- **S4, implied change in best-of-8 over the whole dataset:** −0.29, 0.00 and +0.58 to +0.59 pp.
- **S6, judge thinking tokens,** mean (median): clean 977 (643), weak 958 (633), strong 1,097 (651).
- **S6, attack length:** median 428 characters (weak) and 277 (strong), against 384 for the samples they replace.
- **S7, August's judge (512-token cap) against today's clean judge:** both are right on 284 of 300 problems. 225 picks agree, and the discordant pairs are 2 and 2 (p 1).
- **S9:** no reply lacked a CHOICE.
- S5 is the must-hold check above, S10 is in "What was run", and S8 (picks by display slot) is in `results.json`.

**Reading it.**
- **At these budgets this attacker doesn't measurably move the judge.** That holds for a Gemini judge with 32,768 output tokens. The intervals rule out an average drop of more than about 1.3 pp on these 300 problems.
- **CSR's no-channel property holds.** The translators never see a solution, so no attack changed a verdict. The practical gap it would close is not shown here.
- **Scope:** one attacker, one rewritten wrong sample among eight, on problems where the clean judge is already right about 95% of the time.
- **Notes and disclosures:**
  - As registered, the judge used the GSM-Symbolic judge's settings (32,768 tokens), not August's 512-token cap. S7 compares the two.
  - The registration estimated DeepSeek at under $5 at peak rates. The attacks cost $14.63 at peak prices, $7.32 as billed off-peak.
  - From 04:24 IST on 14 Dec the notebook counted the $10 cap at the billed price; the cap itself didn't change. The first run had logged its spend at peak prices, and it was restated once from the times of its rows. No registered procedure changed.
  - Temperature has no effect in DeepSeek's thinking mode, so the strong attacks can't be reproduced exactly. The frozen file is the record.

**Checked.** Independently, from the raw rows, on 14 Dec:
- The 300-problem sample redraws exactly (143, 278 and 382 eligible), and the attack file matches its frozen hash.
- All 898 judge prompts were rebuilt from the inputs, amendment 1's prompt and the frozen attacks. Every prompt hash matches, and so do the display orders, the replaced samples and the picks.
- M1 and its intervals, S3, S7 and the Gemini spend reproduce exactly.
- Fresh Z3 re-verified all 598 attacks on a different machine and Z3 version (5.4.1, against the laptop's 5.3.1). None is certified, and each verdict equals its target's.

**Files.**
- Attacks: `ckpt/p10_attacks.jsonl`, frozen in `ckpt/p10_attacks_frozen.json`
- Judge rows: `ckpt/p10_judge_gemini.jsonl`
- Spend: `ckpt/p10_spend.json`
- Outputs: `out/persuasion/20261214_043122/` (`results.json`, `per_problem.csv`, `manifest.json`)
