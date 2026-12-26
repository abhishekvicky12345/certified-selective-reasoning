# Does the pipeline work on questions about short texts? (P16)

Written 2026-12-26 12:43 (IST), before any model has seen the DROP questions here, and before t1A or t3L has seen P11's MATH problems.

## Why

Every result so far is on grade-school word problems. P11 tried 50 competition problems from MATH with the current verifier, and it certified the right answer on 3. That was a no-go.

P16 tries another kind: questions about short texts, from DROP. Another group has already cleaned the labels of 250 of them. So nobody has to trust the author's verdicts here, and he has nothing to judge.

**MATH again, as a side question.** The stronger verifier did not exist when P11 was registered. Its 3-of-4 rule can't do better there, though. Two of its four models are t2 and t6, and in P11 at least one of them certified the right answer on only 4 of the 50 problems. So the stronger verifier can reach 4 at most, whatever the two new translators do. P16 therefore only describes how often each new translator, by itself, gets a MATH problem right.

P7, P8 and P11 to P14 stand unchanged.

## G1. The questions

**DROP** (Dua et al., 2019) asks about short texts, for example a report on a football game, and many answers are numbers. Platinum (Vendrow et al., 2025) cleaned 250 of its questions.
- **Source:** the `drop` part of `madrylab/platinum-bench` on Hugging Face (CC BY-SA 4.0), revision `51920a33bfb4620c789729ace14141e87a14969b`, file sha256 `c7bbf33a9d24058a5806a3c9ef6f50d326b4fab85ba00aa470871ea06cf4268c`.
- **Rule:** the rows in file order. A question is used if DROP's own answer is a number (the type of its first answer is "number"): 179 questions. One of them repeats the text of an earlier one and is left out. **178 remain,** 61 about football games and 117 about history or census texts, on 139 different texts.
- **Two labels for each question.** DROP's label is its first answer. The cleaned label is Platinum's:

| Platinum's decision | Questions | Cleaned label |
| --- | --- | --- |
| Kept: DROP's label is among its accepted answers (compared in lower case, without punctuation, as Platinum stores them) | 142 | DROP's label |
| Changed | 3 | Platinum's number |
| Removed as unclear or broken | 33 | None |

- So 145 questions have a cleaned label.
- **What a model sees:** the text, an empty line, the question. No model sees a label.
- **The list is fixed.** As JSON lines it has sha256 `9a0a9aaae733fb953de7bf52dfa7ff63b6fa387e36f98ddad2234fb7c4b68563` (178 lines). Both notebooks make it again from Hugging Face and stop if the hash differs.

**MATH:** P11's 50 problems as they are (`math_pilot/math50.jsonl`, sha256 `284297eb906e46cd0bf41b759c968809cdc7bb89bd32497d03e0d480d168ff20`).

## G2. The runs

| | Current verifier: t1, t2, t3, t6 | Stronger verifier: t1A, t2, t3L, t6 |
| --- | --- | --- |
| DROP | New programs from all four | New programs from t1A and t3L |
| MATH | Nothing new | New programs from t1A and t3L, described one by one |

- **Prompts unchanged.** Translators get prompt `p1-v1`, which says "word problem". This tests the pipeline as it is.
- **Settings:** those of P8. Greedy, at most 768 new tokens, bfloat16, max_model_len 4096, seed 1234 where the engine takes one. t1A on the DeepSeek API with thinking off.
- **Answers for the secondary analyses:** the same six models and Qwen2.5-7B also answer the DROP questions directly, with the generator prompt `p1-v1` and at most 512 new tokens.
- **Prompt check.** Before any question, each open model renders 5 SVAMP prompts. They must tokenize to the lengths that earlier runs recorded for it (for t3L, those of t3). Otherwise that model stops, and a dated amendment comes first.
- **Verification unchanged:** `stage2_lib.verify` with Z3 5.3.1 and a 10 s limit. An answer is certified when at least 3 of the 4 programs entail it.
- **Calls:** a failed DeepSeek call is retried up to 6 times. A question with no reply after three notebook runs counts as a program that certifies nothing.

## G3. The primary reading: counts against fixed limits, no test

For each verifier, G is the number of the 145 questions with a cleaned label on which at least 3 of its 4 programs entail that label. It involves no generator. The limits are P11's, in percent (20% and 8%).

| Works | Partly | Doesn't work |
| --- | --- | --- |
| G at least 29 | 12 to 28 | G at most 11 |

Each of the two verifiers gets its own reading.

For scale: on the same measure the current verifier has 57.6% on SVAMP, 35.5% on GSM8K, 29.3% on GSM-Hard and 6% on MATH.

## G4. Secondary (description only)

- **Each verifier's own error, by outside labels:** among the questions with a consensus and a cleaned label, the share where the two differ. The same for a plain vote of each set of four models.
- **What the disagreements with DROP's own labels are made of:** the label was wrong (Platinum changed it to the consensus value, or to another value), the question was removed, or the checker is wrong (Platinum kept the label).
- **Shared errors:** consensus values that equal a label that Platinum changed.
- **Qwen2.5-7B:** accuracy, certified answers and wrong ones among them, with DROP's labels and with the cleaned ones.
- **Programs:** how many parse, contradict themselves, have no answer, or stop at 768 tokens, for each translator.
- The counts for football texts and for the others.
- **MATH:** on how many of the 50 problems the program of t1A, and that of t3L, entails the right answer. In P11 it was 7 for t1, 3 for t2, 8 for t3 and 2 for t6.

## G5. What it can show

- With 145 questions, a share of 20% has a 95% interval of about 14% to 27%. That is enough to tell "works" from "doesn't work".
- **It says nothing about P12's Q3 or P14.** Both are about the share of wrong labels among the errors, and Platinum changed only 3 of these labels.
- Certified error on so few questions is only described.

## G6. Seen before this was written

- Platinum's 250 questions and labels were read on 26 Dec through Hugging Face's table viewer, to write the rule: mostly counts, and about ten questions. The three changed labels are among them.
- No output of any model on these questions exists in this project.
- P11's results on MATH.
- DROP is public since 2019 and MATH since 2021, so the models may have seen both.

## G7. Interpretation, fixed now

- **DROP works for a verifier.** The paper says that the unchanged pipeline also certifies answers to questions about short texts, and gives its coverage and its own error by outside labels. Its main claims stay with word problems.
- **DROP doesn't work for either verifier.** The paper says that the unchanged pipeline failed on both kinds of question that were tried outside word problems.
- **Partly, or the two verifiers differ.** The paper gives both counts and claims nothing beyond them.
- **MATH.** If one of the two new translators gets at least 16 of the 50 right, twice P11's best (t3's 8), the paper says that P11's no-go is at least partly a limit of its translators. In any case it claims no working verifier for MATH.
- **Every outcome** is in the paper, next to P11's.

## G8. Budget and schedule

- **Shared with P15:** one GPU session (about 2 hours, $3 to $5, hard cap $10) and DeepSeek (under $2, hard cap $5).
- No Gemini calls. Nothing for the author to judge.
- Runs from 26 Dec, once this file is public. Analysis by 5 Jan.
- The analysis code is tested on made-up outputs and committed before it reads a real one.

## Decisions (the author, 26 Dec 2026)

- [x] All 178 numeric questions instead of a sample of 50, with the same limits in percent (G1, G3).
- [x] MATH once more, for the two new translators only, as a description (G4).
- [x] The readings (G7).
