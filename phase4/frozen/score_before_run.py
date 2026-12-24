"""Phase 4 scoring. The same rules for every tool, written before any tool had read the pages.

A fact counts when it appears with every letter and digit right. Spaces, punctuation, capitals and 'th' after a day do not matter.
A row counts when all its cells stay together: in the same table row (merged cells and section headings are carried down for every tool),
or, for plain text, in one stretch that holds no other row, with the right day and time as the last ones read before it.
A title counts when it is marked as a heading. Pages without a title of their own are not scored for this."""
import json, re, sys, html as H
from bs4 import BeautifulSoup
from key import K
low = lambda s: re.sub(r"(\d)\s*(?:st|nd|rd|th)(?![a-z])", r"\1", H.unescape(s).lower())
chars = lambda s: re.findall(r"[a-z0-9]", low(s))
def pat(s):
    c = chars(s); return (r"(?<![0-9])" if c[0].isdigit() else r"(?<![a-z])" if len(c) < 4 else "") + r"[^a-z0-9]*".join(c) + (r"(?![0-9])" if c[-1].isdigit() else r"(?![a-z])" if len(c) < 4 else "")
has = lambda s, text: re.search(pat(s), text) is not None
UNCLEAR = re.compile(r"\((?:unclear, second reading says [^()]*|unclear, please confirm)\)")
def soup_of(htm):
    s = BeautifulSoup(htm, "html.parser")
    for t in s(["style", "script", "head", "title"]): t.decompose()
    for t in s.select("section.check, #check, nav"): t.decompose()                       # our 'Reading check' box repeats values and must not earn points
    for t in s(["sup", "sub", "b", "strong", "i", "em", "u", "mark", "span", "a", "font"]): t.unwrap()
    s.smooth(); return s
def text_of(s):
    for t in s(["br"]): t.replace_with("\n")
    return low(UNCLEAR.sub("", s.get_text("\n")))
def grid_rows(s):
    """Every table row as text, with rowspans, colspans and one-cell section rows carried down."""
    out = []
    for tab in s.find_all("table"):
        sec, carry = "", {}
        for tr in tab.find_all("tr"):
            if tr.find_parent("table") is not tab: continue
            cells, col, row = tr.find_all(["td", "th"], recursive=False), 0, []
            for c in cells + [None]:
                while col in carry and carry[col][0] > 0: row.append(carry[col][1]); carry[col][0] -= 1; col += 1
                if c is None: break
                num = lambda k: int(re.sub(r"\D", "", str(c.get(k, 1))) or 1); t = UNCLEAR.sub("", c.get_text(" ")); rs, cs = num("rowspan"), num("colspan")
                for j in range(cs):
                    if rs > 1: carry[col + j] = [rs - 1, t]
                row.append(t); col += cs
            for k in sorted(carry):
                if k >= col and carry[k][0] > 0: row.append(carry[k][1]); carry[k][0] -= 1
            full = [t for t in row if t.strip()]
            if len(full) == 1 and len(cells) and len(set(full)) == 1: sec = full[0]
            elif len(set(full)) == 1 and len(full) > 1: sec = full[0]                    # the same text repeated over all columns is a merged section row
            out.append(low(" | ".join(([sec] if sec not in row else []) + row)))
    return out
KIND = {"day": r"(?:mon|tues|wednes|thurs|fri|satur|sun)day[^a-z0-9]*\d{1,2}[^a-z0-9]*[a-z]+[^a-z0-9]*\d{4}", "time": r"\d{1,2}[^a-z0-9]*\d\d[^a-z0-9]*[ap]m[^a-z0-9]*\d{1,2}[^a-z0-9]*\d\d[^a-z0-9]*[ap]m"}
own_cells = lambda row: [c for c in row if isinstance(c, str)]
def anchor(row):
    """What identifies a row in plain text: its first cell, or its first two when the first is only a serial number."""
    o = own_cells(row)
    return o[0] if len(chars(o[0])) >= 3 else o[0] + " " + o[1] if len(o) > 1 and o[1].isdigit() else max(o, key=len)
def row_in_text(row, text, others):
    """Plain text: every word of the row must lie between its own first cell and the next row's (one line before is allowed, for names
    printed on two lines). The words may be in any order, because OCR reads tables line by line. This is generous to plain OCR."""
    size = sum(map(len, own_cells(row))) * 1.6 + 60; L = lambda k: text.rfind("\n", 0, k) + 1
    stops = [L(m.start()) for o in others for m in re.finditer(pat(o), text)]
    for m in re.finditer(pat(anchor(row)), text):
        a = L(m.start()); b = min([x for x in stops if x > a] + [len(text), int(a + size + 200)]); up = L(a - 1) if a else 0
        if a and not any(up <= x < a for x in stops): a = up
        if len(text[a:b].strip()) > size + 200 or not all(has(w, text[a:b]) for c in own_cells(row) for w in c.split() if chars(w)): continue
        end = text.find("\n", m.end()); end = len(text) if end < 0 else end
        if all((lambda z: z and has(v, z[-1]))([x.group() for x in re.finditer(KIND[k], text[:end])]) for k, v in (c for c in row if not isinstance(c, str))): return True
    return False
def score(n, out, kind):
    k = K[n]; s = soup_of(out) if kind == "html" else None; text = text_of(s) if s else low(out)
    tab = grid_rows(soup_of(out)) if s else []; flat = [[c if isinstance(c, str) else c[1] for c in r] for r in k["rows"]]
    main = [anchor(r) for r in k["rows"]]
    if s:
        for t in s.find_all("table"): t.decompose()
    loose = text_of(s) if s else text          # for tools that write HTML, only text outside tables is judged as plain text
    lost = [f for f in k["facts"] if not has(f, text)]
    bad = [f for r, f in zip(k["rows"], flat) if not (any(all(has(c, t) for c in f) for t in tab) or row_in_text(r, loose, [m for i, m in enumerate(main) if k["rows"][i] is not r]))]
    r = {"facts": len(k["facts"]), "facts_right": len(k["facts"]) - len(lost), "rows": len(flat), "rows_right": len(flat) - len(bad), "lost": lost, "bad": bad}
    if k["title"]:
        hs = [low(h.get_text(" ")) for h in (soup_of(out).find_all(re.compile("^h[1-6]$")) if s else [])]; r["title"] = 1; r["title_right"] = int(any(has(k["title"], h) for h in hs)); r["title_text"] = int(has(k["title"], text))
    return r
def total(outs, kind, pages=None):
    T = {}; D = {}
    for n in pages or K:
        D[n] = score(n, outs.get(n) or "", kind)
        for a, v in D[n].items():
            if isinstance(v, int): T[a] = T.get(a, 0) + v
    return T, D
