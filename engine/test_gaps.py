import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gaps
if gaps.FREQ is None: print("skipped: pyspellchecker is not installed"); sys.exit(0)
page = "Education loans up to 7.50 Lakhs will be provided with a credit guarantee. Applicable for students enrolled in professional courses. Registrar"
box = "Collateral free and guarantor free education loans"
assert gaps.find_gaps(page, [page + "\n" + box] * 2) == ["collateral", "guarantor"]
assert gaps.find_gaps(page, [page, page + "\n" + box]) == ["collateral", "guarantor"]          # one reading is enough when it has two words
assert gaps.find_gaps(page, [page, page]) == []
assert gaps.find_gaps(page, [page + "\nRegistar Educaton"] * 2) == []                                # misread words are not missing words
assert gaps.find_gaps(page, [page + "\n( Ren Fares, aKa wer aid ww cared Wires )"] * 2) == []        # a Hindi line read as gibberish
assert gaps.find_gaps(page, [page + "\nPower To Empower"] * 2) == []
assert gaps.find_gaps(page, [page + "\nScanned with OKEN Scanner"] * 2) == []
assert gaps.find_gaps(page, []) == [] == gaps.find_gaps(page, ["", None])
names = "Members of the Board: Asha Rao, Vijay Menon, Kiran Das, Ravi Sen"; col = "Members of the Board\nAsha Rao - Member\nVijay Menon - Member\nKiran Das - Member\nRavi Sen - Member"
assert gaps.find_repeats(names, [col, col]) == ["member"] and gaps.find_gaps(names, [col, col]) == []          # a lost column; the other check cannot see it, because of "Members"
assert gaps.find_repeats(col, [col, col]) == [] == gaps.find_repeats(names, [col, names]) == gaps.find_repeats(names, [col]) == gaps.find_repeats(names, [])          # nothing lost, or only one reading saw it
R = pathlib.Path(__file__).resolve().parent.parent; hit = {}
for f, k in (("phase4/phase4_results.json", "ours"), ("phase5/phase5_results.json", "new")):
    for n, d in json.load(open(R / f, encoding="utf-8"))[k].items():
        g = gaps.find_gaps(re.sub("<[^>]*>", " ", d["html"]), d["raw"]["ocr"] + d["raw"].get("extra", []))
        if g: hit[n] = g
assert hit == {"t23": ["deputy", "secretary"]}, hit          # really left out: "Deputy Secretary" under the signature
print("gaps: all passed; on 52 pages seen before, only t23 is marked, rightly")
