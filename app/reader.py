"""A scanned PDF or photo -> one accessible page.

    python reader.py notice.pdf -o notice.html            (needs a GPU and access to Patram 1.5)
    python reader.py notice.pdf --saved readings.json     (replays saved Patram readings, no GPU)
"""
import argparse, atexit, concurrent.futures, gc, hashlib, html, io, json, os, pathlib, queue, re, subprocess, sys, tempfile, threading, time
from PIL import Image, ImageOps
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "engine")]
import engine

REPO, REV = "bharatgenai/Patram1.5-7B", "02bef1fe7f87ee19288aacca852a7314567e3d96"
PROMPT = "Convert this page to plain HTML. Use only h1, h2, p, ol, ul, li, table, tr, th and td. No CSS, no attributes except rowspan and colspan, no images. Copy all text exactly as printed."
BAN = ("<div", "<span", "<style", "<html", "<head", "<!DOCTYPE", "<img", "<section", "<header", "<footer")          # layout tags: Patram may not write them, because they cost half the time and it can get lost in them
PART = "Read only the block of text that contains the words {}. Copy that whole block exactly as printed. If there is no such block, reply: Not on this page. Plain text only."
DPI, MAX_PAGES, MAX_BYTES, MAX_TOKENS = 200, 20, 20 * 1024 * 1024, 3000
class BadFile(ValueError): "Shown to the user as it is, so the text must say what to do next."

PDF = threading.Lock()          # the PDF library is not safe to use from two threads at once
def file_text(page):
    """(real text of a PDF page, is it the page itself). Real text is more exact than any OCR, so it is the best second reading. Text that lies behind one big
    picture was made by a scanner's own OCR and may be wrong, so it may only confirm. Old Hindi fonts give letters without sense: then "" is returned."""
    from pypdfium2 import raw
    t = page.get_textpage().get_text_range().replace("\r\n", "\n"); w = [x for x in re.findall(r"[A-Za-z]{3,}", t)]; known = engine.gaps.FREQ
    if len(w) < 20 or known is None or sum(known[x.lower()] >= 50 for x in w) < .6 * len(w): return "", False
    W, H = page.get_size(); big = 0
    for o in page.get_objects(filter=[raw.FPDF_PAGEOBJ_IMAGE]): l, b, r, u = o.get_bounds(); big = max(big, (min(r, W) - max(l, 0)) * (min(u, H) - max(b, 0)) / (W * H))
    return t, big < .6
def pdf_pages(data):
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
            p = doc[i]; w, h = p.get_size(); im = p.render(scale=min(DPI / 72, 4000 / max(w, h, 1))).to_pil().convert("RGB")
            try: im.info["text"], im.info["real"] = file_text(p)
            except Exception as e: print(f"text of PDF page {i + 1} not read: {e}", file=sys.stderr)
            out.append(im)
        return out
    finally: doc.close()
def open_pages(data):
    """File bytes -> list of page images, all prepared the same way as in our tests (200 dpi, RGB)."""
    if not data: raise BadFile("This file is empty. Choose another file.")
    if len(data) > MAX_BYTES: raise BadFile(f"This file is larger than {MAX_BYTES // 2**20} MB. Choose a smaller file.")
    if data[:1024].lstrip()[:4] == b"%PDF":
        with PDF: return pdf_pages(data)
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
    def __init__(self): self.p, self.off, self.full, self.lock = None, False, 0, threading.Lock()
    def python(self):
        own = [HERE / "paddle-env" / x for x in ("bin/python", "Scripts/python.exe")]; e = os.environ.get("NOTICE_PADDLE_PYTHON")
        return e if e else next((str(x) for x in own if x.exists()), None)
    def _start(self):
        self.p = subprocess.Popen([self.python(), str(HERE / "ppocr_worker.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if k != "OMP_THREAD_LIMIT"})
        self.q = queue.Queue(); p, q = self.p, self.q
        def pump():
            for l in p.stdout: q.put(l)
            q.put("")
        threading.Thread(target=pump, daemon=True).start(); atexit.register(self.stop); self.ready = False
    def stop(self):
        if self.p and self.p.poll() is None:
            self.p.kill()
            try: self.p.wait(15)          # its GPU memory is free only once it has really ended
            except subprocess.TimeoutExpired: pass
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
                full = re.search("memory|ResourceExhausted", str(e), re.I); self.full += bool(full); self.off = not full or self.full > 3          # a full GPU spoils one page, not the rest; after a few times it is dropped
                print(f"PaddleOCR is not used{'' if self.off else ' on this page'}: {type(e).__name__}: {e}", file=sys.stderr); self.stop(); return None
            finally:
                if f: pathlib.Path(f).unlink(missing_ok=True)
PADDLE = Paddle()
def pytext(im):
    import pytesseract; return pytesseract.image_to_string(im, config="--psm 6")
def ocr(im):
    """All second readings of a page. When the PDF itself holds real text, that text takes the place of one Tesseract reading; a scanner's hidden text may only confirm."""
    text, boxes, more = tesseract(im); t = im.info.get("text", "")
    if t and im.info.get("real"): return [t] + text[1:], boxes, more + text[:1]
    return text, boxes, more + ([t] if t else [])
def tesseract(im):
    """Tesseract readings with word positions: (two readings, their boxes, the readings that may only confirm: the cleaned-up picture and PaddleOCR). All empty when Tesseract is not installed; the page then says nothing was double-checked."""
    try: import pytesseract; pytesseract.get_tesseract_version()
    except Exception: return [], [], []
    os.environ["OMP_THREAD_LIMIT"] = "1"          # one thread for each Tesseract, five side by side: many threads each made two copies of the app block one another
    def words(psm):
        d = pytesseract.image_to_data(im, config=f"--psm {psm}", output_type=pytesseract.Output.DICT)
        return [[t, d["left"][i], d["top"][i], d["width"][i], d["height"][i]] for i, t in enumerate(d["text"]) if t.strip()]
    with concurrent.futures.ThreadPoolExecutor(min(5, os.cpu_count() or 1)) as ex:
        text = [ex.submit(pytesseract.image_to_string, im, config=f"--psm {p}") for p in (3, 6)]; boxes = [ex.submit(words, p) for p in (3, 6)]; plain = ex.submit(lambda: pytext(clean(im)))
        more = PADDLE.text(im); return [f.result() for f in text], [f.result() for f in boxes], [plain.result()] + ([more] if more else [])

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
        if os.environ.get("NOTICE_FULL") != "1":          # 4-bit fits on one 16 GB GPU; NOTICE_FULL=1 uses half precision, which needs two
            from transformers import BitsAndBytesConfig
            kw.update(device_map={"": 0}, quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, llm_int8_skip_modules=["lm_head", "visual", "vision_tower", "vision_model"]))
        self.model = AutoModelForImageTextToText.from_pretrained(REPO, torch_dtype=torch.float16, **{"device_map": "auto", **kw}).eval()
        self.ban = [list(b) for b in sorted({tuple(self.proc.tokenizer(p + w, add_special_tokens=False)["input_ids"]) for p in ("", "\n", ">", " ") for w in BAN}) if b]
        if {"cpu", "disk"} & {str(v) for v in (getattr(self.model, "hf_device_map", None) or {}).values()}: print("Warning: part of Patram is not on the GPU, so it will be very slow.", file=sys.stderr)
    def _run(self, im, prompt, limit, ban=False):
        """One request. PaddleOCR shares the GPU; when a long table fills it, PaddleOCR is closed (it starts again for its next page) and the request is made once more."""
        for last in (False, True):
            try: r = self._once(im, prompt, limit, ban); self.torch.cuda.empty_cache(); return r          # PaddleOCR needs the memory that Patram no longer uses
            except Exception as e:
                if last or "out of memory" not in str(e).lower(): raise
            print("The GPU was full: closing PaddleOCR and reading again.", file=sys.stderr)
            with PADDLE.lock: PADDLE.stop()
            gc.collect(); self.torch.cuda.empty_cache()
    def _once(self, im, prompt, limit, ban):
        p, m, torch = self.proc, self.model, self.torch
        msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
        x = p(text=p.tokenizer.apply_chat_template(msg, tokenize=False, add_generation_prompt=True), images=[im], return_tensors="pt").to(m.device)
        for k, v in x.items():
            if torch.is_floating_point(v): x[k] = v.to(m.dtype)
        with torch.inference_mode(): o = m.generate(**x, max_new_tokens=limit, do_sample=False, **({"bad_words_ids": self.ban} if ban else {}))
        new = o[:, x["input_ids"].shape[1]:]; return p.post_process_image_text_to_text(new)[0], int(new.shape[1]) >= limit
    def read(self, im, careful=False): return self._run(im, PROMPT, MAX_TOKENS, ban=not careful)
    def part(self, im, near): return self._run(im, PART.format(" and ".join(f'"{w}"' for w in near[:3])), 500)[0]          # one box of the page, named by words seen in it
    def ask(self, im, question): return self._run(im, question.strip() + "\nAnswer briefly from this page only. If the page does not say, answer: Not stated on this page.", 200)[0]
class Saved:
    """Replays readings made earlier by Patram, for pages it has seen. It never invents a reading for a new page."""
    name = "saved Patram readings"
    def __init__(self, path): self.d = json.load(open(path, encoding="utf-8"))
    def read(self, im):
        r = self.d.get(page_key(im))
        if not r: raise BadFile("No saved reading exists for this page. Reading a new page needs a computer with a GPU.")
        return r["html"], r.get("cut", False)
    def second(self, im): r = self.d.get(page_key(im), {}); return r.get("ocr", []), r.get("boxes", []), r.get("extra", [])
    def added(self, im): return self.d.get(page_key(im), {}).get("added", "")
    def ask(self, im, question): raise BadFile("Questions need a computer with a GPU.")

# ---------------------------------------------------------------- the whole document
def convert(*a, im=None, **k): return engine.convert(*a, file_text=bool(im and im.info.get("text") and im.info.get("real")), **k)
def read_gaps(im, model, htm, second, cut, res, tries=3):
    """Patram left out a piece of the page: ask for that piece alone, by words the second reading saw there. A piece is kept only when it
    holds a missing word, and lines that are on the page already are dropped. Returns (HTML to add, new result)."""
    added, asked = [], set()
    for _ in range(tries):
        near = [w for w in res["report"]["gaps"] if w not in asked][:1]
        if not near: break
        asked.add(near[0]); a = re.sub(r"<[^>]*>|[*#`]+", " ", model.part(im, near)); flat = lambda t: re.sub(r"[\W_]+", "", t.lower())
        have = flat(" ".join(t for _, t in engine.pieces(res["blocks"]))); keep = [l.strip() for l in a.split("\n") if len(flat(l)) > 2 and flat(l) not in have]
        if near[0] not in " ".join(keep).lower(): continue
        added.append("<p>" + html.escape(" ".join(keep)) + "</p>"); res = convert(htm, second[0], im=im, boxes=second[1], cut=cut, extra=second[2], added="".join(added))
    return "".join(added), res
def smaller(im, model): return model.read(im.resize((im.width * 9 // 10, im.height * 9 // 10)))
def halves(im, model):
    """The page in two pieces, cut at the emptiest row near the middle, so that no printed line is cut if the page has any gap there."""
    g = im.convert("L").resize((200, im.height)); a, b = int(im.height * .4), int(im.height * .6); px = g.tobytes(); ink = lambda y: sum(max(px[200 * y:200 * y + 200]) - v > 60 for v in px[200 * y:200 * y + 200])
    dark = [ink(y) for y in range(a - 6, b + 6)]; y = a + min(range(b - a), key=lambda i: (sum(dark[i:i + 13]), abs(i - (b - a) // 2)))
    R = [model.read(im.crop((0, t, im.width, e))) for t, e in ((0, y), (y, im.height))]
    return "\n".join(re.sub(r"```\w*|<!doctype[^>]*>|</?(html|head|body)\b[^>]*>|<title>.*?</title>", "", h, flags=re.S | re.I) for h, _ in R), any(c for _, c in R)
def read_document(images, model, progress=lambda done, total: None):
    """Reads every page. One bad page does not stop the others; it is reported in the document."""
    pages, times, saved = [], [], {}
    for i, im in enumerate(images):
        progress(i, len(images)); t = time.time(); careful = tried = False
        try:
            htm, cut = model.read(im); second = model.second(im) if hasattr(model, "second") else ocr(im)
            res = convert(htm, second[0], im=im, boxes=second[1], cut=cut, extra=second[2], added=model.added(im) if hasattr(model, "added") else ""); blank = lambda h: not engine.squash(re.sub(r"<[^>]*>", " ", h))
            if (blank(htm) or cut or res["report"]["left_out"]) and isinstance(model, Patram):          # the fast way skipped printed lines or got stuck: read once more, with every tag allowed
                tried = True; h2, c2 = model.read(im, careful=True); r2 = convert(h2, second[0], im=im, boxes=second[1], cut=c2, extra=second[2])
                if not blank(h2) and (blank(htm) or (c2, len(r2["report"]["left_out"])) < (cut, len(res["report"]["left_out"]))): htm, cut, res, careful = h2, c2, r2, True
            added = ""
            if res["report"]["gaps"] and hasattr(model, "part"): added, res = read_gaps(im, model, htm, second, cut, res)
            if res["report"]["repeats"] and not tried and isinstance(model, Patram):          # a column is lost, such as "Member" beside each name: the slower way keeps such tables better
                h2, c2 = model.read(im, careful=True); r2 = convert(h2, second[0], im=im, boxes=second[1], cut=c2, extra=second[2]); bad = lambda c, r: (c, len(r["report"]["left_out"]) + len(r["report"]["repeats"]) + len(r["report"]["gaps"]))
                if not blank(h2) and len(r2["report"]["repeats"]) < len(res["report"]["repeats"]) and bad(c2, r2) < bad(cut, res): htm, cut, res, careful, added = h2, c2, r2, True, ""
            lost = lambda c, r: 9 * c + len(r["report"]["left_out"]) + len(r["report"]["missing"]) + len(r["report"]["repeats"]) + len(r["report"]["gaps"]) // 2
            for again in (smaller, halves):          # still badly incomplete: on a dense page Patram can list the headings and skip what is under them. A slightly smaller picture or two halves can be enough
                if not isinstance(model, Patram) or not (blank(htm) or lost(cut, res) >= 5): break
                h3, c3 = again(im, model); r3 = convert(h3, second[0], im=im, boxes=second[1], cut=c3, extra=second[2])
                if not blank(h3) and (blank(htm) or lost(c3, r3) < lost(cut, res)): htm, cut, res, careful, added = h3, c3, r3, False, ""
            if blank(htm): pages.append({"error": "Patram found no text on this page. It may be blank."})
            else: pages.append(res); saved[page_key(im)] = {"careful": careful, "html": htm, "cut": cut, "ocr": second[0], "boxes": second[1], "extra": second[2], **({"added": added} if added else {})}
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
