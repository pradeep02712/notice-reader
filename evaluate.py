"""python evaluate.py: recomputes our test results from the saved outputs of each tool. No GPU, no internet, one to two minutes.
python evaluate.py --misses also lists each miss. To read the pages again on your own GPU, see phase5/live.py."""
import os, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent; env = dict(os.environ, PYTHONUTF8="1"); bad = 0
for title, d, cmd in (("1. MAIN TEST: 40 new notices, code and key frozen first (Phase 4)", "phase4", ["report.py"]), ("2. The same 40 pages after two fixes. Pages already seen, so not a fair test", "phase5", ["after_fixes.py"]),
                      ("3. Mistakes put in on purpose: does the page mark them?", "phase5", ["planted.py"]), ("4. 12 fresh notices and the public PubTabNet benchmark (Phase 5)", "phase5", ["score_phase5.py"]), ("5. Did the warnings catch real mistakes in the PubTabNet tables?", "phase5", ["table_errors.py"]),
                      ("6. The README followed on a clean machine, five new documents and one Hindi page (Phase 6)", "phase6", ["score_phase6.py"])):
    print(f"\n{'=' * 100}\n{title}\n{'=' * 100}", flush=True); bad += subprocess.run([sys.executable, *cmd, *[a for a in sys.argv[1:] if a == "--misses" and cmd[0] in ("report.py", "score_phase5.py")]], cwd=R / d, env=env).returncode != 0
sys.exit(1 if bad else 0)
