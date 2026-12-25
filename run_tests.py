"""python run_tests.py: runs every test that needs no GPU, side by side, in about a minute. Needs `python fetch_pages.py` and requirements-dev.txt first.
NOTICE_AXE=path/to/axe.min.js also runs the automatic accessibility check on the app and on the 40 pages."""
import os, pathlib, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parent; env = dict(os.environ, PYTHONUTF8="1"); axe = os.environ.get("NOTICE_AXE")
T = ["engine/test_engine.py", "engine/test_place.py", "engine/test_gaps.py", "engine/test_meaning.py", "app/test_file_text.py", "app/test_samples.py", "app/test_rescue.py", "app/test_gaps_app.py", "app/test_paddle.py", "app/test_app.py" + (f" {axe}" if axe else ""), "phase4/test_score.py", "phase5/teds.py", "phase5/test_phase5.py"] + ([f"phase4/check_axe.py {axe}"] if axe else [])
def start(t): f, *a = t.split(" ", 1); p = R / f; return subprocess.Popen([sys.executable, p.name, *a], cwd=p.parent, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
t0 = time.time(); P = [(t, start(t)) for t in T]; bad = 0
for t, p in P: o = p.communicate()[0].strip(); bad += p.returncode != 0; print("PASS" if p.returncode == 0 else "FAIL", t.split(" ")[0], "|", o.split("\n")[-1][:150] if p.returncode == 0 else o)
print(f"{len(T) - bad} of {len(T)} passed in {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
