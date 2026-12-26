"""s9_analysis (26 Dec 2026): the faithfulness check of 100 certified answers (S9, P7 amendment 1, section A5).

    python s9_analysis.py                 (in the folder of s9_rate.py, after its sheet is locked)

It reports what A5 registers, for the author's final labels:
- a certificate is VPU-dependent if fewer than 3 of its certifying programs are faithful or literal;
- it is literal-dependent if fewer than 3 are faithful;
- the problems whose published answer isn't right, and those that are ambiguous or ill-posed;
- per benchmark and pooled, each count with a one-sided 95% upper bound (Wilson at z = 1.645, or 1 - 0.05^(1/n) if the count is 0),
  the pooled share also weighted by the size of each benchmark's stratum, and the share of each program label.
No decision hangs on any of it. Not registered, and reported beside it: the same counts for the author's first labels (given before
he saw the AI's first pass) and for the first pass, how often the two agree, and the pace of the sheet.

"Unclear" is neither faithful nor literal, so it counts against a certificate. The line "without unclear" shows how much hangs on that.
Standard library only. Written before any label existed, and tested on made-up ones.
"""
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PAGE_SHA = "afcbbd9731e54eee66bbbeafb5b39579d552d4b9d7f092af57cb8b31c045c97b"          # s9_rate.py, line ends as LF
SIZES = {"svamp": 576, "gsm8k": 468, "gsm_hard": 386, "gsm_symbolic_main": 1788, "gsm_symbolic_p1": 925}   # A5's strata
NAMES = {"svamp": "SVAMP", "gsm8k": "GSM8K", "gsm_hard": "GSM-Hard", "gsm_symbolic_main": "GSM-Symbolic main", "gsm_symbolic_p1": "GSM-Symbolic p1"}
MEASURES = ["VPU-dependent", "literal-dependent", "published answer not right", "ambiguous or ill-posed"]
PROGRAM_LABELS = ["faithful", "literal", "unfaithful", "unclear"]
Z = 1.645


def stop(text):
    sys.exit("STOPPED: " + text)


def upper(k, n):
    """A5's one-sided 95% upper bound for k of n."""
    if k == 0:
        return 1 - 0.05 ** (1 / n)
    p, d = k / n, 1 + Z * Z / n
    return min(1.0, (p + Z * Z / (2 * n) + Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))) / d)


def measures(truth, labels):
    """A5's derived facts for one problem: {measure: 0 or 1}. labels: the labels of its certifying programs."""
    c = Counter(labels)
    return {"VPU-dependent": int(c["faithful"] + c["literal"] < 3), "literal-dependent": int(c["faithful"] < 3),
            "published answer not right": int(truth == "not_gold"), "ambiguous or ill-posed": int(truth == "ambiguous"),
            "VPU-dependent, without unclear": int(c["faithful"] + c["literal"] + c["unclear"] < 3)}


def count(judged):
    """judged: {item: (dataset, truth, {program: label})} -> the registered table."""
    got = {i: (ds, measures(truth, labels.values())) for i, (ds, truth, labels) in judged.items()}
    out = {}
    for m in [*MEASURES, "VPU-dependent, without unclear"]:
        per = {ds: (sum(x[m] for d, x in got.values() if d == ds), sum(d == ds for d, _ in got.values())) for ds in SIZES}
        k, n = sum(a for a, _ in per.values()), sum(b for _, b in per.values())
        out[m] = {"pooled": {"count": k, "of": n, "share": k / n, "upper_95": upper(k, n),
                             "weighted_share": sum(SIZES[ds] * a / b for ds, (a, b) in per.items()) / sum(SIZES.values())},
                  **{ds: {"count": a, "of": b, "upper_95": upper(a, b)} for ds, (a, b) in per.items()}}
    lab = {ds: Counter(x for d, _, labels in judged.values() if d == ds for x in labels.values()) for ds in SIZES}
    total = sum(lab.values(), Counter())
    return {"measures": out, "programs": {"pooled": {x: total[x] for x in PROGRAM_LABELS}, **{ds: {x: c[x] for x in PROGRAM_LABELS} for ds, c in lab.items()}}}


def pace(rows):
    """Seconds between two saved items, and the sittings (a new one starts after 15 minutes without a save)."""
    t = sorted(dt.datetime.fromisoformat(r["judged_at"]) for r in rows.values())
    gaps = [(b - a).total_seconds() for a, b in zip(t, t[1:])]
    within = [g for g in gaps if g <= 900]
    return {"first": t[0].isoformat(), "last": t[-1].isoformat(), "sittings": 1 + sum(g > 900 for g in gaps),
            "median_seconds_between_items": statistics.median(within) if within else None, "minutes_of_work": round(sum(within) / 60, 1)}


def main():
    page_file = HERE / "s9_rate.py"
    if not page_file.exists() or hashlib.sha256(page_file.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != PAGE_SHA:
        stop("s9_rate.py isn't next to this file, or it isn't the version of 26 December")
    spec = importlib.util.spec_from_file_location("s9_rate", page_file)
    page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(page)
    sheet = page.Sheet("author")
    lock = sheet.lock_record()
    if lock is None:
        stop('the sheet isn\'t locked yet. Finish it with "python s9_rate.py" and press "Lock the sheet"')
    if not lock["intact"] or lock["packet_sha256"] != page.PACKET_SHA:
        stop("the sheet has changed since it was locked, or it belongs to another packet")
    rows = sheet.read()
    if any(not page.finished(r) for r in rows.values()) or len(rows) != 100:
        stop("the locked sheet has unfinished items")
    ds_of = {i: page.BY[i]["pid"].split("/")[0] for i in rows}
    if Counter(ds_of.values()) != dict.fromkeys(SIZES, 20):
        stop("the packet doesn't hold 20 problems from each benchmark")
    asked = {i: page.asked(i) for i in rows}
    sets = {"final": {i: (ds_of[i], r["truth"], {t: r[t] for t in asked[i]}) for i, r in rows.items()},
            "first": {i: (ds_of[i], r["first_truth"], {t: r["first_" + t] for t in asked[i]}) for i, r in rows.items()},
            "ai": {i: (ds_of[i], page.BY[i]["ai"]["truth"], {t: page.BY[i]["ai"]["labels"][t][0] for t in asked[i]}) for i in rows}}
    res = {"registration": "P7 amendment 1, A5 (commit 8d7fa9a)", "lock": {k: lock[k] for k in ("sha256", "locked_local", "packet_sha256", "rows")},
           "sample": [page.BY[i]["pid"] for i in rows], "strata": SIZES, "counts": {name: count(s) for name, s in sets.items()}, "pace": pace(rows)}
    cells = [(i, t) for i in rows for t in asked[i]]
    same = lambda a, b: {"programs": sum(sets[a][i][2][t] == sets[b][i][2][t] for i, t in cells), "of_programs": len(cells),
                         "published_answers": sum(sets[a][i][1] == sets[b][i][1] for i in rows), "of_items": len(rows)}
    moved = [(sets["first"][i][2][t], sets["final"][i][2][t], sets["ai"][i][2][t]) for i, t in cells if sets["first"][i][2][t] != sets["final"][i][2][t]]
    moved += [(sets["first"][i][1], sets["final"][i][1], sets["ai"][i][1]) for i in rows if sets["first"][i][1] != sets["final"][i][1]]
    res["agreement"] = {"first labels and the AI's first pass": same("first", "ai"), "final labels and the AI's first pass": same("final", "ai"),
                        "labels changed after the comparison": len(moved), "of these, changed to the label of the AI": sum(b == c for _, b, c in moved)}
    pct = lambda x: f"{100 * x:.1f}%"
    lines = []
    say = lambda s="": (print(s), lines.append(s))
    title = {"final": "The author's final labels (what A5 registers)", "first": "The author's first labels, before he saw the AI's first pass", "ai": "The AI's first pass of 3 November"}
    say(f"S9: {len(rows)} certified answers, {len(cells)} certifying programs. Sheet locked {lock['locked_local']}, sha256 {lock['sha256'][:16]}...")
    for name in ("final", "first", "ai"):
        c = res["counts"][name]
        say(f"\n{title[name]}")
        say(f"  {'':<34}{'pooled':>12}{'upper 95%':>11}{'weighted':>10}   " + "".join(f"{NAMES[ds]:>19}" for ds in SIZES))
        for m in MEASURES + (["VPU-dependent, without unclear"] if c["programs"]["pooled"]["unclear"] else []):
            p = c["measures"][m]["pooled"]
            say(f"  {m:<34}{str(p['count']) + ' of ' + str(p['of']):>12}{pct(p['upper_95']):>11}{pct(p['weighted_share']):>10}   "
                + "".join(f"{str(c['measures'][m][ds]['count']) + ' (<= ' + pct(c['measures'][m][ds]['upper_95']) + ')':>19}" for ds in SIZES))
        say("  programs: " + ", ".join(f"{x} {c['programs']['pooled'][x]} ({pct(c['programs']['pooled'][x] / len(cells))})" for x in PROGRAM_LABELS))
    a = res["agreement"]
    f = a["first labels and the AI's first pass"]
    say(f"\nBefore the comparison, the author and the AI gave the same label to {f['programs']} of {f['of_programs']} programs and to {f['published_answers']} of {f['of_items']} published answers.")
    say(f"After it he changed {a['labels changed after the comparison']} labels, {a['of these, changed to the label of the AI']} of them to the AI's.")
    p = res["pace"]
    say(f"Pace: {p['sittings']} sitting(s), a median of {p['median_seconds_between_items']} seconds between items, {p['minutes_of_work']} minutes in all.")
    out = page.FOLDER / "results" / dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True)
    (out / "s9_results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    with open(out / "s9_labels.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "pid", "program", "first", "final", "ai", "note", "judged_at"])
        for i, r in rows.items():
            w.writerow([i, r["pid"], "published answer", r["first_truth"], r["truth"], sets["ai"][i][1], r["note"], r["judged_at"]])
            for t in asked[i]:
                w.writerow([i, r["pid"], t, r["first_" + t], r[t], sets["ai"][i][2][t], "", ""])
    (out / "S9_RESULTS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"\nResults in {out}")


if __name__ == "__main__":
    main()
