"""cvc5_lib (24 Oct 2026): cvc5 cross-check of stage2_lib certificates.

For one encoding, one reading (strict = as written, promoted = stage2_lib.promote_ints) and one value v, ask cvc5
the two questions stage2_lib.check_one_semantics asks Z3: are the constraints satisfiable, and is
constraints AND NOT (answer = v) unsatisfiable? The body and the literal are stage2_lib's own
(extract_smt, promote_ints, smt_literal); nothing is rewritten for cvc5."""
import importlib.util
import cvc5

S2 = None


def init(stage2_path):
    global S2
    spec = importlib.util.spec_from_file_location("stage2_lib_as_run", stage2_path)
    S2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S2)
    return S2


def _check(src, timeout_ms):
    tm = cvc5.TermManager()
    solver = cvc5.Solver(tm)
    solver.setOption("tlimit-per", str(timeout_ms))
    solver.setLogic("ALL")
    sm = cvc5.SymbolManager(tm)
    parser = cvc5.InputParser(solver, sm)
    parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, src, "encoding")
    while True:
        cmd = parser.nextCommand()
        if cmd.isNull():
            break
        cmd.invoke(solver, sm)
    r = solver.checkSat()
    if r.isSat():
        return "sat"
    if r.isUnsat():
        return "unsat"
    return "unknown:" + str(r.getUnknownExplanation())


def check(text, value, reading, timeout_ms=10000):
    """cvc5's verdict on (encoding, value) under one reading: certified / unsat_constraints / not_entailed / ..."""
    body, _ = S2.extract_smt(text)
    if not body:
        return "no_code"
    if reading == "promoted":
        body = S2.promote_ints(body)
    sort = S2.answer_sort(body)
    if sort is None:
        return "no_answer_var"
    lit = S2.smt_literal(value, sort)
    if lit is None:
        return "sort_mismatch"
    try:
        r1 = _check(body, timeout_ms)
    except Exception as e:                     # cvc5 raises on what it cannot parse or type-check
        return "cvc5_parse_error: " + str(e).strip().splitlines()[0][:100]
    if r1 == "unsat":
        return "unsat_constraints"
    if r1 != "sat":
        return "timeout_sat " + r1
    try:
        r2 = _check(body + f"\n(assert (not (= answer {lit})))\n", timeout_ms)
    except Exception as e:
        return "cvc5_parse_error: " + str(e).strip().splitlines()[0][:100]
    if r2 == "unsat":
        return "certified"
    if r2 == "sat":
        return "not_entailed"
    return "timeout_entail " + r2


# ---------------------------------------------------------------------------
# Worker-side runner (importable, so it also works with Windows' spawn start method)
# ---------------------------------------------------------------------------
import time as _time
_TIMEOUT = 10000


def _init_worker(stage2_path, timeout_ms):
    global _TIMEOUT
    _TIMEOUT = timeout_ms
    init(stage2_path)


def _work(item):
    key, text, value, reading = item
    from fractions import Fraction
    t0 = _time.time()
    return {"key": key, "cvc5": check(text, Fraction(value), reading, _TIMEOUT), "sec": round(_time.time() - t0, 3)}
