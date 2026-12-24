"""python table_errors.py [--list]: PubTabNet again, cell by cell: how many cells with a number did our page get wrong, and did it warn?
Written after we saw the scores, to understand them; it was not planned before the run. Only tables whose grid has the same size as the answer
(merged cells repeated) are counted, because otherwise the cells cannot be paired. No GPU, a few seconds."""
import json, pathlib, re, sys, unicodedata
from bs4 import BeautifulSoup
import teds as T
D = json.loads((pathlib.Path(__file__).resolve().parent / "phase5_results.json").read_text(encoding="utf-8"))["bench"]
FLAG = "\u2691"
def grid(h, flag=False):
    s = BeautifulSoup(h, "html.parser")
    if flag: [m.insert_after(FLAG) for m in s.find_all("mark")]
    return [[c[1] for c in r] for r in T.spread(T.rows(str(s)))]
same = lambda t: re.sub(r"[\s*†‡§]", "", unicodedata.normalize("NFKC", t.replace(FLAG, ""))).replace("−", "-").replace("–", "-").replace("—", "-").replace("·", ".").lower()
nums = lambda t: re.findall(r"\d+", t.replace(FLAG, ""))
use = cells = false = 0; show = []; KIND = {"digits": "both have a number, digits differ", "place": "number missing, extra or in another cell"}; count = {k: [0, 0] for k in KIND}
for n, d in D.items():
    if "html" not in d: continue
    a, b = grid(d["html"], True), grid(d["truth"])
    if [len(r) for r in a] != [len(r) for r in b]: continue
    use += 1
    for x, y in ((x, y) for p, q in zip(a, b) for x, y in zip(p, q)):
        if not nums(x) and not nums(y): continue
        cells += 1; w = nums(same(x)) != nums(same(y)); f = FLAG in x; false += f and not w
        k = "digits" if nums(x) and nums(y) else "place"; count[k][0] += w; count[k][1] += w and f
        if w: show.append((n, k, "warned" if f else "SILENT", x[:60], y[:60]))
print(f"{use} of {len(D)} tables can be paired; {cells} cells with a number; warnings on right cells: {false}")
for k, (w, f) in count.items(): print(f"  {KIND[k]}: {w} cells ({100 * w / cells:.1f}%), {f} with a warning, {w - f} silent")
if "--list" in sys.argv: [print("  ", *s, sep=" | ") for s in show]
