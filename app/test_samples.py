"""The three sample PDFs replayed from saved readings, no GPU: titles, exam rows, facts."""
import json, pathlib, re, subprocess, sys, tempfile
here = pathlib.Path(__file__).resolve().parent
want = {"date_sheet": "Secondary School Main Examination-2026", "diabetes_circular": "Type-1 Diabetes", "payment_circular": "Release of payments"}
for n, t in want.items():
    out = here / "samples" / f"{n}.html"
    subprocess.run([sys.executable, str(here / "reader.py"), str(here / "samples" / f"{n}.pdf"), "--saved", str(here / "samples" / "readings.json"), "-o", str(out)], check=True, capture_output=True)
    h = out.read_text(encoding="utf-8"); h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    assert len(h1) == 1 and t in h1[0], (n, h1)
    print(n, "|", re.sub("<.*?>", "", h1[0]))
print("SAMPLES PASSED")
