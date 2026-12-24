"""Scores pages against truth.py. Usage: python evaluate.py results.json [variant]"""
import json, random, re, sys
from bs4 import BeautifulSoup
from engine import convert, values, words, pieces, to_blocks, shape_table, cross_check, UNCLEAR_RX
import truth
ROWS, HEADS, FACTS = dict(truth.ROWS), dict(truth.HEADS), {}
try:
    import truth_unseen as U; ROWS.update(U.ROWS); HEADS.update(U.HEADS); FACTS.update(U.FACTS)
except ImportError: pass
norm = lambda s: " " + " ".join(re.findall(r"[a-z0-9]+", re.sub(r"(\d)(st|nd|rd|th)(?=[a-z\W]|$)", r"\1 ", s.lower()))) + " "      # 24th and 24 are the same day
def page_rows(htm):
    """Table rows as the reader gets them: (text of all cells, is anything in the row marked)."""
    out, sec, tab = [], "", None
    for tr in BeautifulSoup(htm, "html.parser").find_all("tr"):
        cells = tr.find_all(["td", "th"]); marked = bool(tr.find("mark"))
        if tr.find_parent("table") is not tab: tab, sec = tr.find_parent("table"), ""
        if len(cells) == 1: sec = UNCLEAR_RX.sub("", cells[0].get_text(" ")) + " "           # a row under a section heading is read with that heading
        out.append((norm(sec * (len(cells) > 1) + UNCLEAR_RX.sub("", " ".join(c.get_text(" ") for c in cells))), marked, cells))
    return out
def score_page(n, htm):
    rows = page_rows(htm); s = {"rows": 0, "right": 0, "wrong_marked": 0, "wrong_silent": [], "right_marked": 0}
    for want in ROWS.get(n, []):
        s["rows"] += 1
        hit = [r for r in rows if all(norm(w) in r[0] for w in want)]
        if hit:
            s["right"] += 1; s["right_marked"] += hit[0][1]
        else:
            near = max(rows, key=lambda r: sum(norm(w) in r[0] for w in want), default=None)
            if near and near[1]: s["wrong_marked"] += 1
            else: s["wrong_silent"].append(want)
    soup = BeautifulSoup(htm, "html.parser"); hs = [(int(h.name[1]), h.get_text(" ")) for h in soup.find_all(re.compile("^h[1-6]$")) if h.get("id") != "chk"]
    want = [h for h in HEADS[n] if h]
    s["heads"] = len(want); s["heads_found"] = sum(any(norm(w) in norm(t) for _, t in hs) for w in want)
    s["heads_extra"] = [t for l, t in hs if not any(norm(w) in norm(t) for w in want) and "no title on this page" not in t]
    txt = norm(UNCLEAR_RX.sub("", soup.get_text(" "))); s["facts"] = len(FACTS.get(n, [])); s["facts_lost"] = [f for f in FACTS.get(n, []) if norm(f) not in txt]
    lv = [l for l, _ in hs]
    s["order_ok"] = lv.count(1) == 1 and lv[0] == 1 and all(b <= a + 1 for a, b in zip(lv, lv[1:]))
    t = soup.find_all("table"); s["tables"] = len(t); s["tables_headed"] = sum(bool(x.find("th", scope=["col", "row"])) for x in t)
    return s
def injected(src, ocr, seed=0, extra=()):
    """Change one digit of one value at a time and see whether the check marks it. Shows what the second reading can catch."""
    rng = random.Random(seed); blocks, _ = to_blocks(src)
    for b in blocks:
        if b["t"] == "table": shape_table(b)
    base = {(f["where"], f["start"]) for f in cross_check(blocks, ocr, extra=extra)["unclear"]}
    hit = near = tot = 0; quiet = []
    for (bi, k), s in list(pieces(blocks)):
        for st, en, kind, v in values(s):
            if (((bi, k), st)) in base: continue             # already marked, nothing to learn
            pos = [i for i in range(st, en) if s[i].isdigit()]
            if not pos: continue
            for _ in range(20):
                i = rng.choice(pos); d = rng.choice([x for x in "0123456789" if x != s[i]]); new = s[:i] + d + s[i + 1:]
                w = [x for x in values(new) if x[0] == st]
                if w and w[0][2] == kind and w[0][3] != v: break
            else: continue
            b = blocks[bi]; setv = lambda t: b.__setitem__("text", t) if k is None else b["items"].__setitem__(k, t) if isinstance(k, int) else b.__setitem__("caption", t) if k == "cap" else b["notes"].__setitem__(k[1], t) if k[0] == "note" else b["grid"][k[0]][k[1]].__setitem__("text", t)
            setv(new); c = cross_check(blocks, ocr, extra=extra); setv(s); tot += 1
            exact = any(f["where"] == (bi, k) and f["start"] == st for f in c["unclear"])
            any_new = exact or len(c["unclear"]) > len(base) or c["missing"]
            hit += exact; near += bool(any_new)
            if not any_new: quiet.append((kind, s[st:en], new[st:en]))
    return tot, hit, near, quiet
def swapped(src, ocr, boxes=()):
    """Swap one date, time or amount between neighbouring rows: both values are really on the page, only the place is wrong."""
    tot = hit = 0; quiet = []
    blocks, _ = to_blocks(src)
    for b in blocks:
        if b["t"] == "table": shape_table(b)
    flagged = lambda c: {(f["block"], f["row"]) for f in c["rows"]} | {(f["where"][0], f["where"][1][0]) for f in c["unclear"] if isinstance(f["where"][1], tuple) and f["where"][1][0] != "note"}      # rows the reader is warned about
    base = flagged(cross_check(blocks, ocr, boxes))
    for bi, b in enumerate(blocks):
        if b["t"] != "table": continue
        g = b["grid"]
        for ra, (a, z) in enumerate(zip(g, g[1:])):
            for x, y in zip(a, z):
                if x.get("repeat") or y.get("repeat") or x["text"] == y["text"]: continue
                vx, vy = ([v for v in values(c["text"]) if v[2] in ("date", "time", "amount")] for c in (x, y))
                if not vx or not vy or [v[3] for v in vx] == [v[3] for v in vy]: continue
                x["text"], y["text"] = y["text"], x["text"]; c = cross_check(blocks, ocr, boxes); x["text"], y["text"] = y["text"], x["text"]
                tot += 1; ok = bool(flagged(c) & {(bi, ra), (bi, ra + 1)} - base); hit += ok
                if not ok: quiet.append((x["text"], y["text"]))
    return tot, hit, quiet
def run(R, parse, verbose=True):
    T = {}; add = lambda k, v: T.__setitem__(k, T.get(k, 0) + v)
    for n in sorted(parse):
        ocr = [v for k, v in R["ocr"][n].items() if k.startswith("psm")]; bx = list(R.get("boxes", {}).get(n, {}).values()); r = convert(parse[n]["text"], ocr, boxes=bx); p = r["report"]
        s = score_page(n, r["html"]); i = injected(parse[n]["text"], ocr); w = swapped(parse[n]["text"], ocr, bx); add("swap", w[0]); add("swap_caught", w[1])
        for k in ("rows", "right", "wrong_marked", "right_marked", "heads", "heads_found", "tables", "tables_headed", "order_ok"): add(k, s[k])
        add("facts", s["facts"]); add("facts_found", s["facts"] - len(s["facts_lost"]))
        add("row_marks", len(p["rows"])); add("wrong_silent", len(s["wrong_silent"])); add("heads_extra", len(s["heads_extra"])); add("values", p["checked"]); add("values_marked", len(p["unclear"])); add("inj", i[0]); add("inj_exact", i[1]); add("inj_any", i[2]); add("missing_notes", len(p["missing"]))
        if verbose: print(n, "marked:", [f["text"] for f in p["unclear"]], "| rows:", [f["label"] for f in p["rows"]], "| missing:", p["missing"], "| hand:", p["handwriting"], "| silent:", s["wrong_silent"], "| lost facts:", s["facts_lost"], "| extra heads:", s["heads_extra"], "| quiet injections:", i[3][:4], "| quiet swaps:", w[2][:4])
    return T
if __name__ == "__main__":
    R = json.load(open(sys.argv[1], encoding="utf-8")); P = R["parse"]
    P = P[sys.argv[2]] if len(sys.argv) > 2 else P
    P = {n: x for n, x in P.items() if len(sys.argv) < 4 or n[0] in sys.argv[3]}
    print(json.dumps(run(R, P), indent=1))
