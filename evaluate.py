"""python evaluate.py: recomputes our test results from the saved outputs of each tool. No GPU, no internet, one to two minutes.
python evaluate.py --misses also lists each miss. To read the pages again on your own GPU, see phase5/live.py."""
import os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent; env = dict(os.environ, PYTHONUTF8="1"); more = "--misses" in sys.argv[1:]
PARTS = (("1. FINAL TEST: 30 new notices from 15 issuers, code and key locked first (Phase 7)", "phase7", ["score_test.py"]),
         ("2. The same 30 pages after two repairs. Pages already seen, so not a test score", "phase7", ["score_recheck.py"]),
         ("3. The earlier test: 40 new notices, code and key frozen first (Phase 4)", "phase4", ["report.py"]), ("4. The same 40 pages after two fixes. Pages already seen, so not a fair test", "phase5", ["after_fixes.py"]),
         ("5. The fair baseline: Patram 1.5 alone on the 40 notices, asked plainly (Phase 7)", "phase7", ["score_baseline.py"]),
         ("6. Mistakes put in on purpose: does the page mark them?", "phase5", ["planted.py"]), ("7. 12 fresh notices and the public PubTabNet benchmark (Phase 5)", "phase5", ["score_phase5.py"]),
         ("8. Did the warnings catch real mistakes in the PubTabNet tables?", "phase5", ["table_errors.py"]), ("9. The README followed on a clean machine, five new documents and one Hindi page (Phase 6)", "phase6", ["score_phase6.py"]))
ARG = {"score_test.py": ["misses"], "report.py": ["--misses"], "score_phase5.py": ["--misses"]}
def run(p): return subprocess.run([sys.executable, *p[2], *(ARG.get(p[2][0], []) if more else [])], cwd=R / p[1], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
bad = 0
with ThreadPoolExecutor(3) as ex:          # the parts do not depend on each other
    for p, r in zip(PARTS, ex.map(run, PARTS)): print(f"\n{'=' * 100}\n{p[0]}\n{'=' * 100}\n{r.stdout}", flush=True); bad += r.returncode != 0
print("All parts ran." if not bad else f"{bad} PART(S) FAILED"); sys.exit(1 if bad else 0)
