"""A scanned PDF or photo -> one accessible page.

    python reader.py notice.pdf -o notice.html            (needs a GPU and access to Patram 1.5)
    python reader.py notice.pdf --saved readings.json     (replays saved Patram readings, no GPU)
"""
import argparse, atexit, hashlib, io, json, os, pathlib, queue, re, subprocess, sys, tempfile, threading, time
from PIL import Image, ImageOps
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "engine")]
import engine

REPO, REV = "bharatgenai/Patram1.5-7B", "02bef1fe7f87ee19288aacca852a7314567e3d96"
PROMPT = "Convert this page to plain HTML. Use only h1, h2, p, ol, ul, li, table, tr, th and td. No CSS, no attributes except rowspan and colspan, no images. Copy all text exactly as printed."
PREFILL = "<body>\n"
DPI, MAX_PAGES, MAX_BYTES, MAX_TOKENS = 200, 20, 20 * 1024 * 1024, 3000
class BadFile(ValueError): "Shown to the user as it is, so the text must say what to do next."

def open_pages(data):
    """File bytes -> list of page images, all prepared the same way as in our tests (200 dpi, RGB)."""
    if not data: raise BadFile("This file is empty. Choose another file.")
    if len(data) > MAX_BYTES: raise BadFile(f"This file is larger than {MAX_BYTES // 2**20} MB. Choose a smaller file.")
    if data[:1024].lstrip()[:4] == b"%PDF":
        import pypdfium2 as pdfium
        try: doc = pdfium.PdfDocument(data)
        except pdfium.PdfiumError as e:
            raise BadFile("This PDF is locked with a password. Remove the password and try again." if "assword" in str(e) else "This PDF is damaged and cannot be opened. Download it again and retry.") from e
        try:
            n = len(doc)
            if n == 0: raise BadFile("This PDF has no pages. Choose another file.")
            if n > MAX_PAGES: raise BadFile(f"This PDF has {n} pages. The limit is {MAX_PAGES}. Split it and upload the part you need.")
            out = []
            for i in range(n):
                w, h = doc[i].get_size(); out.append(doc[i].render(scale=min(DPI / 72, 4000 / max(w, h, 1))).to_pil().convert("RGB"))
            return out
        finally: doc.close()
    try:
        im = Image.open(io.BytesIO(data))
        if im.format not in ("JPEG", "PNG", "WEBP", "TIFF"): raise BadFile("This kind of file is not supported. Choose a PDF, JPG or PNG file.")
        if im.width * im.height > 80_000_000: raise BadFile("This picture is too large. Choose one below 80 megapixels.")
        im = ImageOps.exif_transpose(im).convert("RGB")
    except BadFile: raise
    except Exception as e: raise BadFile("This file could not be opened. Choose a PDF, JPG or PNG file.") from e
    if min(im.size) < 300: raise BadFile("This picture is too small to read. Scan it again at a higher quality.")
    im.thumbnail((2400, 2400)); return [im]
page_key = lambda im: hashlib.sha256(f"{im.size}".encode() + im.tobytes()).hexdigest()[:24]

# ---------------------------------------------------------------- second reading
def clean(im, run=70):
    """The page without coloured backgrounds and table lines, which often stop OCR. Coloured ink can vanish here, so this
    picture is only used to confirm values, never to raise an alarm."""
    import numpy as np
    g = np.asarray(im).max(axis=2); dark = g < 140
    def lines(d):          # every dark run of at least `run` pixels along the rows
        c = np.cumsum(np.pad(d, ((0, 0), (1, 0))), axis=1, dtype=np.int32); full = (c[:, run:] - c[:, :-run]) == run          # window starting at x is all dark
        m = np.zeros((d.shape[0], d.shape[1] + 1), np.int32); m[:, :full.shape[1]] += full; m[:, run:run + full.shape[1]] -= full; return np.cumsum(m, axis=1)[:, :-1] > 0
    if min(dark.shape) > run:
        ln = lines(dark) | lines(dark.T).T; g = np.where(ln, 255, g)
    return Image.fromarray(np.where(g > 170, 255, g).astype("uint8"))
class Paddle:
    """PaddleOCR, one more checker that may confirm a value but never raises an alarm. It needs its own Python (see README), named in
    NOTICE_PADDLE_PYTHON or kept in app/paddle-env. When it is missing or fails, the app carries on without it."""
    def __init__(self): self.p, self.off, self.lock = None, False, threading.Lock()
    def python(self):
        own = [HERE / "paddle-env" / x for x in ("bin/python", "Scripts/python.exe")]; e = os.environ.get("NOTICE_PADDLE_PYTHON")
        return e if e else next((str(x) for x in own if x.exists()), None)
    def _start(self):
        self.p = subprocess.Popen([self.python(), str(HERE / "ppocr_worker.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.q = queue.Queue(); p, q = self.p, self.q
        def pump():
            for l in p.stdout: q.put(l)
            q.put("")
        threading.Thread(target=pump, daemon=True).start(); atexit.register(self.stop); self.ready = False
    def stop(self):
        if self.p and self.p.poll() is None: self.p.kill()
        self.p = None
    def warm(self):
        """Starts loading, without waiting for it."""
        if self.p or self.off or not self.python(): return
        try: self._start()
        except OSError as e: print(f"PaddleOCR is not used: {e}", file=sys.stderr); self.off = True
    def _get(self, limit):
        try: a = json.loads(self.q.get(timeout=limit) or '{"error": "it stopped"}')
        except queue.Empty: raise RuntimeError(f"no answer in {limit} seconds") from None
        if "error" in a: raise RuntimeError(a["error"])
        return a
    def text(self, im, limit=60, load=300):
        """The page as lines of text, or None. A checker that is too slow is dropped, so that it never holds up the reader."""
        if self.off or not self.python(): return None
        with self.lock:
            f = None
            try:
                if not self.p: self._start()
                if not self.ready: self._get(load); self.ready = True
                fd, f = tempfile.mkstemp(suffix=".png"); os.close(fd); im.save(f)
                self.p.stdin.write(json.dumps(f) + "\n"); self.p.stdin.flush(); return self._get(limit)["text"]
            except Exception as e:
                print(f"PaddleOCR is not used: {type(e).__name__}: {e}", file=sys.stderr); self.stop(); self.off = True; return None
            finally:
                if f: pathlib.Path(f).unlink(missing_ok=True)
PADDLE = Paddle()
def pytext(im):
    import pytesseract; return pytesseract.image_to_string(im, config="--psm 6")
def ocr(im):
    """Tesseract readings with word positions: (two readings, their boxes, the readings that may only confirm: the cleaned-up picture and PaddleOCR). All empty when Tesseract is not installed; the page then says nothing was double-checked."""
    try: import pytesseract; pytesseract.get_tesseract_version()
    except Exception: return [], [], []
    text, boxes = [], []
    for psm in (3, 6):
        text.append(pytesseract.image_to_string(im, config=f"--psm {psm}"))
        d = pytesseract.image_to_data(im, config=f"--psm {psm}", output_type=pytesseract.Output.DICT)
        boxes.append([[t, d["left"][i], d["top"][i], d["width"][i], d["height"][i]] for i, t in enumerate(d["text"]) if t.strip()])
    more = PADDLE.text(im); return text, boxes, [pytext(clean(im))] + ([more] if more else [])

# ---------------------------------------------------------------- Patram
class Patram:
    name = "Patram 1.5"
    def __init__(self):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        if not torch.cuda.is_available(): raise RuntimeError("Patram needs a GPU, and none was found. Use --saved to replay saved readings.")
        PADDLE.warm(); self.torch = torch; kw = dict(revision=REV, trust_remote_code=True)          # the token comes from HF_TOKEN or `hf auth login`
        self.proc = AutoProcessor.from_pretrained(REPO, **kw)
        if not hasattr(self.proc, "image_processor"): raise RuntimeError("Patram's image processor did not load. Check that your Hugging Face account has access to " + REPO)
        self.model = AutoModelForImageTextToText.from_pretrained(REPO, torch_dtype=torch.float16, device_map="auto", **kw).eval()
        if {"cpu", "disk"} & {str(v) for v in self.model.hf_device_map.values()}: print("Warning: part of Patram is not on the GPU, so it will be very slow.", file=sys.stderr)
    def _run(self, im, prompt, prefill, limit):
        p, m, torch = self.proc, self.model, self.torch
        msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
        x = p(text=p.tokenizer.apply_chat_template(msg, tokenize=False, add_generation_prompt=True) + prefill, images=[im], return_tensors="pt").to(m.device)
        for k, v in x.items():
            if torch.is_floating_point(v): x[k] = v.to(m.dtype)
        with torch.inference_mode(): o = m.generate(**x, max_new_tokens=limit, do_sample=False)
        new = o[:, x["input_ids"].shape[1]:]; return p.post_process_image_text_to_text(new)[0], int(new.shape[1]) >= limit
    def read(self, im, careful=False): return self._run(im, PROMPT, "" if careful else PREFILL, MAX_TOKENS)
    def ask(self, im, question): return self._run(im, question.strip() + "\nAnswer briefly from this page only. If the page does not say, answer: Not stated on this page.", "", 200)[0]
class Saved:
    """Replays readings made earlier by Patram, for pages it has seen. It never invents a reading for a new page."""
    name = "saved Patram readings"
    def __init__(self, path): self.d = json.load(open(path, encoding="utf-8"))
    def read(self, im):
        r = self.d.get(page_key(im))
        if not r: raise BadFile("No saved reading exists for this page. Reading a new page needs a computer with a GPU.")
        return r["html"], r.get("cut", False)
    def second(self, im): r = self.d.get(page_key(im), {}); return r.get("ocr", []), r.get("boxes", []), r.get("extra", [])
    def ask(self, im, question): raise BadFile("Questions need a computer with a GPU.")

# ---------------------------------------------------------------- the whole document
def read_document(images, model, progress=lambda done, total: None):
    """Reads every page. One bad page does not stop the others; it is reported in the document."""
    pages, times, saved = [], [], {}
    for i, im in enumerate(images):
        progress(i, len(images)); t = time.time(); careful = False
        try:
            htm, cut = model.read(im); second = model.second(im) if hasattr(model, "second") else ocr(im)
            res = engine.convert(htm, second[0], boxes=second[1], cut=cut, extra=second[2]); blank = lambda h: not engine.squash(re.sub(r"<[^>]*>", " ", h))
            if (blank(htm) or res["report"]["left_out"]) and isinstance(model, Patram):          # the fast way skipped printed lines: read once more without the head start
                h2, c2 = model.read(im, careful=True); r2 = engine.convert(h2, second[0], boxes=second[1], cut=c2, extra=second[2])
                if blank(htm) or len(r2["report"]["left_out"]) < len(res["report"]["left_out"]): htm, cut, res, careful = h2, c2, r2, True
            if blank(htm): pages.append({"error": "Patram found no text on this page. It may be blank."})
            else: pages.append(res); saved[page_key(im)] = {"careful": careful, "html": htm, "cut": cut, "ocr": second[0], "boxes": second[1], "extra": second[2]}
        except BadFile as e: pages.append({"error": str(e)})
        except Exception as e: print(f"page {i + 1}: {type(e).__name__}: {e}", file=sys.stderr); pages.append({"error": "This page could not be read because of a fault in the program. Try again."})
        times.append(round(time.time() - t, 1))
    progress(len(images), len(images))
    return {"html": engine.render_document(pages), "pages": pages, "seconds": times, "saved": saved, "ok": any("blocks" in p for p in pages)}
def answer(im, question, model, second=None):
    """Patram's answer, with every date, time and amount in it looked for in the second reading of the same page."""
    a = engine.squash(re.sub(r"<[^>]*>", " ", model.ask(im, question))); text = second if second is not None else (lambda o: o[0] + o[2])(ocr(im))
    chk = engine.cross_check([{"t": "p", "text": a}], text); return {"text": a, "unclear": [f["text"] for f in chk["unclear"]], "second_reading": bool(text), "checked": chk["checked"]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Turn a scanned notice into an accessible page.")
    ap.add_argument("file"); ap.add_argument("-o", "--out"); ap.add_argument("--saved"); ap.add_argument("--save", help="keep Patram's readings in this file")
    a = ap.parse_args()
    try: ims = open_pages(pathlib.Path(a.file).read_bytes())
    except (BadFile, OSError) as e: sys.exit(f"Error: {e}")
    r = read_document(ims, Saved(a.saved) if a.saved else Patram(), lambda d, t: print(f"{d} of {t} pages done", file=sys.stderr))
    out = pathlib.Path(a.out or pathlib.Path(a.file).with_suffix(".html").name); out.write_text(r["html"], encoding="utf-8")
    if a.save: json.dump(r["saved"], open(a.save, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{out} ({len(ims)} pages, {sum(r['seconds']):.0f} s)"); sys.exit(0 if r["ok"] else 1)
