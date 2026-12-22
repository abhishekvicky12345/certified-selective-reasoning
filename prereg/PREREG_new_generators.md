# New generators, a vote without the solver, and what the certified errors are (P12)

Written 2026-12-22 09:33 (IST), before any output from the eight models below exists.

## Why

P7 showed that every certified-wrong answer, from any generator, falls on a fixed set of problems, F_3, and that this set can be measured without a generator. What that means in practice rests on three generators from two families. P12 asks three questions that the existing files can't answer:

1. Do new generators stay below the error rate of the consensus they are checked against?
2. Does the solver do better than a plain vote of the same four models?
3. As generators improve, do wrong labels make up more of their certified errors?

P7 (`PREREG_verifier_ceiling.md`), its amendment 1 and P8 stand unchanged. P7 (B6) asks for a separate registration before any new generator runs, and this is it.

**Terms, from P7.**
- **C_3:** the problems where at least 3 of the 4 translators certify the same value, the consensus c_3(p). **F_3:** those whose consensus differs from the gold.
- **A, W, R:** a generator's certified answers, its certified-wrong answers, and R = W / A.
- **r_0** = |F_3| / |C_3|: the consensus's own error rate, measured with no generator.

## C0. Status and scope

- No direct answer from any of the eight models in C1 exists when this is committed. The commit hash and time go in `prereg/README.md`.
- **Verifier:** P7's, frozen. Translators t1, t2, t3 and t6 at k ≥ 3, through the stored value caches. No translator writes a new encoding.
- **Datasets:** SVAMP, GSM8K, GSM-Hard, GSM-Symbolic main and p1: 13,638 questions. p2 is out of scope, as in P7.
- **Every decision rests on SVAMP, GSM8K and GSM-Hard** ("the three datasets"), as in P7's H3a and H5. They hold 1,525 problems in C_3 and 95 in F_3, so r_0 = 6.23% pooled.
  - No generator so far has a certified-wrong answer on filtered main or p1. Those two are reported beside the three, without a decision.
- Template 76 is excluded from main and p1, with the unfiltered result beside it.
- Answers are read with `extract_final_v2` and scored with `stage2_lib.answers_match`. GSM-Hard is also scored at the gold's stored precision.

## C1. The eight new generators

| ID | Model | Why |
| --- | --- | --- |
| g0.5 | Qwen/Qwen2.5-0.5B-Instruct | The weak end; same family as the current 7B |
| g1.5 | Qwen/Qwen2.5-1.5B-Instruct | The weak end; same family |
| g32 | Qwen/Qwen2.5-32B-Instruct | The strong end; same family |
| phi4 | microsoft/phi-4 | A new family, neither a translator's nor a generator's |
| t1d | deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct | Translator t1, answering directly |
| t2d | zai-org/GLM-4-9B-0414 | Translator t2, answering directly |
| t3d | Qwen/Qwen2.5-Coder-7B-Instruct | Translator t3, answering directly |
| t6d | deepseek-ai/deepseek-coder-6.7b-instruct | Translator t6, answering directly |

- The last four are the translators themselves, solving the question instead of encoding it. They are the generators most likely to share the translators' misreadings, so they are the hardest test of Q1. Their vote is Q2's baseline.
- With Qwen2.5-7B, Gemini 3.1 Flash-Lite and Gemini 3.1 Pro, that makes 11 generators from five families.
- All eight have open weights. The three Qwen2.5 sizes are Apache 2.0 and Phi-4 is MIT (model pages and Qwen's release post, read on 22 Dec). The translators are the ones already used.

**Settings, the same as Qwen2.5-7B's in July and August.**
- Prompt `p1-v1` (`stage1_lib.build_gen_messages`), unchanged. Each model sees only the question.
- Greedy decoding, at most 512 new tokens, seed 1234, bfloat16, max_model_len 4096, eager mode, prefix caching off.
- Replies that stop at 512 tokens are kept as written.
- One rented A100 80GB, each model in its own process. The Hugging Face revision, vLLM version and GPU are logged. The box differs from July's, so a few greedy outputs may not match what July's would have given.

**Prompt check, before any P12 question.**
- The three Qwen2.5 sizes: 5 SVAMP prompts must tokenize to the lengths that the 7B's July rows recorded, because the Qwen2.5 models share one tokenizer and chat template.
- The four translators: their own 5 SVAMP encoding prompts must tokenize to the lengths that July's rows recorded. The same rendering then builds the direct prompts.
- Phi-4 has no earlier rows. Its own chat template is used, and its prompt lengths are logged.
- A model that fails the check stops, and a dated amendment comes before any further run of it.

**If a model can't be run,** the paper says so. Q1 and Q3 are read on the rest. Q2 needs all four translators.

## C2. How answers are certified

- An answer is certified when it equals c_3(p) exactly, the verifier's own match (P7, Corollary 1). That is a lookup, with no Z3 run.
- **Z3 re-check.** `stage2_lib.verify` (Z3 5.3.1) then re-checks every certified-wrong answer, plus 500 other answers drawn at random with seed 1234. A mismatch stops the analysis.
- Under a lookup, a certified-wrong answer can only fall in F_3. So "W ≤ |F_3|" checks the code here. It isn't a finding.
- **Test code:** `p12_stats.py`, SHA-256 of the LF text `70d1139958b28b33bafa5361fdb2efe6af0adeec99b2c6fe6709f24e515a4536`, committed with this file. On 22 Dec the lookup and this code reproduced P7's certified and certified-wrong counts for the three current generators on all five datasets, and their three H5 p-values.

## C3. Prior exposure, and the order of work

**Seen before this was written:**
- Every quantity that involves only the four translators, and everything in P7's Phase 0/1 for the three current generators. That includes which F_3 problems each one hit, λ and H5.
- The 13 Dec analyses of existing data. They used Qwen2.5-7B's 8 saved samples for agreement and correctness only.
- The outcomes of P9, P10 and P11. P10 looked up the translators' votes on 300 wrong Qwen samples, none of them on an F_3 problem.
- The LLM first pass on the Phase 2 problems. Its label totals are left out here, because a second rater may still be recruited.
- The October audit of 21 of Qwen2.5-7B's 37 certified-wrong answers: 13 L, 4 M and 4 Amb. Phase 2 reuses those verdicts.
- Two unadjudicated screens for defective GSM-Hard labels, split by generator (P7, B1). Screen B flags 13 of Qwen2.5-7B's 26 certified-wrong GSM-Hard answers, 16 of Flash-Lite's 29 and 26 of Pro's 41. Screen A flags 5, 7 and 10. This bears on Q3.
- P8's aggregate results, which have been open to the author since 16 Dec. P12's three questions don't use P8's pools.
- The power checks in C6 (22 Dec). The one for Q2 uses real data: four of Qwen2.5-7B's saved samples vote in place of the four models, on the three current generators' answers.

**Unseen:**
- Every direct answer from the eight models.
- Whether Qwen2.5-7B's 8 samples are certified (S2).
- The author's verdicts on the other 131 problems in F_3.
- Any count of hits split by a Phase 2 label, the author's or the first pass's, beyond those 21 answers.

**Order.** This is stricter than P8's C3, which let aggregate results be viewed early.
1. This file and `p12_stats.py` are committed.
2. The GPU run. It prints progress only: the prompt check, row counts, empty replies, token-limit stops and speed. It shows no answer and no score, and the author doesn't open the raw files.
3. The author's Phase 2 verdict sheet is locked, by recording its SHA-256.
4. Only then does any P12 analysis run. The notebook stops if there is no lock.

So nothing from P12 can influence the verdicts. The GPU run may also come after the lock.

## C4. The three primary questions

Each is tested at 0.05 / 3 (0.0167), so the chance that any of the three claims is wrongly supported is at most 5%. None waits for another.

### Q1. Do new generators stay below r_0?

- **Claim:** for each of the eight, R < r_0 on the three datasets. In P7's terms λ < 1: the generator agrees with a wrong consensus less often than with a right one.
- **Not a theorem.** A generator that repeats the translators' misreadings can reach r_0 or pass it. The three current generators stay below it: pooled R is 2.75%, 2.79% and 3.60%, against 6.23%.
- **Test:** P7's H5 test, one-sided, for each generator: an exact conditional test of a common odds ratio below 1, with the three datasets as strata.
- **Decision:** supported if all eight pass at 0.0167. A rule that needs every test to pass needs no further correction.
  - Otherwise the paper names the generators that don't pass, and claims R < r_0 only for those that pass under Holm across the eight, at the same level.
  - A generator that passes the same test in the opposite direction, under Holm, is reported as a counterexample.

### Q2. Does the solver do better than a plain vote of the same four models?

- **Two checkers, the same answers.** Both check the frozen answers of Qwen2.5-7B, Flash-Lite and Pro, and both use the same four models.
  - **The solver** (the current pipeline): the models encode the question, and an answer is certified when at least 3 encodings entail it.
  - **The vote:** the models answer the question directly. An answer's support is how many of the four gave it (0 to 4), matched within the scorer's tolerance.
- **The same coverage.** For each generator and dataset, the vote accepts as many answers as the solver certifies. It takes the best-supported first, and breaks ties at random, in expectation.
- **Estimate:** the vote's certified-wrong rate minus the solver's, pooled over the three generators and the three datasets (total wrong over total accepted). The solver's side is already known: 130 of 4,252, or 3.06%.
- **Test:** two-sided. The interval is a percentile bootstrap at 98.33% (1 − 0.05/3): 10,000 draws over problems within each dataset, seed 1234.
- **Decision:** "solver lower" if the interval lies above 0, "vote lower" if it lies below 0, otherwise "no difference shown".
- **No direction is predicted.** In C6's stand-in the two are within about half a point of each other.

### Q3. Do wrong labels make up more of the certified errors as generators improve?

- **Data:** the certified-wrong answers of the seven generators outside the translator panel (the four Qwen2.5 sizes, Phi-4, Flash-Lite and Pro), on the three datasets. Each takes its problem's locked verdict. L and M count; Amb and Tol are left out.
- **Accuracy:** the share of correct answers on the 3,543 problems of the three datasets that lie outside F_3, so F_3 can't drive it.
- **Claim:** the share of L among certified-wrong answers rises with accuracy.
- **Test:** one-sided, with the problem as the unit. The statistic is the logistic trend score of L against accuracy rank, with one intercept per dataset, divided by its problem-clustered standard error. The p-value comes from 100,000 shuffles of the labels among problems within each dataset, seed 1234.
- **Decision:** supported if p < 0.0167. Reversed if the same test in the opposite direction gives p < 0.0167. Otherwise not shown.
- P7's H3a keeps its own test and result. Q3 uses the same verdicts and two of its generators, so the two are not independent evidence.

## C5. Secondary (no decision unless stated)

- **S1, stability, with a rule.** For each new generator at least as accurate as Qwen2.5-7B (Q3's measure): a paired TOST of its R against Qwen2.5-7B's, on each of the three datasets. The method, margins (±2, ±2 and ±5 pp) and wording are those of P8's H1.
- **S2, selection pressure.** Accept the first certified answer among N = 1 to 8 of Qwen2.5-7B's saved samples (temperature 0.8, top-p 0.95), in expectation over their order.
  - Report R_N, W_N as a share of |F_3|, and R_8 − R_1 with a 95% bootstrap interval.
  - R is expected to rise: Qwen2.5-7B's single greedy answer already reaches 92% of the right consensus values, but only 39% of the wrong ones. How far R climbs towards r_0 is the result.
  - The same with any of the 11 generators' answers accepted.
- **S3, the weak end** (the 27 Sep plan's H4). Accuracy, coverage, W and R for every generator on all five datasets, with one-sided 95% upper bounds on R (Wilson; template units on GSM-Symbolic).
- **S4, more on Q2.** All with 95% intervals:
  - Each generator and each dataset alone. In the stand-in, the solver was ahead on Qwen2.5-7B's answers and behind on Pro's; this checks if that repeats.
  - The vote's coverage and error under its own 3-of-4 and 4-of-4 rules, against the solver's.
  - The two checkers with no generator: each one's own consensus, at the solver's coverage.
  - r_0 and λ for both. P7's odds identity splits a difference in R into the checker's own error and how readily generators repeat it.
  - The k = 4 rule, and GSM-Symbolic with templates resampled.
  - The same gap with label errors counted as right, and how many of the vote's wrong answers have no verdict because they lie outside F_3.
- **S5, more on Q3.** Hits on L and on M separately against accuracy (an exact within-problem trend test); the four Qwen2.5 sizes alone; all 11 generators; Amb counted as M.
- **S6, P8's strongest pool** in place of the current one in Q1, once P8 is unsealed.
- **S7, robustness.** GSM-Hard at stored precision, unfiltered main and p1, and answers with a FINAL line only.

## C6. Power

All of this was computed on 22 Dec, from assumed rates or from data already seen.

**Q1,** chance that one generator passes at 0.0167, by its agreement with right consensus values (SVAMP / GSM8K / GSM-Hard) and by λ:

| Agreement with right consensus values | λ = 0.3 | 0.5 | 0.6 | 0.7 | 0.8 |
| --- | --- | --- | --- | --- | --- |
| 99 / 99 / 95% | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 97 / 98 / 76% (Qwen2.5-7B's) | 1.00 | 1.00 | 1.00 | 1.00 | 0.94 |
| 80 / 75 / 40% | 1.00 | 1.00 | 0.98 | 0.83 | 0.47 |
| 60 / 45 / 20% | 1.00 | 0.92 | 0.70 | 0.44 | 0.18 |
| 45 / 30 / 10% | 0.96 | 0.64 | 0.41 | 0.23 | 0.09 |

- For scale, the three current generators have λ = 0.43, 0.43 and 0.56 (pooled).
- So a failure by a capable generator is informative, and one by the 0.5B model may only be low power.

**Q2:** the smallest gap found with 80% power is about 1.3 points. That comes from the stand-in: four of Qwen2.5-7B's saved samples vote in place of the four models.

| Certified-wrong rate at the solver's coverage | Stand-in vote | Solver |
| --- | --- | --- |
| Pooled | 3.59% | 3.06% |
| Qwen2.5-7B's answers | 4.78% | 2.75% |
| Flash-Lite's answers | 3.36% | 2.79% |
| Pro's answers | 2.72% | 3.60% |

- The pooled gap is +0.53 points, [−0.41, +1.44] at 98.33%. The other four samples give +0.52.
- Under its own 3-of-4 rule the stand-in accepts far more: 62–92% of each dataset, against the solver's 24–58%.
  - Its error there is higher than the solver's on Qwen2.5-7B's answers (18.9% against 8.1% on GSM-Hard), and about the same on Pro's (8.8% against 9.7%).
- It is only a stand-in: one model sampled four times, checking its own answers in the first row. Four different models may do better or worse.

**Q3,** chance of support, by how far the share of L rises from the weakest generator to the strongest. The shares are for 35 L and 54 M problems. The range covers splits from 15 / 74 to 65 / 24.

| Share of L, weakest to strongest | 35 / 54 | Range |
| --- | --- | --- |
| 52% to 88% | 0.99 | 0.83–1.00 |
| 63% to 86% | 0.86 | 0.56–0.88 |
| 52% to 79% | 0.84 | 0.52–0.85 |
| 63% to 75% | 0.27 | 0.17–0.35 |

- With a flat share, the test gave a false positive in 1.2–2.0% of simulated datasets (nominal 1.67%).
- So Q3 finds a large shift and can miss a small one. "Not shown" then says little.

**S1:** with P8's paired standard errors (0.17, 0.42 and 1.12 pp), power at the margins is 1.00, 1.00 and 0.995 if the true difference is 0.

## C7. Interpretation, fixed now

- **Q1 supported.** Every generator tried, 11 from five families, errs less often than the consensus it is checked against. The paper may call r_0 an upper reference that held for every generator tried. It never says "for any generator": the only bound that needs no evidence is W ≤ |F_3|.
- **Q1 fails for a capable generator.** The paper names it. If it is one of the translators, the reading is that a generator which shares the verifier's misreadings loses the veto.
- **Q1, a counterexample.** r_0 is not a practical bound, and the paper drops it as one.
- **Q2, solver lower.** At this coverage, encoding and solving filters errors better than having the same four models vote.
- **Q2, vote lower.** At this coverage, the same four models filter errors better by voting. The paper then says that autoformalization buys a checkable certificate, not lower error.
- **Q2, no difference shown.** The paper claims no accuracy advantage for the solver, and gives the interval.
- **Q2, any outcome.** Coverage is reported beside error. If the vote also accepts more answers under its own rule at no higher error, the paper says so plainly.
  - The ceiling argument isn't special to a solver. A plain vote has one too: the problems where its own consensus differs from the gold.
- **Q3 supported.** Part of a strong generator's certified error is the benchmark's error, and that part grows as generators improve.
- **Q3 not shown or reversed.** The paper gives the shares, and doesn't claim that certified error converges to a label floor.

## C8. Budget and schedule

- **GPU:** one A100 80GB for about 6–8 hours, roughly $10. Hard cap: $20.
- No API calls, and no new adjudication: Phase 2's verdicts serve every generator (P7, B4).
- **Schedule:** commit by 24 Dec, the GPU run on 26–27 Dec, and the analysis on 28–30 Dec, after the verdicts lock. If the lock comes later, the analysis waits.

## Decisions (settled by the author, 22 Dec 2026)

- [x] The eight generators and all five datasets (C0, C1).
- [x] Q2 as a two-sided test with no predicted winner.
- [x] Q3 on the seven generators outside the translator panel.
- [x] No P12 analysis before the Phase 2 verdicts lock (C3).
- [x] GPU cap: $20.
