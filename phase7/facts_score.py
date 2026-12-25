"""Scores key facts. A key gives, for each of the nine fields, the printed wordings that count as right (any one is enough), or [] when the page does not say.
sure: shown as certain. marked: shown with "please confirm". The worst result is a wrong answer shown as sure."""
import collections, re, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "phase7/key_facts"), str(R / "app"), str(R / "engine")]          # taken out of the app after the final test
import facts
LABEL = dict(facts.FIELDS); flat = lambda s: re.sub(r"[\W_]+", "", re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", s.lower()))
def one(rows, key):
    """rows: [(label, value, state)] as the app shows them. Returns {field: verdict}."""
    got = {l: (v, s) for l, v, s in rows}; out = {}
    for k, label in facts.FIELDS:
        v, s = got.get(label, ("", "absent")); want = key.get(k, [])
        if s in ("absent", "unreadable") or not v: out[k] = "missed" if want else "rightly absent"; continue
        out[k] = ("right" if any(flat(w) in flat(v) for w in want) else "wrong") + (", sure" if s == "ok" else ", marked")
    return out
def total(rows, keys, show=True):
    T = collections.defaultdict(collections.Counter)
    for n, key in keys.items():
        for k, x in one(rows[n], key).items():
            T[k][x] += 1
            if show and x in ("wrong, sure", "wrong, marked", "missed"): print(f"   {n} {LABEL[k]}: {x}: {next((v for l, v, _ in rows[n] if l == LABEL[k]), '')[:110]!r}, the page says {key.get(k, [])[:2]}")
    A = sum(T.values(), collections.Counter()); C = ("right, sure", "right, marked", "wrong, marked", "wrong, sure", "missed", "rightly absent")
    for k, _ in facts.FIELDS: print(f"{LABEL[k]:18}", "  ".join(f"{c}: {T[k][c]}" for c in C))
    print(f"{'ALL':18}", "  ".join(f"{c}: {A[c]}" for c in C)); return A
