"""Offline rehearsal of the Phase 5 GPU cell, the live run and the scorer with a stand-in for Patram. Run: python test_phase5.py"""
import json, pathlib, sys, tempfile, types
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "app"), str(R / "engine"), str(R / "phase4")]
import reader, live
from PIL import Image
O = json.loads((R / "phase4/phase4_results.json").read_text(encoding="utf-8"))["ours"]; t = pathlib.Path(tempfile.mkdtemp()); F = []
class Fake(reader.Patram):
    n = 0
    def __init__(s): pass
    def read(s, im, careful=False): r = O[F[Fake.n // 1 % 3].stem]["raw"]; s.last = r; Fake.n += 1; return r["html"], False
for n in ("t08", "t13", "t23"): F.append(t / f"{n}.jpg"); Image.new("RGB", (400, 500 + len(F)), "white").save(F[-1])
M = Fake(); reader.ocr = lambda im: (M.last["ocr"], M.last["boxes"], M.last["extra"]); D = live.run(F, M, t / "live.json"); assert set(D) == {"t08", "t13", "t23"}
live.show(D, "phase4"); assert "Late Fee" in D["t13"]["html"] and "may be wrong for this row" in D["t13"]["html"]
print("PHASE 5 REHEARSAL PASSED")
