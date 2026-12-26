# Masking statement — adjudication packets A and B

**Dated 2026-08-31. Written before any verdict was recorded.**

## 1. These packets are stratum-masked, not blind

The files previously named `packetA_blind.jsonl` and `packetB_blind.jsonl` are
renamed `packetA_stratum_masked.jsonl` and `packetB_stratum_masked.jsonl`. The
word "blind" is withdrawn from all descriptions of this adjudication.

The stratum label is withheld from the packet. It is not hidden. Both screens
are deterministic functions of `question` and `meta.code`, and those two fields
are exactly what the packet must ship for adjudication to be possible at all.
A reader who knows the screen definitions can reconstruct the strata from the
packet alone. The sole adjudicator wrote both screens.

No redraw was performed. Item membership in both packets is unchanged.

## 2. Measured recovery

This is reported as a measurement, not as a hedge. `recover_strata.py`
reconstructs both screens from the shipped fields only — no stratum label, no
prereg text, no draw manifest — and is included so the figure can be
reproduced rather than taken on trust.

| | rows assigned | target / control |
| --- | --- | --- |
| Screen A on packet A | 40 / 40 | 20 / 20 |
| Screen B on packet B | 40 / 40 | 20 / 20 |

Recovery is complete for both screens. There is no residual masking to claim.

**Asymmetry worth recording.** Screen A is recoverable from `question` and the
code body alone; it does not need the docstring. Screen B is recoverable only
through the retained docstring. Stripping docstrings would therefore cut Screen
B's recoverability to near chance while leaving Screen A's untouched — and
would also destroy the instrument declared in §3 and the pre-substitution text
that makes the question↔gold comparison checkable on 67 rows. Docstrings are
retained deliberately, with the cost stated here rather than absorbed.

## 3. Declared adjudication instrument

On 67 of the 80 rows, the docstring inside `meta.code` holds the
pre-substitution question text. This is declared as the adjudication
instrument. VERDICT_RUBRIC.md §5 fixes its permitted use (identifying *which*
quantity was substituted) and its prohibited use (the *count* of substituted
slots, which is Screen B's defining criterion).

Declaring it is what makes the referee's decision rule independent of the
screens. Leaving it undeclared would make the same reading contamination.

## 4. Seed reuse, and the fix applied

The two packets were originally drawn with a shared shuffling seed. Target-
stratum **positions** coincided on 18 of 20 slots across the packets, so
adjudicating A and then B in file order would have exposed the second packet's
target positions through the first.

Fix applied, without redrawing: presentation order was re-permuted
independently for each packet, from separate documented seeds.

- Seed A: `conformal-shields/packetA/presentation-order/2026-08-31`
- Seed B: `conformal-shields/packetB/presentation-order/2026-08-31`

Cross-packet positional overlap of the target strata: **18/20 before,
10/20 after** — 10 being the expected value for 20 targets in 40 slots under
independent permutation.

The original ordering is preserved on every row as `legacy_row_id`, so
references in PREREG_A and PREREG_B still resolve. `pid` remains the join key
and is not masked; masking it would be cosmetic, since the item text identifies
the item.

## 5. Pre-exposed item

PREREG_B names `gsm_hard/0002` as its worked example, and that item sits in
packet B, in the Screen B target stratum (`legacy_row_id` B22). Its verdict is
effectively pre-committed by the prereg.

It is flagged `pre_exposed: true` in the packet rather than removed — removing
it would be a redraw. The Screen B corrected rate is reported with and without
it (VERDICT_RUBRIC.md §8.3).

## 6. What this does and does not affect

**Not affected.** The 56/1319 and 148/1319 screen counts are mechanical. They
are computed from the corpus without adjudication and do not depend on any
verdict. Screen A closed on its point estimate independently of this.

**Affected.** Notebook Cells 14 and 19, the two corrected-rate estimators. Both
weight the control stratum at roughly 20x the target stratum, so one `defect`
verdict among the twenty unflagged rows moves Screen A's corrected rate by 4.79
points against 0.21 for a flagged row, and one `defect` among the twenty
`neither` rows moves the combined rate by 4.44 points. At perfect target-stratum
precision, a single control-stratum verdict carries Screen A from DROP to
SECTION and the combined rate from SECTION to PAPER.

The control stratum is also the one recovery identifies most reliably. So the
leakage is concentrated exactly where the leverage is highest, and it points
toward the more publishable branch. Without a further control, the instrument
grades itself at precisely the point where the branch is decided.

The control is the pre-committed sensitivity analysis in VERDICT_RUBRIC.md §8:
the corrected rate is reported under the recorded verdicts and under both
bounding assignments of Cells 14 and 19, and if the branch differs across them,
it is reported as undetermined by this packet.

## 7. Residual limitation, stated plainly

Renaming, declaring the instrument, and re-permuting do not restore blinding,
and nothing done to these files could. The adjudicator remains non-blind, by
construction, because the screens are functions of the fields the packet must
ship. What has changed is that the decision rule is now pre-committed and
screen-independent, the recovery is measured and reproducible, and the one
branch decision that could turn on the residual is bounded rather than assumed.

## 8. Files

| File | Role |
| --- | --- |
| `packetA_stratum_masked.jsonl` | Packet A, re-ordered, disclosure fields added |
| `packetB_stratum_masked.jsonl` | Packet B, re-ordered, disclosure fields added |
| `VERDICT_RUBRIC.md` | Pre-committed decision rule, dated 2026-08-31 |
| `MASKING_STATEMENT.md` | This file |
| `recover_strata.py` | Reproduces the §2 measurement |
