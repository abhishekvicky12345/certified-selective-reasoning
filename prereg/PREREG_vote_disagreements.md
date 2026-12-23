# Are the vote's errors real errors? (P13)

Written 2026-12-23 13:57 (IST), after P12's results, and before any of the items below was shown to a rater.

## Why

P12's Q2 compared two checkers built from the same four models. One encodes the question and solves it. The other answers the question directly and votes. Scored against the published golds, at the same coverage, no difference was shown: 3.06% certified-wrong for the solver, 2.77% for the vote.

That comparison takes the published golds as given, and some of them are wrong.
- **The solver's 130 wrong answers** all have a verdict from P7's Phase 2: a wrong gold, an ambiguous problem, or a real error.
- **The vote's wrong answers,** 118 in expectation, have one only where they fall on the same problems. That covers about 42 of them.

So Q2 can't say which checker lets more real errors through. P13 judges the rest and repeats the comparison.

P7, P8 and P12 stand unchanged. Q2's registered result stays the comparison on the published golds.

## D1. What is judged

- **The vote's consensus** on a problem is a value that at least 3 of the 4 direct answers match (t1, t2, t3 and t6; P12's frozen outputs).
- On SVAMP, GSM8K and GSM-Hard (3,638 problems) it differs from the gold on 88 problems.
- On 22 of them it is the value that Phase 2 already judged. Those verdicts stand.
- **The other 66 are judged here, all of them:** 14 from SVAMP, 13 from GSM8K and 39 from GSM-Hard.
- Three of the GSM-Hard problems have the same text and the same two answers as one of the GSM8K problems. Each pair is shown once, and its verdict counts for both. So the packet holds 63 items.

**Files, built before this was committed.** They become public with the results.

| File | What it is | SHA-256 |
| --- | --- | --- |
| `p13_packet.json` | The 63 items as the rater sees them | `625c23ce62b593d0577815a73d5039872ec0e6e167ef0bf9408c4f97a2734d72` |
| `p13_key.json` | Which answer is the vote's, and which problems each item stands for | `ff8d858a72c66dd0e64bd096b586951f17bd43ac7ad2460ad94d4f1f8652b9a1` |
| `p13_packet.py` | Builds both from P12's outputs, with seed 1234 | `81639e74f532e91d17ac668d7136447737944cb6f030fc45a2e50b07f63b0239` |
| `p13_rate.py` | The rating page. If it needs a fix, `prereg/README.md` says so | `bfbb208a7ba4080255cff2655f498b2e2d97a17b7090f25af4f43aae45b7971a` |

## D2. How it is judged

- **Each item shows** the question and two answers, A and B. One is the gold and one is the vote's value, on sides drawn with the seed, printed with the same number of decimals.
- **The page doesn't show** which is which, the dataset, a reference solution, or any model's reasoning or opinion. The key stays off the rater's computer until the sheet is locked. The author's computer does hold P12's raw outputs, from which it could be rebuilt. He doesn't open them before the lock.
- **The rater picks one of five:**
  - A is right.
  - B is right.
  - Neither is right. The rater's own answer has to be written in the note.
  - Ambiguous or broken: the text can reasonably be read two ways, one giving A and the other B, or it has no answer. Both readings have to be written in the note. If one reading is clearly more natural, its answer is picked instead.
  - The same answer: A and B differ only by rounding.
- **The rubric is Phase 2's,** reworded for A and B. The text counts as it is written, under its most natural reading. An odd result such as −3 eggs or 2.5 people doesn't make it ambiguous. If the text asks for rounding or a unit, an answer that ignores that is wrong.
- **After the lock** the key turns each choice into a label:
  - L: the vote's value is right, so the gold is wrong.
  - E: the gold is right, so the vote made a real error.
  - N: neither is right.
  - Amb and Tol, as in P7.
- **Rater:** the author, alone. No AI, no searching, and no discussion of an item before the lock. A calculator is fine. Each choice is saved with its time.
- **A second person** may judge the same items on a sheet of their own, without having read this file. If both finish before either sees a result, κ and every disagreement are reported. The author's labels decide.
- **Lock:** the sheet's SHA-256 goes in `prereg/README.md` before any choice is joined with the key.
- **The blinding is partial.** GSM-Hard's large numbers give that dataset away, and a gold with many decimals can look like one.

## D3. Prior exposure

**Seen before this was written:** everything in P7, Phase 2 included, and everything in P12. That covers:
- How the solver's 130 wrong answers split into wrong golds, ambiguous problems and real errors.
- The corrected gap (D4) with no new verdict, and how it moves with the share of wrong golds among the 66.
- How many of the 22 golds already judged are wrong.

These numbers are left out here, because they would tell a second rater what to expect. They are in a note with SHA-256 `b8e25261db208d9a75d019c71542158dee937a1bcf1cc1f816f926c055ece6c4`, which is published with the results.

The author knows that a wrong gold helps the vote and a right one helps the solver. That is why the page doesn't say which answer is the gold.

**Unseen:** which problems the 66 are, their golds and the vote's values. Only counts have been printed. The author has audited GSM-Hard before, so he may recognise some.

**Kept closed until the lock:** P8's values on these 66 problems, and any flag on them from the earlier GSM-Hard screens.

## D4. The test

- **Question:** at the solver's coverage, which checker accepts fewer wrong answers once wrong golds are corrected?
- **Corrected key:**
  - On an L problem, from Phase 2 or from P13, the judged value is right and the gold is wrong. An answer that matches the gold there counts as wrong, for either checker.
  - On an N problem, both are wrong.
  - On a Tol problem, both are right. (Phase 2 found none on these datasets.)
  - Everywhere else the gold stands, on Amb problems too.
- **Estimate:** Q2's gap, vote minus solver, with that key, over the 4,252 answers that each checker accepts. Ties in the vote are broken at random, in expectation, as in P12. This is `gap_relabelled` in `p12_analysis.ipynb` (commit 4f4c944), with the new labels added.
- **Interval:** a percentile bootstrap at 95%, 10,000 draws over problems within each dataset, seed 1234.
- **Decision:** "solver lower" if the interval lies above 0, "vote lower" if it lies below 0, otherwise "no difference shown".
- One two-sided test, at 0.05. It uses Q2's answers again, so it refines Q2. It isn't independent evidence.
- The analysis notebook is tested on made-up labels and committed before the key is joined with the choices.

## D5. Secondary (no decision)

- Each checker under its own 3-of-4 rule: its coverage, and its wrong answers split into real errors, ambiguous problems and wrong golds.
- The primary by generator and by dataset, and with Amb problems left out.
- Wrong golds found by the solver only, by the vote only, and by both.
- r_0 of both checkers with the corrected key.

## D6. What it can show

Wrong golds were assigned to the 66 problems at random, 200 times for each share, with 1,000 bootstrap draws each (23 Dec). The table gives the chance of each outcome.

| Share of the 66 golds that are wrong | Solver lower | No difference shown | Vote lower |
| --- | --- | --- | --- |
| 20% | 1.00 | 0.00 | 0.00 |
| 30% | 0.77 | 0.23 | 0.00 |
| 40% | 0.06 | 0.94 | 0.00 |
| 60% | 0.00 | 1.00 | 0.00 |
| 80% | 0.00 | 0.69 | 0.30 |
| 90% | 0.00 | 0.01 | 0.98 |

So "solver lower" needs fewer than about a third of the golds to be wrong, and "vote lower" more than about four fifths. In between, "no difference shown" is the expected outcome.

## D7. Interpretation, fixed now

- **Solver lower.** At the same coverage, the solver lets fewer real errors through than a vote of the same models. The paper says beside it that the vote accepts more answers under its own rule.
- **Vote lower.** The vote filters errors better on corrected golds. The paper says that autoformalization buys a checkable certificate, not lower error.
- **No difference shown.** The paper claims no accuracy advantage, on published or on corrected golds, and gives both intervals.
- **Any outcome.** The paper gives each checker's real errors and its coverage. A gap that corrects the solver's side only is never quoted as a result.

## D8. Budget and schedule

- No GPU and no API calls. About 2 hours of the author's time.
- Lock by 29 Dec, analysis on 30 Dec. A later lock moves the analysis with it. If there is no lock by 5 Jan, the paper reports Q2 alone and says that the corrected comparison is open.

## Decisions (settled by the author, 23 Dec 2026)

- [x] All 66 problems, judged blind (D1, D2).
- [x] The author's labels decide. A second person is welcome but not needed (D2).
- [x] The test and its readings (D4, D7).
