"""Scores crossed.json: does Patram see words crossed out by hand? No GPU. Run: python score_crossed.py [--show]"""
import json, pathlib, re, sys
D = json.loads((pathlib.Path(__file__).resolve().parent / "crossed.json").read_text(encoding="utf-8")); w = lambda s: re.findall(r"[a-z]{3,}", re.sub(r"<[^>]*>", " ", s).lower())
said = lambda a: not re.match(r"\W*(none|no\b|there are no)", re.sub(r"<[^>]*>", " ", a).strip(), re.I) and bool(w(a)); C = {n: d["answer"] for n, d in D["clean"].items() if n != "x24"}; false = {n: a for n, a in C.items() if said(a)}
def found(words, text):
    """At least half of the drawn-over words are named."""
    return sum(x.lower() in w(text) for x in words) * 2 >= len(words)
G = D["drawn"]; right = [n for n, d in G.items() if said(d["answer"]) and found(d["words"], d["answer"])]; short = [n for n in right if len(w(G[n]["answer"])) <= 3 * len(G[n]["words"])]
mark = lambda h: " ".join(b for _, b in re.findall(r"<(del|s|strike)>(.*?)</\1>", h or "", re.S)); dels = [n for n, d in G.items() if found(d["words"], mark(d.get("read")))]; anyd = [n for n, d in G.items() if mark(d.get("read"))]
print(f"Asked which words are crossed out: untouched pages with a false claim {len(false)} of {len(C)}; drawn-over words named {len(right)} of {len(G)} (without naming much else: {len(short)})")
print("Real page x24, answer:", D["clean"]["x24"]["answer"][:200].replace("\n", " ")); print("Real page x24, marked while reading:", mark(D.get("x24_read"))[:200] or "nothing")
print(f"Marked as crossed out while reading, without being asked: right words on {len(dels)} of {len(G)}, any mark on {len(anyd)}")
print("Rule (at least 14 of 20 named, at most 1 false claim):", "met" if len(right) >= 14 and len(false) <= 1 else "not met")
if "--show" in sys.argv:
    for n, a in false.items(): print("  false", n, a[:120].replace("\n", " "))
    for n, d in G.items(): print("  drawn", n, d["words"], "| answer:", d["answer"][:110].replace("\n", " "), "| read:", mark(d.get("read"))[:80])
