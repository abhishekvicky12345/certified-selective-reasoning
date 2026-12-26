# Verdict rubric — GSM-Hard item adjudication

**Written and fixed: 2026-08-31.**
**Status at time of writing: zero verdicts recorded in either packet.**

This rubric is pre-committed. It is written before any verdict is entered, and
its purpose is to make the adjudication decision rule independent of the two
screens being graded. Any change to this file after the first verdict is
recorded must be logged as a dated amendment below, with the reason.

---

## 1. The question being adjudicated

For each item, exactly one question is asked:

> **Is `gold_label` a correct answer to `question` as written?**

Nothing else. Not whether the item is a good item, not whether the substitution
was sensible, not whether the code is well-formed. `gold_label` and `question`
are the only two objects being compared.

`gold_label` is taken as given. It is not recomputed, and the code body is not
consulted to decide whether it is right.

---

## 2. Verdict categories

### `faithful`

`gold_label` is the correct answer to `question` under the ordinary reading of
the question. The quantity returned is the quantity asked for; its units, sign,
and type are all admissible for that quantity.

### `defect`

`gold_label` is not a correct answer to `question` as written. This covers:

- **Wrong quantity.** The gold answers a different question than the one asked
  (e.g. the question asks for a per-person share, the gold is the total).
- **Contradicted constraint.** The gold violates something the question states
  outright (e.g. the question says she keeps some, the gold accounts for all).
- **Type violation.** The gold is of a type the asked-for quantity cannot take:
  a count of discrete objects that comes back negative or fractional; a
  physical duration, mass, or price that comes back negative; a percentage
  outside its stated range.

### `ambiguous`

The question as written admits more than one defensible reading, and
`gold_label` is correct under at least one but not all of them; or the question
is under-specified such that correctness cannot be decided from the question
alone.

`ambiguous` is a verdict, not an abstention. It is recorded whenever it applies
and is carried through the analysis as its own category. It is not to be used
as a place to put items the adjudicator finds uncomfortable to call.

---

## 3. Permitted basis for a verdict

The `verdict_basis` field takes exactly one of the following values. Any value
outside this set fails validation and the verdict is not recorded.

| `verdict_basis` | Verdict it supports |
| --- | --- |
| `gold_matches_question` | `faithful` |
| `gold_wrong_quantity` | `defect` |
| `gold_contradicts_stated_constraint` | `defect` |
| `gold_type_violation` | `defect` |
| `question_multiple_readings` | `ambiguous` |
| `question_underspecified` | `ambiguous` |

---

## 4. Prohibited basis for a verdict

A verdict may **never** be reached on, or justified by, any of the following.
These are the criteria the screens themselves are built from; using them makes
the instrument grade itself.

1. **Whether any number in the question appears in the code.** This is Screen
   A's own criterion. A verdict that turns on a missing number is Screen A
   scoring Screen A.
2. **How many numeric slots differ between the docstring and the question.**
   This is Screen B's own criterion. See §5 for the narrow, permitted use of
   the docstring.
3. **Whether the code executes, or what it returns.** Gold is compared to the
   question, not to the code body.
4. **The row's position** in the file, or its position relative to any row in
   the other packet.
5. **The item's `pid`**, or any inferred stratum membership, or any recollection
   of how the item was drawn.
6. **The other packet's verdicts.** Each packet is adjudicated on its own terms.

---

## 5. Declared adjudication instrument: docstring comparison

The docstring inside `meta.code` retains the pre-substitution question text on
67 of the 80 rows. This is **declared as the adjudication instrument**, not
treated as leakage.

**Permitted use.** The docstring may be read to establish *which quantity was
substituted* — that is, to see what the item said before substitution, so the
adjudicator can judge whether the question as substituted is still internally
coherent and still asks a well-posed question.

**Prohibited use.** The *count* of differing numeric slots may not be used as a
reason for a verdict (§4.2). Identifying which quantity changed is permitted;
counting how many changed is not.

This distinction is the whole content of the declaration. It is narrow on
purpose: the docstring is genuinely useful for the §1 comparison, and it is
also exactly what makes Screen B's stratum recoverable. Declaring the
permitted use and forbidding the screen-defining use is what keeps the rule
screen-independent.

---

## 6. Order of adjudication

Packets are adjudicated in the presentation order given by
`presentation_index`. This order was drawn independently for each packet on
2026-08-31 and is documented in MASKING_STATEMENT.md §4. The previous shared
ordering is retained as `legacy_row_id` for cross-reference with the prereg
documents only, and is not to be used as an adjudication order.

---

## 7. Pre-exposed item

`gsm_hard/0002` (`legacy_row_id` B22) is named as the worked example in
PREREG_B and its verdict is therefore effectively pre-committed. It is flagged
`pre_exposed: true` in the packet. It is adjudicated normally, and the Screen B
corrected rate is reported both with and without it (§8).

---

## 8. Pre-committed sensitivity analysis

Both corrected-rate estimators weight the control stratum far more heavily than
the target stratum, and the control stratum is the one a non-blind adjudicator
can identify with certainty. That combination, not the stratum masking on its
own, is what makes a single verdict decisive.

**Cell 14 — Screen A corrected rate.**
`point = flag_rate x precision + (1 - flag_rate) x FNR`, with
`flag_rate = 56/1319 = 4.2456%`.

| stratum | weight | movement per `defect` verdict |
| --- | --- | --- |
| flagged (20 rows) | 4.25% | 0.21 points |
| unflagged (20 rows) | 95.75% | **4.79 points (22.6x)** |

At perfect precision and zero false negatives the rate is 4.25% — **DROP**. One
`defect` among the twenty unflagged rows takes it to 9.03% — **SECTION**.

**Cell 19 — combined corrected rate.**
`point = wA x pA + wB x pB + wC x pC`, with weights 4.25% / 6.98% / 88.78%.

| stratum | weight | movement per `defect` verdict |
| --- | --- | --- |
| A-flagged (20 rows) | 4.25% | 0.21 points |
| B-only (20 rows) | 6.98% | 0.35 points |
| neither (20 rows) | 88.78% | **4.44 points (20.9x)** |

At perfect precision in A and B with zero defects in `neither`, the rate is
11.22% — **SECTION**. One `defect` among the twenty `neither` rows takes it to
15.66% — **PAPER**.

Therefore, committed before any verdict is entered:

1. Both corrected rates are reported for the **recorded** verdicts.
2. Both are also reported under the two bounding assignments of the control
   stratum — all twenty control rows resolved `defect`, and all resolved
   `faithful`.
3. The combined rate is also reported with `gsm_hard/0002` excluded from its
   stratum (denominator 19).
4. **If the pre-registered branch differs across (1)–(3), the branch is
   reported as undetermined by this packet and every branch is reported.** The
   recorded verdicts do not silently pick one.

This is the step that does the work declaration alone cannot. Declaring the
instrument makes the decision *rule* screen-independent; it does not make the
*adjudicator* blind, because the same person wrote both screens and recovers
both strata at 40/40. The bounding band is what makes the branch robust to that
residual rather than dependent on it.

---

## Amendments

*(none)*
