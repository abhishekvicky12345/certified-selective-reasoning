"""ceiling_lib (24 Oct 2026). P7 Phase 1 step 1: the values verify() certifies for one encoding, under stage2_lib's semantics.

Candidate values come from Z3 models, one per reading (strict, then Int->Real promoted), and a
value counts only if stage2_lib.verify() itself certifies it. Uses stage2_lib's own parsing
(extract_smt, answer_sort, promote_ints, check_one_semantics); nothing here re-implements them."""
import importlib.util
import math
from fractions import Fraction
import z3

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

S2 = None
PROBE = "csrprobeanswer"

def init(stage2_path):
    global S2
    S2 = load(stage2_path, "stage2_lib_as_run")
    return S2

def model_value(body, sort, timeout_ms):
    """One model's value of `answer` for this reading: (Fraction|None, status)."""
    if sort not in ("Int", "Real"):
        return None, f"sort_{sort}"
    src = f"{body}\n(declare-const {PROBE} {sort})\n(assert (= {PROBE} answer))\n"
    s = z3.Solver()
    s.set("timeout", timeout_ms)
    try:
        s.from_string(src)
    except z3.Z3Exception as e:
        return None, "parse_error"
    r = s.check()
    if r == z3.unsat:
        return None, "unsat"
    if r == z3.unknown:
        return None, "unknown:" + s.reason_unknown()
    m = s.model()
    c = z3.Int(PROBE) if sort == "Int" else z3.Real(PROBE)
    v = m.eval(c, model_completion=True)
    if z3.is_int_value(v):
        return Fraction(v.as_long()), "ok"
    if z3.is_rational_value(v):
        return Fraction(v.numerator_as_long(), v.denominator_as_long()), "ok"
    return None, "non_rational"

def certified_values(text, timeout_ms=10000):
    """Return dict: values (sorted list of Fractions verify() certifies), per-reading detail."""
    out = {"values": [], "strict": None, "promoted": None}
    body, note = S2.extract_smt(text)
    out["extract"] = note
    if not body:
        out["strict"] = out["promoted"] = "no_code"
        return out
    vals = []
    for reading, b in (("strict", body), ("promoted", S2.promote_ints(body))):
        sort = S2.answer_sort(b)
        if sort is None:
            out[reading] = "no_answer_var"
            continue
        v, st = model_value(b, sort, timeout_ms)
        if v is None:
            out[reading] = st
            continue
        verdict, _ = S2.check_one_semantics(b, v, timeout_ms)
        out[reading] = verdict if verdict != "certified" else "certified"
        out[reading + "_value"] = str(v)
        if verdict == "certified" and v not in vals:
            vals.append(v)
    # a value counts only if verify() itself certifies it
    confirmed = []
    for v in vals:
        r = S2.verify(text, v, timeout_ms)
        if r["certified"]:
            confirmed.append(v)
        else:
            out.setdefault("not_confirmed", []).append(str(v))
    out["values"] = sorted(confirmed)
    return out


# ---------------------------------------------------------------------------
# File runner with a resumable cache (one JSON line per encoding)
# ---------------------------------------------------------------------------
import json as _json
import os as _os
import time as _time
from concurrent.futures import ProcessPoolExecutor as _Pool

_STAGE2_PATH = None
_TIMEOUT = 10000


def _init_worker(stage2_path, timeout_ms):
    global _STAGE2_PATH, _TIMEOUT
    _STAGE2_PATH, _TIMEOUT = stage2_path, timeout_ms
    init(stage2_path)


def _work(item):
    key, text = item
    t0 = _time.time()
    r = certified_values(text, _TIMEOUT)
    r["values"] = [str(v) for v in r["values"]]
    r["key"] = key
    r["sec"] = round(_time.time() - t0, 3)
    return r


def _text_of(r):
    o = r.get("outputs")
    return (o[0] if o else "") if isinstance(o, list) else (o or "")


def certified_values_file(raw_path, cache_path, stage2_path, timeout_ms=10000, procs=2):
    """pid -> record with Fraction values, computing only what the cache lacks."""
    raw_path, cache_path = str(raw_path), str(cache_path)
    _os.makedirs(_os.path.dirname(cache_path), exist_ok=True)
    done = {}
    if _os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = _json.loads(line)
                    done[r["key"]] = r
    with open(raw_path, encoding="utf-8") as fh:
        recs = [_json.loads(l) for l in fh if l.strip()]
    todo = [(r["pid"], _text_of(r)) for r in recs if r["pid"] not in done]
    if todo:
        with _Pool(max(1, procs), initializer=_init_worker, initargs=(str(stage2_path), timeout_ms)) as pool, \
                open(cache_path, "a", encoding="utf-8") as out:
            for r in pool.map(_work, todo, chunksize=20):
                out.write(_json.dumps(r) + "\n")
                done[r["key"]] = r
    res = {}
    for r in recs:
        d = dict(done[r["pid"]])
        d["values"] = [Fraction(v) for v in d["values"]]
        res[r["pid"]] = d
    return res


# ---------------------------------------------------------------------------
# G0.2 probe: does any encoding certify a value outside the set found above?
# ---------------------------------------------------------------------------
def probe_targets(values):
    """Two values that cannot be in `values`: an integer above all of them, and that integer + 1/7."""
    base = max(values) if values else Fraction(0)
    w_int = Fraction(math.floor(base) + 7919)
    return [w_int, w_int + Fraction(1, 7)]


def probe(text, values, timeout_ms=10000):
    """verify() on two values outside `values`. Any 'certified' is a finding: either a reading
    certifies two values (Lemma 2 broken) or the candidate set missed a certified value."""
    out = {}
    for w in probe_targets(values):
        r = S2.verify(text, w, timeout_ms)
        out[str(w)] = {"certified": bool(r["certified"]), "as_written": r["as_written"], "int_promoted": r["int_promoted"]}
    return out


def _work_probe(item):
    key, text, vals = item
    t0 = _time.time()
    r = {"key": key, "probe": probe(text, [Fraction(v) for v in vals], _TIMEOUT)}
    r["sec"] = round(_time.time() - t0, 3)
    return r


def probe_file(raw_path, values_by_pid, cache_path, stage2_path, timeout_ms=10000, procs=2):
    """pid -> probe record, computing only what the cache lacks."""
    raw_path, cache_path = str(raw_path), str(cache_path)
    _os.makedirs(_os.path.dirname(cache_path), exist_ok=True)
    done = {}
    if _os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = _json.loads(line)
                    done[r["key"]] = r
    with open(raw_path, encoding="utf-8") as fh:
        recs = [_json.loads(l) for l in fh if l.strip()]
    todo = [(r["pid"], _text_of(r), [str(v) for v in values_by_pid[r["pid"]]]) for r in recs if r["pid"] not in done]
    if todo:
        with _Pool(max(1, procs), initializer=_init_worker, initargs=(str(stage2_path), timeout_ms)) as pool, \
                open(cache_path, "a", encoding="utf-8") as out:
            for r in pool.map(_work_probe, todo, chunksize=20):
                out.write(_json.dumps(r) + "\n")
                done[r["key"]] = r
    return {r["pid"]: done[r["pid"]] for r in recs}
