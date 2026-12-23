# What is the stronger verifier's floor made of? (P14)

Written 2026-12-23 14:36 (IST), after P8's sealed archive was opened for S1, and before any of the items below was shown to a rater.

## Why

F_3 is the set of problems on which at least 3 of a pool's 4 translators certify one value and that value differs from the gold.

P8 replaced two of the four translators with stronger ones. The stronger pool's consensus (P3) differs from the gold on fewer problems than the current pool's (P0): 92 problems left F_3 and 60 entered it.

P7's Phase 2 judged every problem in P0's F_3, so the 92 that left are known. The 60 that entered are not. Without them, nobody can say what the stronger verifier's remaining disagreements are: its own misreadings, or the benchmark's wrong golds.

P7, P8, P12 and P13 stand unchanged.

## E1. What is judged

- **F_3 under P3** (k ≥ 3, filtered population) has 120 problems. On 60 of them P3's consensus is the value that Phase 2 judged. Those verdicts stand.
- **The other 60** are 5 from SVAMP, 7 from GSM8K, 39 from GSM-Hard and 9 from GSM-Symbolic p1. All of them get a verdict, here or from P13.
- **P13's verdict counts** where P13 showed the same question with the same two answers.
- **Where P13 showed another value,** it can still settle the problem. If the author picked A or B there, the right answer is known and P3's value is wrong. If he called the text ambiguous, it stays ambiguous.
- **Such a problem is shown again** if he picked "neither" or "the same answer" in P13, or if P3's value is within 1% of his pick (or within its printed rounding).
- Problems with the same text and the same two answers share one item, as in P13.

**The packet is fixed now and made later.** P8's values on P13's problems stay closed to the rater until P13's sheet is locked. So the page makes the packet on his computer, at its first start after that lock, from the files below. It prints the number of items and nothing else about them. The packet's SHA-256 goes in `prereg/README.md` with the lock's.

| File | What it is | SHA-256 |
| --- | --- | --- |
| `p14_rate.py` | Makes the packet (seed 1234) and shows it. If it needs a fix, `prereg/README.md` says so | `3d3a5772c36d8b86fc2f5613ba0738a46febfef1d8dc0df67a815b3c9a4b5ea6` |
| `p8_per_problem_SEALED.zip` | P8's per-problem results, sealed on 16 Dec | `758ec8c32c3c68bc5aa4c54392561932fa010a4f0df0c5173f4f6edc9f9ead96` |
| `p13_packet.json` | P13's items | `625c23ce62b593d0577815a73d5039872ec0e6e167ef0bf9408c4f97a2734d72` |

They become public with the results. Before this was committed, `p14_rate.py` was tested on made-up data, and on P8's archive with the rows of P13's 66 problems taken out first, unread. That second test printed pass or fail only.

## E2. How it is judged

- **As in P13 (D2):** the same page, the same five choices, the same rubric. A and B are the gold and P3's value, and the page doesn't say which is which.
- **The key** exists only in the program's memory until the sheet is locked. The author's computer does hold P8's archive, from which it could be rebuilt. He doesn't open it before the lock.
- **After the lock,** each choice becomes a label:
  - L: P3's value is right, so the gold is wrong.
  - M: the gold is right, so P3 misread the problem. This is P13's E.
  - N: neither is right.
  - Amb and Tol, as in P7.
- **Where P13 settles another value** (E1), the label is M if the author picked the gold there, N if he picked the vote's value, and Amb if he called the text ambiguous.
- **Rater:** the author, alone, under P13's rules. A second person may judge the same items, as in P13. The author's labels decide.
- **Lock:** the sheet's SHA-256 goes in `prereg/README.md` before any choice is joined with the key.
- **The blinding is partial,** as in P13. Also, Phase 2's verdicts were given knowing which value was the gold, most of them after an LLM's first pass. These are given blind. The comparison below mixes the two ways of judging, and the paper says so.

## E3. Prior exposure

**Seen before this was written:** everything in P7 (Phase 2 included) and P12, P8's totals, and S1. S1 shows how the problems of P0's F_3 split by verdict into those that stay in F_3 under P3 and those that leave it. So for the test below, the verdicts on all 95 of P0's problems and on 59 of P3's 110 were already known.

Those numbers are left out here, because they would tell a second rater what to expect. They are in a note with SHA-256 `79247e15aee2f29072aa0bdac98cef51f9547b81428df764886587814f46b770`, which is published with the results.

The author knows that wrong golds favour the claim below. That is why the page doesn't say which answer is the gold.

**Unseen:** which problems the 60 are, their golds and P3's values on them. Only counts by dataset have been printed. How many of them P13 shows too isn't known either. The author has audited GSM-Hard before, so he may recognise some.

**P13's results** stay closed to the author until this sheet is locked, or until 30 Dec if that comes first.

## E4. The test

- **Claim:** under the stronger pool, a larger share of the disagreements with the gold comes from wrong golds.
- **Measure:** the share of L among the problems in F_3, on SVAMP, GSM8K and GSM-Hard together. M, N, Amb and Tol all count as not L.
- **Estimate:** that share under P3 (110 problems) minus the share under P0 (95 problems).
- **Interval:** a percentile bootstrap at 95%, 10,000 draws over problems within each dataset, seed 1234.
- **Decision:** supported if the interval lies above 0, reversed if it lies below 0, otherwise not shown.
- One two-sided test, at 0.05. GSM-Symbolic is left out, because its golds are computed from templates.
- The analysis notebook is tested on made-up labels and committed before the key is joined with the choices.

## E5. Secondary (no decision)

- F_3 under both pools by label and dataset, on all five datasets.
- L against M and N among the 51 new problems of the three datasets, with an exact two-sided sign test.
- The verifier's own error: M and N problems per problem with a consensus, under both pools.
- Certified-wrong answers of Qwen2.5-7B, Flash-Lite and Pro under both pools by label, and certified error with only M and N counted as errors. For Pro on GSM-Hard: whether its rise from P0 to P3 (P8, H2g) is still there.
- The primary with Amb problems left out, and by dataset.

A consensus that agrees with a wrong gold isn't seen here, in either pool.

## E6. What it can show

The verdicts already known were kept as they are. Wrong golds were placed at random among the 51 new problems, 200 times for each number, with 1,000 bootstrap draws each (23 Dec). The table gives the chance of each outcome.

| Wrong golds among the 51 | Supported | Not shown | Reversed |
| --- | --- | --- | --- |
| 0 | 0.00 | 0.93 | 0.07 |
| 1 to 17 (up to 33%) | 0.00 | 1.00 | 0.00 |
| 18 (35%) | 0.28 | 0.71 | 0.00 |
| 19 (37%) | 0.97 | 0.03 | 0.00 |
| 20 or more (39% and up) | 1.00 | 0.00 | 0.00 |

So the claim needs about 19 wrong golds among the 51. The test can hardly come out reversed.

## E7. Interpretation, fixed now

- **Supported.** As this verifier gets stronger, a larger share of its remaining disagreements with the gold are the benchmark's errors. Certified error against the published golds can then rise while the verifier gets better, so the paper gives the corrected error beside it.
- **Not shown.** The paper gives both pools' counts and doesn't say that the share changed.
- **Reversed.** The stronger pool's remaining disagreements are more often its own mistakes, and the paper says so.
- **In every case,** if M and N outnumber L among the new problems, the paper says beside H2 that most of the stronger pool's new disagreements are its own mistakes.
- **Scope:** these two pools, these benchmarks, one rater.

## E8. Budget and schedule

- No GPU and no API calls. At most 60 items, so at most 2 hours of the author's time.
- It starts after P13's lock. Lock by 31 Dec, analysis the day after. If there is no lock by 5 Jan, the paper says that these problems are unjudged.

## Decisions (the author, 23 Dec 2026)

- [x] These problems are judged too, after P13, and this file is registered.
- The draft he agreed to had a weaker test: whether more wrong golds enter F_3 than leave it. E4 replaced it the same day, before this was committed and with no new verdict seen.
