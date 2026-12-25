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
print("MEANING CHECKS PASSED")
