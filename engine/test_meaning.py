"""A lost "not" and an invented sentence are marked, never repaired. Run: python test_meaning.py"""
import re, engine, meaning
scan = "Admission Notice 2026\nStudents with arrears are not eligible for the scholarship this year. The form must reach the office before 12.03.2027 without late fee. No request will be accepted after that date.\nStudents of the first year are eligible for the scholarship this year.\nRef. No. 45/2026"
page = lambda s: "<h1>Admission Notice 2026</h1>" + "".join(f"<p>{l}</p>" for l in s.split("\n")[1:])
def run(s, rd=(scan, scan), **k): r = engine.convert(page(s), rd, **k); return r["report"]["meaning"], r["html"]
assert run(scan)[0] == []
m, h = run(scan.replace("are not eligible", "are eligible")); assert m[0]["other"] == "are not eligible" and "are eligible (unclear, second reading says are not eligible)</mark>" in h and "This changes the meaning" in h and "Please confirm these" in h
m, _ = run(scan.replace("form must", "form must not")); assert [x["other"] for x in m] == ["must reach"], m
assert run(scan.replace("not eligible", "now eligible"))[0][0]["other"] == "are not eligible for" or run(scan.replace("not eligible", "now eligible"))[0]
assert run(scan.replace("are not eligible", "are eligible"), (scan,))[0] == []          # one reading alone proves nothing
new = " Every applicant will also receive a laptop computer from the district collector."
m, h = run(scan.replace("late fee.", "late fee." + new)); assert len(m) == 1 and m[0]["short"].startswith("Every applicant") and "did not see this sentence" in h
assert run(scan + new, ("~ Rar 4 ow", "xx yy"))[0] == []          # a scan OCR cannot read proves nothing
ids = re.findall(r'id="([^"]+)"', h); assert len(ids) == len(set(ids)) and all(a in ids for a in re.findall(r'href="#([^"]+)"', h))
assert "holds real text" in run(scan, file_text=True)[1] and "holds real text" not in run(scan)[1]
# another word than the printed one
m, h = run(scan.replace("form must reach", "form may reach")); assert [x["other"] for x in m] == ["form must reach"] and "This changes the meaning" in h
assert run(scan.replace("first year", "final year"), (scan, scan.replace("first year", "final year")))[0] == []          # one reading agrees with us
assert run(scan.replace("scholarship", "schalarship"))[0] == [] and run(scan, (scan.replace("office", "offlce"),) * 2)[0] == []          # letters that OCR or Patram made up are not another word
# a weekday that does not fit its date
day = "<p>The exam is on Monday, 15.03.2027 in the hall.</p><table><tr><th>Day</th><th>Paper</th></tr><tr><td>TUESDAY 16th MARCH, 2027</td><td>II</td></tr></table>"
r = engine.convert(day, ()); assert r["report"]["meaning"] == []
said = "The exam is on Monday, 15.03.2027 in the hall. TUESDAY 16th MARCH, 2027 II"; r = engine.convert(day.replace("Monday", "Friday"), (said,)); assert [x["day"] for x in r["report"]["meaning"]] == ["Monday"] and "This date is a Monday" in r["html"]
assert [v[2:] for v in engine.values("Friday, April 02, 2027 and 5 April 2027, May 2027")] == [("date", (2, 4, 2027)), ("date", (5, 4, 2027)), ("number", "2027")]          # both ways of writing a date
# words crossed out by hand: Patram marks them with <del>, and the page must say so
r = engine.convert("<h2>Notice of <s>May</s> June</h2><p>The test is held at <del>1) Warangal and 2) Hyderabad on 12.03.2027.</del> The fee is Rs.150/-</p><ul><li><strike>Old rule</strike></li></ul>", ()); h = r["html"]
assert r["report"]["crossed"] == ["May", "1) Warangal and 2) Hyderabad on 12.03.2027.", "Old rule"] and "at [crossed out by hand on the scan: 1) Warangal" in h and "looks crossed out by hand" in h and "<title>Notice of May June</title>" in h and not re.search("[\ue000\ue001]", h)
ids = re.findall(r'id="([^"]+)"', h); assert len(ids) == len(set(ids)) and all(a in ids for a in re.findall(r'href="#([^"]+)"', h))
print("MEANING CHECKS PASSED")
