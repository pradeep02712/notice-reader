"""A box that Patram leaves out is asked for alone. A stand-in plays Patram. Run: python test_gaps_app.py"""
import re, sys
from PIL import Image
import reader
if reader.engine.gaps.FREQ is None: print("skipped: pyspellchecker is not installed"); sys.exit(0)
page = "<h1>Education Loan Scheme</h1><p>Loans up to 7.50 Lakhs will be provided with a credit guarantee for students enrolled in professional courses.</p>"
box = "Collateral free and guarantor free education loans, apply before 12.03.2027"; full = re.sub("<[^>]*>", "\n", page) + "\n" + box
im = Image.new("RGB", (600, 800), "white")
def run(reply, readings=(full, full)):
    asked = []
    class Fake(reader.Patram):
        def __init__(s): pass
        def read(s, im, careful=False): return page, False
        def part(s, im, near): asked.append(near); return reply
    reader.ocr = lambda im: (list(readings), [], []); return reader.read_document([im], Fake()), asked
d, asked = run(box); r = d["pages"][0]["report"]; assert asked == [["collateral"]] and r["gaps"] == [] and r["added"] and "guarantor free" in d["html"] and 'id="added"' in d["html"] and 'href="#added"' in d["html"]
s = next(iter(d["saved"].values())); assert "Collateral" in s["added"]
d, asked = run("Not on this page."); r = d["pages"][0]["report"]; assert len(asked) == 3 and r["gaps"][:2] == ["collateral", "guarantor"] and not r["added"] and "This printed line may be missing here" in d["html"] and "Not on this page" not in d["html"]
d, _ = run("Not on this page.", (page, full)); assert "Some printed text is missing here" in d["html"]          # seen by one reading only: the words are named
d, asked = run("Loans up to 7.50 Lakhs will be provided with a credit guarantee for students"); assert not d["pages"][0]["report"]["added"]          # text we already have is not repeated
d, _ = run(box.replace("12.03.2027", "13.03.2027")); assert "unclear" in d["html"]          # the added text is double-checked like the rest
# a lost column: the page is read once more the slower way, and that reading is kept only when it has the column
names = ("Asha Rao", "Vijay Menon", "Kiran Das", "Ravi Sen"); head = "<h1>Board of Studies</h1><p>The Board has the following members from today.</p>"
lost = head + "<ol>" + "".join(f"<li>{n}</li>" for n in names) + "</ol>"; whole = head + "<table>" + "".join(f"<tr><td>{n}</td><td>Member</td></tr>" for n in names) + "</table>"; seen = "Board of Studies\nThe Board has the following members from today.\n" + "\n".join(f"{n} - Member" for n in names)
def column(second_way):
    asked = []
    class Fake(reader.Patram):
        def __init__(s): pass
        def read(s, im, careful=False): asked.append(careful); return (second_way if careful else lost), False
        def part(s, im, near): return "Not on this page."
    reader.ocr = lambda im: ([seen, seen], [], []); return reader.read_document([im], Fake()), asked
d, asked = column(whole); assert asked == [False, True] and d["html"].count(">Member<") == 4 and "may be missing here" not in d["html"] and d["pages"][0]["report"]["repeats"] == []
d, asked = column(lost); assert asked == [False, True] and "A column or a repeated entry may be missing here" in d["html"] and "Some text may be missing" in d["html"]
# most of a page is lost and the second way does not help: a slightly smaller picture is tried, and kept only if it is more complete
many = head + "".join(f"<p>Send the {w} papers to office number {i}40{i} before {i + 10}.03.2027.</p>" for i, w in enumerate(("signed", "printed", "stamped", "copied", "sealed", "original", "attested"), 1)); flat = re.sub("<[^>]*>", "\n", many)
def smaller(third, tops=("", "")):
    asked = []
    class Fake(reader.Patram):
        def __init__(s): pass
        def read(s, im, careful=False): asked.append((im.size, careful)); return (tops[0] if im.size[1] < 700 and asked[-2][0] == (540, 720) else tops[1] if im.size[1] < 700 else third if im.size[0] < 600 else head), False
        def part(s, im, near): return "Not on this page."
    reader.ocr = lambda im: ([flat, flat], [], []); return reader.read_document([im], Fake()), asked
d, asked = smaller(many); assert asked == [((600, 800), False), ((600, 800), True), ((540, 720), False)] and "attested" in d["html"] and "may be missing" not in d["html"], asked
d, asked = smaller("<p>Office</p>"); assert len(asked) == 5 and "Board of Studies" in d["html"] and "may be missing" in d["html"], asked
i = many.index("<p>Send the copied"); d, asked = smaller("<p>Office</p>", ("```html\n<title>Top</title>" + many[:i] + "```", "```html\n<body>" + many[i:] + "</body>```")); (w1, h1), (w2, h2) = asked[3][0], asked[4][0]; assert w1 == w2 == 600 and h1 + h2 == 800 and "attested" in d["html"] and "signed" in d["html"] and "```" not in d["html"] and "may be missing" not in d["html"]          # the third way fails too: two halves
d, asked = run(box); assert "guarantor free" in d["html"]          # a page that is nearly complete is not read again
print("GAPS IN THE APP PASSED")
