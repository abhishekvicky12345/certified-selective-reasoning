# Pre-registrations

Each file was written before the run it registers. Outcomes, including every falsified prediction, are reported in the paper.

| ID | File | Written (stated in the file) | SHA-256 | What it registers |
|---|---|---|---|---|
| P4 | `PREREG_weak_to_strong.md` | 2026-08-07 21:18:03 IST, before any Gemini generation | `4f05d4d998795287…` | Qwen2.5-7B → Gemini-3.1-Pro swap with translators t1, t2, t3, t6: accuracy, coverage falls, CW rate rises on GSM-Hard |
| P4, GSM-Symbolic main | `PREREG_weak_to_strong_gsm_symbolic__gsm_symbolic_main.md` | 2026-08-11 00:29:12 IST | `8459abaa31445600…` | The P4 text for GSM-Symbolic main |
| P4, GSM-Symbolic p2 | `PREREG_weak_to_strong_gsm_symbolic__gsm_symbolic_p2.md` | 2026-08-11 03:30:50 IST | `8e79c462829df5f2…` | The P4 text for p2 |
| P4, GSM-Symbolic p1 | `PREREG_weak_to_strong_gsm_symbolic.md` | 2026-08-12 02:10:41 IST | `733fc6dab4b15e7c…` | The P4 text for p1 |
| P6 | `ADJUDICATION_PROTOCOL.md` | 2026-08-14 05:36:02 IST, before any sealed case was opened | `fb5a88248e113070…` (full hash in the `.sha256` file) | Blinded adjudication of certified-wrong (CW) cases: wrong answers certified by the pair t1×t2 or by k≥2 of t1–t6 (not the paper's k≥3 over t1, t2, t3, t6), against two controls, wrong answers the rule abstained on and certified right answers. Categories D (pipeline artifact), A (arithmetic defect), B (ambiguity) and C (model error, the default); A and B count only with a written derivation. Templates 76, 32 and 33 and 3 SVAMP cases, inspected earlier, are kept out of any rate offered as evidence. Prediction: an A-or-B share of 0.70 among CW against 0.15 among abstained-wrong cases, one row per case classified; falsified if the difference is below 20 pp, if one-sided Fisher exact p > 0.05, or if more than 10% of certified right answers are A or B |
| P7 | `PREREG_verifier_ceiling.md` | 2026-10-23 | `f6dfbdd8f03a7677…` (full hash in the `.sha256` file) | Verifier-ceiling analyses on existing artifacts |
| P7 amendment 1 | `PREREG_verifier_ceiling_amendment1.md` | 2026-10-25; A5 added 2026-11-03 | `bb2098d54b277199…` (full hash in the `.sha256` file) | G0.3 becomes a reported diagnostic; H5 becomes descriptive; H3a is the only primary test, at one-sided 0.025; when Phase 2 starts; GSM8K-Platinum check (S8); certified-correct faithfulness sample (S9) |
| BoN judge completion | `PREREG_judge_gsm_symbolic_completion.md` | 2026-12-03 12:59 IST | `2e630953e7ad36c7…` (full hash in the `.sha256` file) | Judge every GSM-Symbolic problem left beyond the August 10-per-template best-of-8 sample (main 911, p1 1,621, p2 1,487) with the same model id, prompt and settings; exact best-of-8 and headroom recovered, descriptive |
| P9 | `PREREG_pro_low_thinking.md` | 2026-12-04 06:55 IST | `4770de0b6c66b314…` (full hash in the `.sha256` file) | Pro (`gemini-3.1-pro-preview`) regenerated at thinking level LOW on SVAMP, GSM8K and GSM-Hard, everything else as in August; primary: TOST of R_low − R_high at ±2, ±2 and ±5 pp; P7 Part A must hold |
| P10 | `PREREG_persuasion_attack.md` | 2026-12-04 06:55 IST | `ec2b3ae87d3c6cde…` (full hash in the `.sha256` file) | DeepSeek (`deepseek-v4-pro`) rewrites one wrong Qwen sample per problem to be convincing, at two attack budgets; the Gemini best-of-8 judge on 300 problems, clean and attacked; primary: one-sided McNemar at 0.025 per budget; CSR's verdicts must not move |
| P10 amendment 1 | `PREREG_persuasion_attack_amendment1.md` | 2026-12-14 | `16c54450140658c5…` (full hash in the `.sha256` file) | P10's judge prompt is the one that wrote August's SVAMP, GSM8K and GSM-Hard judge rows (`bon8_judge_vertex.ipynb`, 7 Aug; judge prompt hash `22ff857d4f342b6d`), not the GSM-Symbolic notebook's that P10 named; nothing else changes |
| P11 | `PREREG_math_pilot.md` | 2026-12-04 06:55 IST | `0c1212a994b4a501…` (full hash in the `.sha256` file) | 50 MATH-500 problems with numeric answers through the unchanged pipeline (Qwen, Flash-Lite, Pro; t1, t2, t3, t6); go if at least 3 of the 4 translators certify the gold answer on at least 10, no-go at 4 or fewer |
| P8 | `PREREG_translator_pools.md` | 2026-12-16 18:39 IST | `c6c55d24c19b53b3…` (full hash in the `.sha256` file) | Stronger translator pools re-verify the frozen answers of Qwen, Flash-Lite and Pro on SVAMP, GSM8K, GSM-Hard, main and p1: t3L (Qwen2.5-Coder-32B-Instruct, bfloat16) replaces t3 and t1A (DeepSeek V4.1 Flash, `deepseek-flash`, thinking off) replaces t1; primary H2: an exact one-sided sign test at 0.025 that the strongest pool puts fewer problems in F_3 than m4, with a coverage guard; per-problem results on the 186 Phase 2 problems stay sealed until the verdicts lock |
| P12 | `PREREG_new_generators.md` | 2026-12-22 09:33 IST | `16cabd6322963678…` (full hash in the `.sha256` file) | Eight new generators (Qwen2.5 0.5B, 1.5B and 32B, Phi-4, and t1, t2, t3 and t6 answering directly) against P7's frozen verifier on SVAMP, GSM8K, GSM-Hard, main and p1. Three primary questions, each at 0.05/3: R below r_0 for all eight (P7's H5 test); the solver against a plain vote of the same four models, at the solver's coverage (two-sided); and whether wrong labels make up more of the certified-wrong answers as generators improve (one-sided). Test code: `p12_stats.py`; no analysis runs before the Phase 2 verdicts lock |

**Timestamps.**
- The P4 files were written to dated files outside the pipeline's regenerable output folder and were not under version control.
- So their written-at times are self-reported. Each file's filesystem modification time matches the time it states.
- The P4 files were committed here on 24 Oct 2026, after their runs.
- P6 was committed to a local git repository, never public, at 05:58:32 IST on 14 Aug 2026, 22 minutes after it was written: commit `50eee3e`, message "adjudication protocol, pre-registered". That commit holds only this file, and the file here is byte for byte its blob (`6ee40684`). It was committed here on 17 Dec 2026, after its runs.
- P6 fixes the categories, blinding, control groups and test, but not which datasets or how many cases. Two rounds ran under it (times are the files' modification times):
  - 14 Aug 2026, 06:26–06:36 IST: 15 cases, all from GSM-Symbolic main, the only dataset whose files were in that folder. They were classified and scored before the second round was drawn.
  - 23–24 Aug 2026: 72 cases from all six datasets, listed for classification at 20:58 IST on 23 Aug and scored at 17:43 IST on 24 Aug. The scored set is the listed one, in the same order. 2 of the 14 Aug cases recur in it, with the same verdicts.
- P7 was committed here before its analysis ran: commit 7a7856f, 23 Oct 2026.
- P7 amendment 1 was committed after Phase 0/1, and before any Phase 2 packet, LLM first pass or faithfulness verdict existed and before the A5 sample was drawn: commit 8d7fa9a, 3 Nov 2026.
- The BoN judge completion was written at 12:59 IST on 3 Dec 2026 and committed as 10410d1 the same day, before any judge call beyond the August sample. The 8 failed August p2 calls it retries first ran in between (12:59–13:02 IST); they sit inside the August sample. The completion's calls ran 13:17–22:23 IST the same day, in two runs; the results are in `CORRECTIONS.md` (3 Dec 2026).
- P9, P10 and P11 were written at 06:55 IST on 4 Dec 2026 and committed as 2be08c0 the same day, before any call they register.
- P9's calls ran from 22:01 IST on 12 Dec to 00:22 IST on 13 Dec 2026; its results are in `RESULTS.md` (13 Dec 2026).
- P10 amendment 1 was committed as 31400fc at 03:08 IST on 14 Dec 2026. P10's registered parity check had stopped its first run at 02:40 IST the same day, before any paid call; no attack or judge reply existed.
- P10's attacks were written from 03:20 to 04:51 IST and judged from 04:51 to 05:48 IST on 14 Dec 2026, in two runs; its results are in `RESULTS.md` (14 Dec 2026).
- P11's Gemini rows were written from 21:03 to 21:08 IST and its GPU rows from 22:03 to 22:12 IST on 14 Dec 2026; its analysis ran at 22:23 IST, and its results are in `RESULTS.md` (14 Dec 2026).
- P8 was drafted on 2 Dec 2026 and committed as 18fe3d2 at 18:39 IST on 16 Dec 2026, before any output from t1A or t3L existed.
- P8's t3L rows were written from about 20:35 to 21:27 IST and its t1A rows from 23:31 to 23:50 IST on 16 Dec 2026. t1A ran just before its registered 17–19 Dec window, off-peak, with nothing else changed. The analysis ran at 23:52 IST the same day. The per-problem archive it sealed (C3) has sha256 `758ec8c32c3c68bc5aa4c54392561932fa010a4f0df0c5173f4f6edc9f9ead96` and stays closed until the Phase 2 verdicts lock.
- P12 was committed as 0521b0e at 09:33 IST on 22 Dec 2026, with its test code, before any direct answer from its eight models existed.

**Deviations from P4**, disclosed in the paper:
- No registration names a gating rule; the headline rule, k≥3 over t1/t2/t3/t6, was chosen after the runs.
- The GSM-Symbolic files register `thinking=max`, but the runs used `high`.
- The GSM-Symbolic files copy the P4 text verbatim, including its references to GSM-Hard, and name t1–t6 instead of the four translators used.

The other registrations, including P5 (decorrelation), will be added here once they are located.
