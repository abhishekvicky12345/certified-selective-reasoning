# Does a vote of the stronger four models behave like the stronger verifier? (P15)

Written 2026-12-26 12:43 (IST), before any direct answer from t1A or t3L exists.

## Why

Two earlier tests leave a gap between them.
- P12 (Q2) and P13 compare the current verifier with a plain vote of its own four models.
- P14 asks if wrong golds make up a larger share of the disagreements when the verifier gets stronger.

So the vote was only tried with the current models, and stronger models were only tried as a verifier. P15 lets the stronger verifier's four models answer the questions directly and vote. It asks both questions again: does the verifier do better than a vote of the same models, and do a stronger vote's disagreements hold a larger share of wrong golds? The second one tells whether P14's question is about solvers at all, or about any checker that is compared with the published golds.

P7, P8 and P12 to P14 stand unchanged.

## F0. Status and scope

- No direct answer from t1A or t3L exists when this is committed. Their encodings exist since 16 Dec (P8).
- **Datasets:** SVAMP, GSM8K and GSM-Hard, 3,638 problems. GSM-Symbolic is left out, as in P13 and P14's test.
- **The answers that get checked** are the frozen ones of Qwen2.5-7B, Flash-Lite and Pro, as in P12's Q2.
- Answers are read with `extract_final_v2` and scored with `stage2_lib.answers_match`.

## F1. The stronger vote

| Voter | Model | Direct answers |
| --- | --- | --- |
| t1Ad | DeepSeek V4.1 Flash (`deepseek-flash`), thinking off | New, DeepSeek API |
| t2d | GLM-4-9B-0414 | P12's |
| t3Ld | Qwen2.5-Coder-32B-Instruct | New, one rented A100 80GB |
| t6d | deepseek-coder-6.7b-instruct | P12's |

These are the four models of the stronger verifier, P8's pool P3. There they translate the question, here they answer it.

**Settings, the same as for P12's direct answers.**
- Prompt `p1-v1` (`stage1_lib.build_gen_messages`), unchanged. Each model sees only the question.
- Greedy decoding, at most 512 new tokens. Replies that stop there are kept as written.
- t3Ld: seed 1234, bfloat16, max_model_len 4096, eager mode, prefix caching off.
- t1Ad: temperature 0, thinking disabled. The API has no seed.
- **Prompt check.** Before any question, t3Ld renders 5 SVAMP prompts. They must tokenize to the lengths that t3d's rows recorded in P12, because the two Qwen2.5-Coder models share one tokenizer and chat template. Otherwise t3Ld stops, and a dated amendment comes before any further run.
- **t1Ad's build.** DeepSeek's Models & Pricing page maps `deepseek-flash` to DeepSeek-V4.1-Flash-1214 (its copy of 25 Dec, 23:00 UTC, read on 26 Dec). That is the build of t1A's encodings. Each reply's model name and fingerprint are logged. If the name moves to another build during the run, the replies are kept and the split is reported.
- **Calls.** A failed call (an error, or a reply with no text) is retried up to 6 times and never scored. A question that has no reply after three notebook runs counts as no answer.

**The vote's consensus** is a value that at least 3 of the 4 answers match, as in P13 (D1).

## F2. What is judged

Every problem on which the stronger vote has a consensus that differs from the gold gets a verdict.

- **Earlier verdicts count** where they settle it: those of Phase 2, P13 and P14, all locked.
  - The same question with the same two answers: that verdict stands.
  - The same question with another value: it is ambiguous if the text was called ambiguous. If the right answer is known and this value isn't within 1% of it, the value is wrong. The right answer is known where Phase 2 said L, and where A or B was picked in P13 or P14. Phase 2's M only says that its own value was wrong, so it settles no other value.
- **All other problems are judged here,** however many they are. Problems with the same text and the same two answers share one item.
- `p15_rate.py` picks them, makes the packet (seed 1234) and shows it. It prints the number of items and nothing else about them. The packet's SHA-256 goes in `prereg/README.md` with the lock's.

| File | What it is | SHA-256 |
| --- | --- | --- |
| `p15_rate.py` | Makes the packet and shows it. The hashes of the three locked sheets and of P12's outputs are in it. If it needs a fix, `prereg/README.md` says so | `892583ec114f301bfa945c198659a5db1042a5583f2fb99e1e59b421cd806857` |

It becomes public with the results. It was tested on the real frozen files with stand-in answers. With P12's four voters in place of the new ones it gives P13's 88 disagreements and nothing new to judge.

## F3. How it is judged

- **As in P13 (D2) and P14 (E2):** the same page, the same five choices, the same rubric. A and B are the gold and the vote's value, and the page doesn't say which is which.
- **New: every choice needs one line on how the author got his answer.** P13 and P14 asked for a note only with "neither" and "ambiguous".
- **After the lock,** each choice becomes a label: L, the vote's value is right and the gold wrong; M, the gold is right; N, neither is right; Amb and Tol as in P7.
- **Rater:** the author, alone. No AI, no searching, and no talk about an item before the lock. A calculator is fine. Each choice is saved with its time.
- **Lock:** the sheet's SHA-256 goes in `prereg/README.md` before any choice is joined with the key.
- **The blinding is partial,** as in P13. Also, the author may have judged the 168 answers of the GSM-Hard scan by then, and those show GSM-Hard's own answers. Both tests are repeated without the items whose question is in the scan (3 and 4 items in the stand-ins of F6).

## F4. Two primary tests, each at 0.025

Both use P13's corrected key (D4), with every locked verdict of Phase 2, P13, P14 and P15, for both checkers alike. On an L problem the judged value is right and the gold is wrong. On an N problem both are wrong. Everywhere else the gold stands, on Amb problems too.

**V1. At the stronger verifier's coverage, which checker accepts fewer wrong answers?**
- **Estimate:** P13's, with the stronger four on both sides. For each generator and dataset, the vote accepts as many answers as P3 certifies, the best supported first, with ties broken at random in expectation. The estimate is the vote's share of wrong answers minus the verifier's, pooled.
- **Decision:** "solver lower" if the interval lies above 0, "vote lower" if it lies below 0, otherwise "no difference shown".

**V2. Do wrong golds make up a larger share of the stronger vote's disagreements than of the current vote's?**
- **Estimate:** P14's measure, for the vote. It is the share of L among the problems where the consensus differs from the gold, for the stronger vote minus the current vote (88 problems, P13's D1).
- **Decision:** supported if the interval lies above 0, reversed if it lies below 0, otherwise not shown.

**Interval, for both:** a percentile bootstrap at 97.5%, 10,000 draws over problems within each dataset, seed 1234. With two tests at 0.025 each, the chance of any false claim is at most 5%.

The analysis notebook is tested on made-up labels and committed before the key is joined with the choices.

## F5. Secondary (no decision)

- V1 on the published golds, by generator, by dataset, without Amb problems, and without the items that are in the scan.
- Each checker under its own 3-of-4 rule: its coverage, and its wrong answers split into real errors, ambiguous problems and wrong golds.
- The vote's own errors (M and N) per problem with a consensus, for the current and the stronger vote.
- Certified error against the published golds for the three generators, with the current and the stronger vote.
- V2 by dataset, without GSM-Hard, and without Amb problems.
- Wrong golds found by the stronger verifier only, by the stronger vote only, and by both.

## F6. What it can show

The plan was tried on saved answers (26 Dec). Qwen2.5-32B stood in for t3Ld, and Flash-Lite or Phi-4 for t1Ad.

| Stand-in for t1Ad | Disagreements | Settled by earlier verdicts | Problems to judge |
| --- | --- | --- | --- |
| Flash-Lite | 93 | 64 | 29 |
| Phi-4 | 99 | 63 | 36 |

Then the problems without a verdict were called L at random, 200 times for each share, with 2,000 bootstrap draws each. The table gives the chance of each outcome, Flash-Lite's stand-in first.

| Share of L among them | V1: no difference shown | V2: supported |
| --- | --- | --- |
| 20% | 0.98 and 1.00 (else solver lower) | 0.00 and 0.00 |
| 40% | 1.00 and 1.00 | 0.28 and 0.15 |
| 50% | 1.00 and 1.00 | 0.65 and 0.55 |
| 60% | 1.00 and 1.00 | 0.94 and 0.88 |
| 70% | 1.00 and 1.00 | 1.00 and 1.00 |

So V2 needs wrong golds in about 60% of the open problems. V1 will most likely end with "no difference shown", and its use is the interval: about half a point to either side. Stand-ins are only that. The real voters may agree more or less often.

## F7. Interpretation, fixed now

- **V1, no difference shown.** The paper claims no accuracy advantage for the stronger verifier over a vote, and gives the interval.
- **V1, solver lower.** With the stronger models, the verifier lets fewer wrong answers through than a vote at the same coverage.
- **V1, vote lower.** With the stronger models, a plain vote filters errors better. The paper says so in the same place as its claims about the verifier.
- **V2 supported.** A vote's disagreements hold a larger share of wrong golds, too, when its models get stronger. The paper doesn't present such a shift as something special to solvers.
- **V2 not shown.** The paper makes no such claim for the vote, and gives its counts.
- **V2 reversed.** The stronger vote's disagreements are more often its own mistakes, and the paper says so.
- **Every outcome** is in the paper, next to P13's result for V1 and P14's for V2.

## F8. Seen before this was written

- Everything in P7 to P14, their results included. So the stronger verifier's side of V1 and the current vote's side of V2 are known. The numbers are left out here, because a second person is about to judge P14's items and shouldn't know what to expect. They are in a note with SHA-256 `0897940ded6e92869fa4eb202ff855212ccd7581642aae19de48fe15305d3356`, which is published with the results.
- The stand-ins' counts in F6. While the page was tested, one question from a stand-in packet was seen in a picture of it.
- **Unseen:** every direct answer from t1A and t3L.

## F9. Budget and schedule

- **GPU:** one session, shared with P16. About 2 hours and $3 to $5. Hard cap: $10.
- **DeepSeek:** shared with P16. Under $2 off-peak. Hard cap: $5, counted at the billed price.
- **The author:** 29 to 36 items in the stand-ins, so about 1 to 2 hours.
- Runs from 26 Dec, once this file is public. Lock by 4 Jan, analysis the day after. If there is no lock by 7 Jan, the paper says that this comparison is open.

## Decisions (the author, 26 Dec 2026)

- [x] The two tests at 0.025 each (F4), and their readings (F7).
- [x] All open problems are judged, with one line of reasoning each (F2, F3).
- [x] The caps: $10 for the GPU and $5 for DeepSeek, both shared with P16 (F9).
