"""python summary.py: counts what sessions.csv holds. With no sessions it says so."""
import csv, pathlib, statistics as st
R = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "sessions.csv", encoding="utf-8-sig")))
if not R: raise SystemExit("No sessions recorded. No user feedback may be claimed.")
bad = [r for r in R if r["condition"] not in ("usual", "ours") or r["result"] not in ("right", "wrong", "gave up", "helped")]
if bad: raise SystemExit(f"condition must be usual or ours; result must be right, wrong, gave up or helped: {bad[0]}")
print("people:", len({r["person"] for r in R}))
for c in ("usual", "ours"):
    x = [r for r in R if r["condition"] == c and r["question"][0] != "W"]; s = [float(r["seconds"]) for r in x if r["result"] == "right" and r["seconds"]]
    print(c, {k: sum(r["result"] == k for r in x) for k in ("right", "wrong", "gave up", "helped")}, "of", len(x), "| median seconds when right:", st.median(s) if s else "-")
w = [r for r in R if r["question"] == "W2"]; print("noticed the warning:", sum(r["result"] == "right" for r in w), "of", len(w))
