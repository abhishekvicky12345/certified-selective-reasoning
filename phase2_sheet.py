"""phase2_sheet (22 Dec 2026): check, lock and read the author's P7 Phase 2 verdict sheet.

The sheet is author/phase2_author_verdicts.csv in the Phase 2 folder. Its rules are the review file's (4 Nov):
- y in author_checked, and the date in rated_on, on every row the author has checked;
- a label in author_label only where the author disagrees with the first pass, so a blank means "I agree";
- an October verdict stands and need not be re-rated (P7, B4).

The lock is the sheet's SHA-256, written to author/phase2_author_lock.json before anything is compared with the
verdicts (P8 C3, P12 C3). Later notebooks read the verdicts through load_locked(), which refuses a sheet that isn't
locked, or that has changed since. Standard library only.
"""
import csv
import datetime as dt
import hashlib
import io
import json
import os
import stat
from collections import Counter
from pathlib import Path

SHEET, LOCK, COPY = "phase2_author_verdicts.csv", "phase2_author_lock.json", "phase2_author_verdicts_LOCKED.csv"
ITEMS = [f"F{i:03d}" for i in range(1, 153)] + [f"X{i:03d}" for i in range(1, 35)]
NEEDED = ["item", "dataset", "first_pass_label", "october_verdict", "author_label", "author_checked", "rated_on"]
LABELS = {"l": "L", "m": "M", "amb": "Amb", "tol": "Tol"}
N_OCTOBER = 21


class SheetError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path):
    """Rows of a CSV as saved by Python or by Excel (UTF-8 or Windows encoding; comma, semicolon or tab)."""
    raw = Path(path).read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    head = text.split("\n", 1)[0]
    sep = max(",;\t", key=head.count)
    return [{(k or "").strip(): (v or "").strip() if isinstance(v, str) else v for k, v in r.items()}
            for r in csv.DictReader(io.StringIO(text, newline=""), delimiter=sep)
            if any(isinstance(v, str) and v.strip() for v in r.values())]


def label_of(text):
    """'' stays '', a known label comes back in its standard spelling, anything else is None."""
    t = (text or "").strip()
    return "" if not t else LABELS.get(t.lower())


def is_checked(row):
    return row["author_checked"].lower() in ("y", "yes")


def final_label(row):
    """The author's verdict: October's stands (B4), then a label the author typed, then the first pass, once checked."""
    return label_of(row["october_verdict"]) or label_of(row["author_label"]) or label_of(row["first_pass_label"])


def _ids(items, most=12):
    items = list(items)
    return ", ".join(items[:most]) + (f" and {len(items) - most} more" if len(items) > most else "")


def check(phase2, sheet=None):
    """Reads the sheet. Returns {"rows", "problems" (each one blocks the lock), "notes", "counts"}."""
    phase2 = Path(phase2)
    path = Path(sheet) if sheet else phase2 / "author" / SHEET
    if not path.exists():
        raise SheetError(f"not found: {path}")
    rows, problems, notes = read_csv(path), [], []
    missing = [c for c in NEEDED if not rows or c not in rows[0]]
    if missing:
        raise SheetError(f"{path.name} lacks the columns {missing}. Has its first line changed?")
    got = Counter(r["item"] for r in rows)
    lost, extra = [i for i in ITEMS if got[i] == 0], [i for i in got if i not in set(ITEMS)]
    twice = [i for i, n in got.items() if n > 1]
    if lost or extra or twice:
        raise SheetError(f"the items are not F001-F152 and X001-X034, once each: missing {_ids(lost) or 'none'}; "
                         f"unknown {_ids(extra) or 'none'}; repeated {_ids(twice) or 'none'}")
    # the first pass, as frozen on 3 Nov
    fp_dir = phase2 / "firstpass"
    frozen = json.loads((fp_dir / "firstpass_freeze.json").read_text(encoding="utf-8"))["merged_sha256"]
    if sha256(fp_dir / "firstpass_all.csv") != frozen:
        raise SheetError("firstpass_all.csv is not the frozen first pass (its SHA-256 differs from firstpass_freeze.json)")
    first = {r["item"]: r["label"] for r in read_csv(fp_dir / "firstpass_all.csv")}
    moved = [r["item"] for r in rows if r["first_pass_label"] != first[r["item"]]]
    if moved:
        problems.append(f"first_pass_label was changed on {_ids(moved)}. Type your own label in author_label instead")
    october = [r for r in rows if r["october_verdict"]]
    if len(october) != N_OCTOBER or any(not label_of(r["october_verdict"]) for r in october):
        problems.append(f"october_verdict should hold {N_OCTOBER} verdicts; it holds {len(october)}")
    bad = [f"{r['item']} ({r['author_label']})" for r in rows if label_of(r["author_label"]) is None]
    if bad:
        problems.append(f"author_label is not L, M, Amb or Tol on {_ids(bad)}")
    odd = [f"{r['item']} ({r['author_checked']})" for r in rows if r["author_checked"] and not is_checked(r)]
    if odd:
        problems.append(f"author_checked is neither y nor blank on {_ids(odd)}")
    open_ = [r["item"] for r in rows if not r["october_verdict"] and not is_checked(r)]
    if open_:
        problems.append(f"{len(open_)} row{'s are' if len(open_) > 1 else ' is'} not checked yet (no y in author_checked): {_ids(open_)}")
    typed = [r["item"] for r in rows if not r["october_verdict"] and not is_checked(r) and r["author_label"]]
    if typed:
        notes.append(f"{len(typed)} of the unchecked rows already have a label: {_ids(typed)}. Add the y if they are done")
    dates = Counter(r["rated_on"] for r in rows if r["rated_on"])
    checked = [r for r in rows if is_checked(r)]
    if checked and not dates:
        problems.append("rated_on is blank on every row. Phase 2's start is your first date (amendment 1, A3)")
    undated = [r["item"] for r in checked if not r["rated_on"] and not r["october_verdict"]]
    if dates and undated:
        notes.append(f"no date in rated_on for {len(undated)} checked rows: {_ids(undated)}")
    differ = [r["item"] for r in october if label_of(r["author_label"]) not in ("", None, label_of(r["october_verdict"]))]
    if differ:
        notes.append(f"you typed another label on {_ids(differ)}, but the October verdict stands (P7, B4)")
    if not checked:
        others = sorted((f for f in path.parent.iterdir() if f.is_file() and f.suffix.lower() in (".csv", ".xlsx", ".ods")
                         and f.name not in (SHEET, COPY)), key=lambda f: -f.stat().st_mtime)
        saved = dt.datetime.fromtimestamp(path.stat().st_mtime).strftime("%d %b %Y %H:%M")
        notes.append(f"this file was last saved on {saved}" + (f"; the folder also holds {_ids(f.name for f in others)}" if others
                     else ". If you filled a copy elsewhere, save it here under this name, as CSV"))
    changed = [r["item"] for r in rows if not r["october_verdict"] and label_of(r["author_label"]) not in
               ("", None, r["first_pass_label"])]
    return {"path": path, "rows": rows, "problems": problems, "notes": notes,
            "counts": {"rows": len(rows), "checked": len(checked), "october_verdicts_kept": len(october),
                       "changed_from_first_pass": len(changed), "rated_on": dict(sorted(dates.items()))}}


def show(result):
    c = result["counts"]
    print(f"{result['path'].name}: {c['rows']} rows, {c['checked']} checked, {c['october_verdicts_kept']} October verdicts kept, "
          f"{c['changed_from_first_pass']} changed from the first pass")
    for p in result["problems"]:
        print("  TO FIX:", p)
    for n in result["notes"]:
        print("  note:  ", n)
    print("READY TO LOCK." if not result["problems"] else "NOT READY: nothing has been locked.")


def lock(phase2):
    """Locks a complete sheet: its SHA-256 and a read-only copy. A sheet can be locked once."""
    phase2 = Path(phase2)
    author = phase2 / "author"
    if (author / LOCK).exists():
        _, old = load_locked(phase2)
        print(f"Already locked on {old['locked_local']}, and unchanged since: sha256 {old['sha256']}")
        return old
    r = check(phase2)
    if r["problems"]:
        show(r)
        raise SheetError("the sheet isn't ready, so nothing was locked")
    sha = sha256(r["path"])
    copy = author / COPY
    if copy.exists():
        raise SheetError(f"{COPY} exists without a lock file. Move it away, then lock again")
    copy.write_bytes(r["path"].read_bytes())
    os.chmod(copy, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)        # read-only
    now = dt.datetime.now().astimezone()
    out = {"what": "P7 Phase 2: the author's verdict sheet, locked. The label totals are left out on purpose, so that a "
                   "second rater can see this file", "sheet": SHEET, "copy": COPY, "sha256": sha,
           "locked_local": now.isoformat(timespec="seconds"),
           "locked_utc": now.astimezone(dt.timezone.utc).isoformat(timespec="seconds"), **r["counts"],
           "first_pass_sha256": sha256(phase2 / "firstpass" / "firstpass_all.csv")}
    with open(author / LOCK, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    show(r)
    print(f"LOCKED {out['locked_local']}\nsha256 {sha}")
    return out


def load_locked(phase2):
    """The locked verdicts: ({item: row with "label"}, the lock record). Raises SheetError if there is no valid lock."""
    phase2 = Path(phase2)
    author = phase2 / "author"
    if not (author / LOCK).exists():
        raise SheetError("the Phase 2 verdicts are not locked yet. Finish the sheet, then run p7_phase2_lock.ipynb")
    rec = json.loads((author / LOCK).read_text(encoding="utf-8"))
    if not (author / COPY).exists() or sha256(author / COPY) != rec["sha256"]:
        raise SheetError(f"{COPY} is missing or isn't the file that was locked")
    if not (author / SHEET).exists() or sha256(author / SHEET) != rec["sha256"]:
        raise SheetError(f"{SHEET} has changed since it was locked on {rec['locked_local']}. The verdicts can't change after "
                         f"the lock: put {COPY} back over it")
    r = check(phase2, author / COPY)
    if r["problems"]:
        raise SheetError("the locked sheet is not complete: " + "; ".join(r["problems"]))
    return {x["item"]: dict(x, label=final_label(x)) for x in r["rows"]}, rec


def read_key(phase2):
    """Item -> problem, for a locked sheet only. Checks the key against the author log and the October verdicts."""
    phase2 = Path(phase2)
    rows, _ = load_locked(phase2)
    path = phase2 / "author_only" / "phase2_key.csv"
    want = json.loads((phase2 / "author" / "phase2_author_log.json").read_text(encoding="utf-8"))["key_sha256"]
    if sha256(path) != want:
        raise SheetError("phase2_key.csv is not the key that was sealed on 4 Nov (its SHA-256 differs)")
    key = {r["item"]: r for r in read_csv(path)}
    if set(key) != set(rows):
        raise SheetError("the key and the sheet don't hold the same items")
    off = [i for i, k in key.items() if k["reused_label"] != rows[i]["october_verdict"]]
    if off:
        raise SheetError(f"october_verdict differs from the sealed key on {_ids(off)}")
    return key
