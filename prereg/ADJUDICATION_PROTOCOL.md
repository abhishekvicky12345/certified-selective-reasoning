# Adjudication protocol — certified-wrong cases

**Project:** Certified Selective Reasoning
**Written:** 2026-08-14 05:36:02 — BEFORE any sealed case was opened
**Rules under adjudication:** ['AND t1xt2', 'k4 k>=2', 'k5 k>=2', 'k6 k>=2'] over translators ['t1', 't2', 't3', 't4', 't5', 't6'].
A case enters the CW stratum if ANY of these rules gates it; the key records which.

## 1. Prior disclosure

Post-hoc, excluded from any rate offered as evidence: 3 SVAMP CW cases; GSM-Symbolic
template 76 (arithmetic defect); GSM-Symbolic templates 32 and 33 (ambiguity).
The 7 GSM8K CW cases were unopened at the time of writing.

## 2. Categories — first test that fires decides

**D — pipeline artifact.** The certified value is not the generator's stated final answer, or
the SMT encoding does not correspond to the question (truncation, stray-number extraction, an
encoding that omits or invents a constraint).

**A — arithmetic defect.** The gold answer is not derivable from the quantities stated in the
question under ANY reading. Requires a written derivation. For templated datasets the
discrepancy must reproduce on at least three instances of the template.
Precedent (post-hoc): template 76 — "4 trouts, first 70kg, second 33kg, last 32kg"; three
weights for four fish; gold 167 = 70+33+32+32, double-counting the last weight.

**B — ambiguity.** Two or more readings are defensible; gold follows one, the generator another,
and both are internally consistent. Requires BOTH derivations written out.
Precedent (post-hoc): template 32 — fees "of the selling price" with a discount "on the selling
price"; fees on full price 85,000, fees on discounted price 66,000 (gold).

**C — model error.** Everything else, and the DEFAULT. A case is C unless D, A or B is
positively demonstrated with the required written artifact.

## 3. Evidence and blinding

The adjudicator sees only: dataset, question, gold, candidate answer.
Withheld: which rule certified it, which translators agreed, WHETHER THE CASE IS CERTIFIED-WRONG
AT ALL, the SMT encodings, and the generator's reasoning chain.
The chain and encodings may be consulted only for category D, only after a provisional D on the
mechanical test, and the consultation is recorded.

## 4. Control group

Three strata, shuffled and indistinguishable: CW (gated, wrong); CTRL-abstained (wrong, not
gated); CTRL-correct (gated, right). CTRL-abstained is the comparison that carries the claim.

## 5. Pre-registered prediction

- A-or-B share among CW, READ-weighted (the tested quantity): 0.7
- A-or-B share among CTRL-abstained, read-weighted: 0.15
- A-or-B share among CW, CASE-weighted (reported, not tested): None
- Falsified if the difference is below 20 pp, or one-sided Fisher exact
  p > 0.05, or CTRL-correct exceeds 10% A-or-B.

## 6. Procedure

Classify every case in the order given. No skipping, no revisiting after moving on. A and B
require a written derivation in `evidence` or they score as C. Classify ALL cases; there is no
stopping rule based on the pattern observed. Whatever comes out is what goes in the paper.

## 7. Revision

Frozen once committed. If a category proves unworkable mid-adjudication: stop, record why,
amend, and RESTART from scratch with a new date. Partial results from an amended protocol are
discarded.
