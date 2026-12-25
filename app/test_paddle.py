"""PaddleOCR is optional: the app must work the same when it is missing, broken or slow. Run: python test_paddle.py [picture]
With NOTICE_PADDLE_PYTHON or app/paddle-env set up, a picture is also read with the real PaddleOCR."""
import os, pathlib, sys, tempfile, time
from PIL import Image
import reader
im = Image.new("RGB", (400, 400), "white"); real = os.environ.pop("NOTICE_PADDLE_PYTHON", None); here = reader.HERE
with tempfile.TemporaryDirectory() as t:
    reader.HERE = pathlib.Path(t)          # no paddle-env here
    p = reader.Paddle(); assert p.python() is None and p.text(im) is None and not p.off
    os.environ["NOTICE_PADDLE_PYTHON"] = sys.executable; w = reader.HERE / "ppocr_worker.py"
    w.write_text("import sys,json\nprint(json.dumps({'ready': True}), flush=True)\nfor l in sys.stdin: print(json.dumps({'text': 'Late Fee ₹ 2000'}), flush=True)"); p = reader.Paddle(); assert p.text(im) == "Late Fee ₹ 2000" == p.text(im); p.stop()
    for bad in ("raise SystemExit(1)", "print('not json', flush=True)", "print('{\"error\": \"no module\"}', flush=True)", "import sys\nprint('{\"ready\": true}', flush=True)\nfor l in sys.stdin: print('{\"error\": \"bad picture\"}', flush=True)"):
        w.write_text(bad); p = reader.Paddle(); assert p.text(im) is None and p.off and p.text(im) is None, bad
    for slow, kw in (("import time; time.sleep(30)", dict(load=1)), ("import time; print('{\"ready\": true}', flush=True); time.sleep(30)", dict(limit=1))):
        w.write_text(slow); p = reader.Paddle(); p.warm(); s = time.time(); assert p.text(im, **kw) is None and time.time() - s < 5 and p.p is None and p.off
    os.environ["NOTICE_PADDLE_PYTHON"] = "/no/such/python"; p = reader.Paddle(); assert p.text(im) is None and p.off
    os.environ.pop("NOTICE_PADDLE_PYTHON")
    # the GPU is full: PaddleOCR is closed and the same request is made once more; a second failure, or any other fault, is passed on
    os.environ["NOTICE_PADDLE_PYTHON"] = sys.executable; w.write_text("import sys,json\nprint(json.dumps({'ready': True}), flush=True)\nfor l in sys.stdin: print(json.dumps({'text': 'ok'}), flush=True)")
    import types; keep = reader.PADDLE; reader.PADDLE = reader.Paddle(); freed = []
    class Fake(reader.Patram):
        def __init__(s, faults): s.faults, s.torch = list(faults), types.SimpleNamespace(cuda=types.SimpleNamespace(empty_cache=lambda: freed.append(1)))
        def _once(s, *a):
            if s.faults: raise RuntimeError(s.faults.pop(0))
            return "read", False
    full = "CUDA out of memory. Tried to allocate 44.00 MiB"; assert reader.PADDLE.text(im) == "ok"; old = reader.PADDLE.p
    assert Fake([full])._run(im, "", 1) == ("read", False) and freed == [1, 1] and old.poll() is not None and reader.PADDLE.p is None and not reader.PADDLE.off
    assert reader.PADDLE.text(im) == "ok" and reader.PADDLE.p is not old          # it starts again for the next page
    for faults in ([full, full], ["another fault"]):
        try: Fake(faults)._run(im, "", 1); raise SystemExit("the fault was hidden")
        except RuntimeError: pass
    # PaddleOCR itself finds the GPU full: it is left out on that page only, and for good after the fourth time
    w.write_text("import sys,json\nprint(json.dumps({'ready': True}), flush=True)\nfor l in sys.stdin: print(json.dumps({'error': 'MemoryError: ResourceExhaustedError'}), flush=True)"); reader.PADDLE.stop(); p = reader.PADDLE = reader.Paddle()
    for k in range(4): assert p.text(im) is None and p.off == (k == 3) and p.p is None
    reader.PADDLE.stop(); reader.PADDLE = keep; os.environ.pop("NOTICE_PADDLE_PYTHON")
print("PADDLE FALLBACK PASSED"); reader.HERE = here
if real: os.environ["NOTICE_PADDLE_PYTHON"] = real
p = reader.Paddle()
if len(sys.argv) > 1 and p.python():
    for f in sys.argv[1:]:
        s = time.time(); x = p.text(reader.open_pages(open(f, "rb").read())[0], limit=600); assert x, "the real PaddleOCR gave nothing"; print(os.path.basename(f), len(x), "characters", round(time.time() - s, 1), "s |", x[:150].replace("\n", " / "))
    print("REAL PADDLEOCR PASSED"); p.stop()
