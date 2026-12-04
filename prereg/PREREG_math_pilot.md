# A 50-problem MATH pilot: does the pipeline carry over beyond grade-school word problems? (P11)

Written 2026-12-04 06:55 (IST), before any generator or translator has seen these problems.

## Why

- Every CSR result so far is on grade-school word problems: SVAMP, GSM8K, GSM-Hard and GSM-Symbolic.
- The paper plan holds a non-GSM domain for NeurIPS, behind a 50-problem pilot.
- The pilot asks one question: can the fixed translator panel encode competition-math problems well enough for CSR to say anything? If not, a full MATH study with this panel isn't worth running.

## Seen before this was written

- MATH-500 (`prm800k/math_splits/test.jsonl` from github.com/openai/prm800k, sha256 35dc41080a3680858b27fa7e0533d2d547825316fc5dafe5d316f4ccc5a06132): the problems and answers, read to select numeric answers and draw the sample.
- No model output on any MATH problem.

## What this registers

**Problems.**
- Of MATH-500's 500 problems, 376 have an answer that is a rational number under this strict rule: after removing `$`, spaces, `\!` and thousands separators, the answer is an integer, a decimal, or `\frac`, `\dfrac` or `\tfrac` of two integers, with an optional minus sign. Anything else is left out (degrees, roots, π, tuples, intervals, words).
- 50 are drawn with `random.Random(1234).sample(...)` from the 376 sorted by `unique_id` (seed 1234).
- They are in `math50.jsonl`, sha256 284297eb906e46cd0bf41b759c968809cdc7bb89bd32497d03e0d480d168ff20, as `math50/00` to `math50/49`. The `unique_id`s, in that order:
  - algebra/1072, 1143, 1184, 1332, 1339, 1578, 1937, 1960, 2058, 2199, 224, 2251, 2427, 2584, 2592, 524, 853
  - counting_and_probability/10, 25149, 508, 803, 894
  - geometry/483
  - intermediate_algebra/1232, 134, 834, 986
  - number_theory/1055, 1065, 13, 132, 156, 357, 466, 612, 691, 89
  - prealgebra/1238, 1251, 1458, 1655, 1742, 1908, 192, 1973, 2086, 378, 505, 954
  - precalculus/1313
- By level: 8, 3, 11, 18 and 10 problems at levels 1 to 5. Gold answers: 42 integers and 8 fractions.

**Generators: the paper's three, settings unchanged.**
- Qwen2.5-7B-Instruct on vLLM: greedy, at most 512 new tokens, bfloat16, max_model_len 4096, eager mode, no prefix caching, seed 1234. These are the settings the July rows record (Qwen stops at 512 tokens, the translators at 768).
- gemini-3.1-flash-lite at thinking level minimal, and gemini-3.1-pro-preview with no thinking setting (its default, high). Both at temperature 0 with at most 32,768 output tokens, on Vertex AI's global endpoint.
- All three use prompt p1-v1, unchanged.

**Translators:** t1 (DeepSeek-Coder-V2-Lite-Instruct), t2 (GLM-4-9B-0414), t3 (Qwen2.5-Coder-7B-Instruct) and t6 (deepseek-coder-6.7b-instruct), on prompt p1-v1. Greedy, at most 768 new tokens, with the engine settings above.

**Producer checks, before any MATH problem:**
- **GPU box.** For each of the five roles, 5 SVAMP problems from the July files are re-run.
  - The prompt must tokenize to the length the July row recorded, or the role stops.
  - The count of outputs identical to July's is reported, not gated: greedy kernels differ across GPUs and vLLM versions.
- **Gemini.** For each model, 10 SVAMP prompts must token-count to the input tokens August's rows recorded.
  - Then a smoke test on 5 problems: every call replied, none at the output cap, at least 4 with a FINAL line.

**Calls.** A failed Gemini call (an error, or a reply with no text) is retried up to 6 times. A problem with no reply after three runs is scored as no answer.

**Cost:** Gemini cap $15 for both models together (estimate under $8). One rented A100 for about 1–2 hours (not capped here).

**Verification, the paper's pipeline unchanged:**
- Answers are read with `extract_final_v2`.
- Each answer is checked with `stage2_lib.verify` against each translator's encoding (Z3, 10 s).
- An answer is certified when at least 3 of the 4 certify it.
- Correct means `stage2_lib.answers_match` against the gold.

## The pilot decision (primary)

- **G** is the number of the 50 problems on which at least 3 of the 4 translators' encodings certify the gold answer. It involves no generator.
- **Go**, meaning a full MATH study with this panel is worth registering: G is at least 10 (20%).
- **No-go:** G is at most 4 (8%).
- **Marginal:** G from 5 to 9. The author decides, and the outcome is reported as marginal.
- For scale: P7's consensus sets put the share of problems whose 3-translator consensus is the correct answer at 57.6% on SVAMP, 35.5% on GSM8K and 29.3% on GSM-Hard.

## Secondary (description only)

Fifty problems can't estimate certified error, so no claim about it comes from this pilot.

- **S1, generators:** accuracy, certified, certified-wrong and coverage at k≥3 for each generator. Also the FINAL-tag rate, Qwen's 512-token stops and Pro's thinking tokens.
- **S2, translators:** how often each one certifies the gold answer, and the verifier's status on the rest (no code, parse error, not entailed, timeout and so on). Also 768-token stops, and the SVAMP output identity.
- **S3, consensus:** P7's C_3 and F_3 over the candidate answers (the gold and the three generators' answers), and whether every certified-wrong answer lies in F_3.
- **S4, matching:** accuracy when an answer to a fraction gold is accepted within a relative 1e-4, since generators may write a fraction as a rounded decimal.
- **S5, by subject:** G within each subject.

## Deviations, disclosed in advance

- The prompts are the GSM prompts: the generator's system line says "grade-school word problems" and the translator's says "word problem". They are unchanged on purpose: the pilot tests the pipeline as it is.
- Qwen's 512-token cap is the July setting. MATH solutions run longer, so some will stop at the cap. It is kept for parity and reported.
- MATH problems are widely published, so the generators have likely seen many of them.
- The GPU, the vLLM version and the Gemini model versions will differ from July's and August's. All are logged.

## Files

- Inputs sent with the notebooks: `math_pilot/math50.jsonl`, `parity_reference.json`, `math_pilot_worker.py`
- GPU rows: `ckpt/math_pilot/raw_{gen,t1,t2,t3,t6}_math50.jsonl`, with `parity_<role>_math50.json`
- Gemini rows: `ckpt/math_pilot/raw_gen_{flashlite,gemini}_math50.jsonl`
- Notebooks: `math_pilot_gpu.ipynb` (GPU box), `math_pilot.ipynb` (laptop); outputs in `out/math_pilot/<timestamp>/`
