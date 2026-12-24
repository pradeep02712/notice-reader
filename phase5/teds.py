"""TEDS, the table score of the PubTabNet paper (Zhong et al. 2019): 1 - tree edit distance / size of the larger tree. 1 is a perfect table.
Our own short version with the apted package. For every tool alike: th counts as td, thead/tbody and bold/italic are ignored, spaces are squeezed.
strict = merged cells must have the same colspan/rowspan. repeated = both tables are first written out with merged cells repeated in every
place they cover, because our pages do that on purpose for screen readers."""
import re
from apted import APTED, Config
from bs4 import BeautifulSoup
MARK = re.compile(r"\s*\((?:unclear, second reading says [^()]*|unclear, please confirm)\)")
class N:
    def __init__(s, tag, text="", cs=1, rs=1, kids=()): s.tag, s.text, s.cs, s.rs, s.children = tag, text, cs, rs, list(kids)
def lev(a, b):
    if len(a) < len(b): a, b = b, a
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j] + 1, c[-1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1]
class Cost(Config):
    def __init__(s, text): s.t = text
    def rename(s, a, b):
        if a.tag != b.tag or a.cs != b.cs or a.rs != b.rs: return 1.0
        return lev(a.text, b.text) / max(len(a.text), len(b.text)) if s.t and a.tag == "td" and (a.text or b.text) else 0.0
def rows(htm):
    """All rows of all tables in the page, so that a table cut in two is not lost."""
    s = BeautifulSoup(htm or "", "html.parser"); out = []; num = lambda c, k: max(1, int(re.sub(r"\D", "", str(c.get(k, 1))) or 1))
    for t in s.find_all("table"):
        if t.caption: out.append([("td", re.sub(r"\s+", " ", MARK.sub("", t.caption.get_text())).strip(), 0, 1)])          # our title row, moved into the caption
        for tr in t.find_all("tr"): out.append([("td", re.sub(r"\s+", " ", MARK.sub("", c.get_text())).strip(), num(c, "colspan"), num(c, "rowspan")) for c in tr.find_all(["td", "th"], recursive=False)])
    w = max([sum(c[2] for c in r) for r in out] + [1]); return [[(a, b, cs or w, rs) for a, b, cs, rs in r] for r in out if r]
def spread(rs):
    out, carry = [], {}
    for r, row in enumerate(rs):
        line, c = [], 0
        for _, t, cs, n in row:
            while (r, c) in carry: line.append(carry.pop((r, c))); c += 1
            for k in range(cs):
                line.append(t); c += 1
                for q in range(1, n):
                    if r + q < len(rs): carry[r + q, c - 1] = t
        while (r, c) in carry: line.append(carry.pop((r, c))); c += 1
        out.append([("td", t, 1, 1) for t in line])
    return [r for r in out if any(x[1] for x in r)]          # empty spacer rows carry nothing for a listener
def tree(rs): return N("table", kids=[N("tr", kids=[N(*c) for c in r]) for r in rs])
def teds(pred, true, repeated=False, text=True):
    p, t = rows(pred), rows(true)
    if repeated: p, t = spread(p), spread(t)
    if not p or not t: return 0.0
    size = lambda x: 1 + sum(1 + len(r) for r in x)
    return max(0.0, 1 - APTED(tree(p), tree(t), Cost(text)).compute_edit_distance() / max(size(p), size(t)))
if __name__ == "__main__":
    T = "<table><tr><td rowspan=2>a</td><td>1</td></tr><tr><td>2</td></tr></table>"
    assert teds(T, T) == 1 == teds(T, T, True) and teds("", T) == 0
    assert teds("<table><tr><th>a</th><td>1</td></tr><tr><td>a</td><td>2</td></tr></table>", T, True) == 1 and teds("<table><tr><th>a</th><td>1</td></tr><tr><td>a</td><td>2</td></tr></table>", T) < 1
    assert abs(teds("<table><tr><td>ab</td></tr></table>", "<table><tr><td>ac</td></tr></table>") - (1 - .5 / 3)) < 1e-9; print("TEDS OK")
