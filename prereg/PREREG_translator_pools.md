# Translator pools: does a stronger verifier lower certified error? (P8)

Written 2026-12-16 18:39 (IST), before any output from either new translator exists. Drafted on 2 Dec 2026, revised on 13 Dec (δ, the H1 interval, S5, C3, C5), settled on 14 Dec (the decisions below, t1A's build) and given its final schedule on 16 Dec.

This registers the G2 experiment for the ICML 2027 paper: H2 from the 27 Sep plan, plus the generator-free "verifier-only" prediction (the 26 Oct additions doc, item 2). P7 (`PREREG_verifier_ceiling.md`) and its amendment 1 stand unchanged.

## C0. Status and scope

- No translator output from either new model exists when this is committed. The commit hash and time go in `prereg/README.md`.
- Generators: the frozen outputs of Qwen2.5-7B-Instruct, Gemini-3.1-Flash-Lite and Gemini-3.1-Pro. No new generation runs.
- Datasets: SVAMP (1,000), GSM8K (1,319), GSM-Hard (1,319), GSM-Symbolic main (5,000) and p1 (5,000), 13,638 questions in all. Template 76 is excluded from main and p1, with the unfiltered results reported beside them. p2 is out of scope, as in P7.
- Answers are read with `extract_final_v2`. Scoring uses `stage2_lib.answers_match`. GSM-Hard is also scored at the gold's stored precision.
- Verifier semantics are `stage2_lib.verify` as implemented (P7, C1–C4), with Z3 5.3.1 and a 10 s timeout.

## C1. New translators

Each new translator gets only the question, as in Stage 1. It never sees a candidate answer, the gold, or another translator's output.

| ID | Model | Where | Replaces (same family) |
| --- | --- | --- | --- |
| t3L | Qwen2.5-Coder-32B-Instruct | One rented A100 80GB, vLLM, bfloat16 | t3, Qwen2.5-Coder-7B-Instruct |
| t1A | DeepSeek V4.1 Flash (API model `deepseek-flash`), non-thinking mode | DeepSeek API | t1, DeepSeek-Coder-V2-Lite-Instruct |

**Why same-family swaps.** Each new translator replaces the smaller model from its own family. So the contrast changes translator strength while holding family fixed. This matters because P5 found no evidence that family mix helps.

**t1A's build.** DeepSeek's Models & Pricing page maps `deepseek-flash` to DeepSeek-V4.1-Flash-1214: on 14 Dec 2026, and again in its copy of 15 Dec 23:00 UTC, checked on 16 Dec. The 2 Dec draft named the 1017 build, which the alias served then.
- Every response's reported model and `system_fingerprint` are logged.
- If the alias moves to another build during the run, those responses are kept, never re-requested, and the split by build is reported.

**Producer settings, shared with Stage 1:**

- Prompt `p1-v1` (`stage1_lib.build_trans_messages`), unchanged.
- Greedy decoding. On the API: temperature 0, thinking disabled (`{"thinking": {"type": "disabled"}}`).
- At most 768 new tokens (TRANS_MAX_NEW), seed 1234 where the engine takes one.
- t3L: bfloat16 on an A100 80GB (decided 14 Dec), MAX_MODEL_LEN 4096, prefix caching off, enforce_eager.
- **t3L prompt check.** Before any P8 question, t3L renders 5 SVAMP prompts from t3's July rows. They must tokenize to the lengths t3's rows recorded, since the Qwen2.5-Coder models share one tokenizer and chat template. Otherwise t3L stops, and a dated amendment comes before any further run.

**Calls.**
- A failed call (an error, or a reply with no text) is retried up to 6 times and never scored.
- A question that still has no reply after three notebook runs counts as an encoding that certifies nothing.
- Replies that stop at 768 tokens are kept as written, as in Stage 1.

**Engineering.** These follow the standing rules:

- Append-only checkpointed JSONL.
- The ok filter, with failed calls retried and never scored.
- An assert per dataset that the loader's pids are all present.
- A fingerprint guard on producer settings.

## C2. Pools

Every pool has four translators. k ≥ 3 is the headline rule, and k = 4 is secondary.

| Pool | Members | Role |
| --- | --- | --- |
| P0 | t1, t2, t3, t6 (= m4) | Baseline (all P7 numbers) |
| P1 | t1, t2, **t3L**, t6 | Open upgrade only |
| P2 | **t1A**, t2, t3, t6 | API upgrade only |
| P3 | **t1A**, t2, **t3L**, t6 | Both upgrades |

For each pool, CPU work recomputes the vote sets, S_k, C_k and F_k with P7's Phase 1 code. Every generator is then re-verified against the pool. No new generator call is needed.

## C3. Prior exposure

**Seen before this was written:**

- Every P0 quantity: the P7 Phase 0/1 outputs, the T1 overlap, the CVC5 cross-check and the ablations.
- The m4 TOST results, which inform δ (C5).
- The LLM first pass on the 186 Phase 2 problems.
- The 13 Dec analyses of existing data, all on P0 and its subsets. They used only aggregate counts and showed no per-problem result on the 186 Phase 2 problems. They cover:
  - R for every subset of P0's translators and every k, for each generator, including how r_0 tracks R across those subsets.
  - The paired contrasts between generators, and the pooled GEE (S5's form).
  - The paired-variance power check (C5).
  - The matched-coverage baselines on Qwen's answers.
- The outcomes of P9, P10 and P11. None involves t1A or t3L, and P11's MATH problems are outside P8's datasets.

**Unseen:**

- Every t1A and t3L output.
- Every P1–P3 quantity.
- The author's and any second rater's Phase 2 verdicts.

**Sealing (decided 14 Dec).** These pools could unblind Phase 2. A pool's consensus on an F_3 problem hints at which side is right.

- So per-problem P1–P3 results on the 186 problems in P7's Phase 2 packets go into a sealed archive, and only its SHA-256 is recorded.
- They are opened only after the author's Phase 2 verdicts are locked, along with a second rater's if one exists.
- Aggregate counts may be viewed before then. The notebooks print only aggregate counts, and the author does not open the raw t1A and t3L files before the verdicts lock.

## C4. Hypotheses

### H2 (primary): a stronger pool lowers the certificate floor

On the five datasets pooled, P3 puts fewer problems in F_3 than P0, and coverage does not collapse.

- **Test.** An exact one-sided sign test on discordant problems: problems in F_3(P0) but not in F_3(P3), against the reverse. It is pooled over the five datasets on the filtered population, at one-sided α = 0.025.
- **Coverage condition.** |C_3(P3)| ≥ |C_3(P0)| − 0.05·N on every dataset. Without it, the sign test can't count.
- **Decision.**
  - Supported if p < 0.025 and the coverage condition holds.
  - Reversed if the reverse-direction problems outnumber the forward ones.
  - Otherwise not supported.
- **Why the generator-free test is primary.** Its unit is a problem, not a problem–generator pair, so the three generators don't triple-count the same problem.

### H2g (secondary, per generator)

For each of Qwen, Flash-Lite and Pro:

- Report W and R under P0 and P3, with the paired sign test on certified-wrong problems.
- Report the per-dataset difference in R with a paired 90% interval.
- Directional prediction: R(P3) ≤ R(P0) for every generator on GSM-Hard.

### V1 (verifier-only ranking; confirmatory)

r_0 is computed without any generator. Within each of SVAMP, GSM8K and GSM-Hard, the pool order by r_0 at k ≥ 3 matches the pool order by each generator's R.

- The prediction is registered in one form only: the pool with the lowest r_0 has the lowest R for all three generators. It is scored dataset by dataset (9 checks).
- Ties are counted as matches. All 9 are reported.
- **Decision.**
  - Supported if at least 8 of 9 checks match.
  - Failed if 5 or fewer match.
  - Otherwise mixed.

### H1 under the strongest pool (secondary, with a rule)

This is generator invariance under P3.

- **Test.** A paired TOST of R(Pro) − R(Qwen) on SVAMP, GSM8K and GSM-Hard, at α = 0.05 per side (a 90% interval). Pairs come from the 4×4 transition table.
  - **Interval.** The Miettinen–Nurminen score interval for independent arms, shrunk around the estimate by the square root of the paired-to-independent variance ratio. The ratio comes from the delta method on the per-problem table.
    - This is the 27 Sep convention. On 13 Dec it reproduced the stored ratios.
  - A paired bootstrap interval (10,000 resamples over problems) is reported beside it as a check. It carries no decision.
- **Decision.** Equivalent if the 90% interval lies inside ±δ. Different if it excludes 0. Both can hold. Otherwise inconclusive.
- **Margins.** δ = ±2 pp on SVAMP and GSM8K, and ±5 pp on GSM-Hard. Decided 13 Dec, after the power check in C5.
  - The margins were chosen with P0's result seen. P3's result is unseen.
  - Under P0 with independent arms (the registered TOST, reader v2), SVAMP and GSM8K pass at ±2 pp, but GSM-Hard does not pass at ±5 pp (p 0.053).
  - With P0's paired interval, all three lie inside the margins: SVAMP [−0.17, +0.48], GSM8K [−0.78, +0.72] and GSM-Hard [−0.28, +3.44] pp.
- **Equivalence on GSM-Symbolic.** Template-unit zero-cell bounds, as in the 27 Sep TOST, reported without a decision.

### Secondary (no decision)

- S1, memorisation check. Newer models may have seen these benchmarks. On the Phase 2 problems later labelled L, a pool that moves its consensus to the wrong gold is reproducing the label, not encoding the problem. Report how many L-problems leave F_3 under P3 because the consensus moved to the gold. GSM-Symbolic instances act as the less-exposed contrast.
- S2. Everything at k = 4, on unfiltered main, and at GSM-Hard stored precision.
- S3. P1 and P2 separately against P0: which upgrade moves the floor.
- S4. CVC5 1.4.2 re-checks the new votes, and the results are reported under both-solver certification.
- S5. A pooled logistic model of P(wrong | certified).
  - **Fit.** A GEE with independence working correlation.
  - **Standard errors.** Clustered by problem, or by template on GSM-Symbolic.
  - **Fixed effects.** Generator, pool and dataset.
  - **Report.** The pool and generator effects, as odds ratios with 95% intervals.
  - **Datasets left out.** Any dataset with no certified-wrong answer for any generator and pool carries no information on these effects. It is left out of the fit, and its zero counts are reported.
  - **Why not a mixed model** (changed 13 Dec, before any new output). When two generators are both certified on a problem, they always carry the same answer.
    - So a random problem intercept, or an exchangeable working correlation, compares generators within problems, where they cannot differ.
    - On P0 that fit gives OR 1.02 [0.99, 1.04] for Pro vs Qwen, against 1.18 [0.94, 1.48] for the marginal fit.
    - R is a marginal quantity, so the marginal fit is the right one.
- S6. Each new translator's emission rate, certify rate, and share of encodings that certify two values (G0.2 form).

## C5. Power and margin

- H2: the number of discordant problems needed at one-sided α = 0.025 is the same sign-test arithmetic as P7 B5. Six forward problems with none reversed suffice, and 10 with 2 reversed.
- **δ, decided 13 Dec.** The paired-variance power check ran on 13 Dec, before commit.
  - It used P0's per-problem table under `extract_final_v2`.
  - It ran in the cloud workspace on files staged from the laptop, not as a laptop notebook.
  - **Variance ratios.** Under v2, the paired variance is 0.108 (SVAMP), 0.282 (GSM8K) and 0.282 (GSM-Hard) times the independent-arm variance.
    - The 27 Sep values under the as-run reader were 0.11, 0.28 and 0.25.
  - **Paired standard error** of R(Pro) − R(Qwen): 0.17, 0.42 and 1.12 pp.
    - The observed differences were +0.15, −0.03 and +1.61 pp.
  - **Power of the paired TOST** at ±2, ±2 and ±5 pp:
    - 1.00, 1.00 and 0.995 if the true difference is 0.
    - 1.00, 1.00 and 0.92 if it equals the observed difference.
  - **Smallest margin with 80% power:** 0.5–0.6 pp (SVAMP), 1.2 pp (GSM8K) and 3.3–4.4 pp (GSM-Hard).
    - So every margin is reachable, and no dataset is dropped from H1.
  - These figures assume that P3's paired variance is close to P0's.

## C6. Interpretation, fixed now

- **H2 supported.** The floor is partly a verifier property. "Property of the verifier" may be claimed for the size of the drop, scoped to these pools.
- **H2 not supported, coverage holds.** A stronger pool doesn't move the floor. With Phase 2, that points to label defects or problem difficulty. The verifier framing is dropped.
- **H2 fails only on coverage.** The stronger pool abstains more. That is reported as a coverage–risk trade, never as a lower floor.
- **S1 large** (many L-problems leave F_3 toward the gold). H2 cannot be read as strength. The pool is reproducing labels, and that limits the claim.
- **V1 supported.** "Evaluate the verifier once, without a generator" goes in the paper as a measured result.

## C7. Budget and schedule

- **t1A.** About 13,600 calls, roughly 350 input tokens and up to 768 output each. At DeepSeek's off-peak rates on 14–16 Dec ($0.15 per 1M input on a cache miss, $0.60 per 1M output; peak hours cost double), that is about $3–7.
  - Hard cap: $15 over all runs, counted at the billed price.
  - No call starts in DeepSeek's peak hours (01:00–04:00 and 06:00–10:00 UTC, Monday to Friday) or within 15 minutes of them, as in P10's notebook.
- **t3L.** One rented A100 80GB for about 1–2 hours, including the model download.
- **Schedule.**
  - Commit on 16 Dec.
  - t1A off-peak on 17–19 Dec.
  - t3L by 19 Dec.
  - CPU re-verification and analysis by 21 Dec, for the ICML 2027 draft (paper deadline 22 Jan 2027).
  - Per-problem results on the 186 Phase 2 problems are unsealed only after the verdicts lock.

## Decisions (settled by the author)

- [x] P-number P8; file `prereg/PREREG_translator_pools.md`.
- [x] Translators t3L (Qwen2.5-Coder-32B-Instruct) and t1A (DeepSeek V4.1 Flash, `deepseek-flash`, non-thinking), as same-family swaps (14 Dec).
- [x] t3L precision: bfloat16 on an A100 80GB (14 Dec).
- [x] δ for H1: ±2 / ±2 / ±5 pp (13 Dec), after the paired-variance power check (C5).
- [x] Budget: up to $15 for DeepSeek, plus one A100 80GB rental (14 Dec).
- [x] Per-problem results on the 186 Phase 2 problems stay sealed until the verdicts lock (14 Dec).
