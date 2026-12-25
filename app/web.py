"""The web app. Run: python web.py [--saved readings.json] [--port 7860]
Documents stay in memory on this computer and are removed after an hour. Nothing is sent anywhere else."""
import argparse, html, queue, secrets, threading, time
from flask import Flask, Response, abort, jsonify, redirect, request, url_for
import reader
from reader import BadFile, MAX_BYTES, MAX_PAGES
NAME = "Notice Reader"
app = Flask(__name__); app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES + 100_000
HOLD = 400 * 2**20          # all files kept in memory together
JOBS, WORK, KEEP, MODEL = {}, queue.Queue(), 3600, {"m": None, "error": None, "make": None}
esc = html.escape
CSS = reader.engine.CSS + "header,footer{margin:1rem 0}label,legend{font-weight:700}input[type=file],input[type=text]{font:inherit;width:100%;box-sizing:border-box;padding:.6rem;border:2px solid #111;margin:.4rem 0}button,.btn{font:inherit;font-weight:700;display:inline-block;background:#0b3d91;color:#fff;border:2px solid #0b3d91;padding:.6rem 1.2rem;margin:.6rem .6rem .6rem 0;text-decoration:none;cursor:pointer;min-height:44px;box-sizing:border-box}a{color:#0b3d91}:focus-visible{outline:4px solid #b34700;outline-offset:2px}.error{border:3px solid #a30000;padding:.5rem 1rem;margin:1rem 0}.hint{margin:.2rem 0}"
def page(title, body, code=200, script=""):
    nonce = secrets.token_urlsafe(12); js = f'<script nonce="{nonce}">{script}</script>' if script else ""
    r = Response(f'<!DOCTYPE html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} - {NAME}</title><style>{CSS}</style></head><body><header><a href="/">{NAME}</a></header><main>{body}</main>{js}</body></html>', code)
    r.headers["Content-Security-Policy"] = f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"; return r
@app.after_request
def safe(r): r.headers.update({"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"}); return r
def form(error=""):
    e = f'<div class="error" role="alert"><h2>There is a problem</h2><p><a href="#file">{esc(error)}</a></p></div>' if error else ""
    bad = ' aria-invalid="true"' if error else ""
    return page(("Error: " if error else "") + "Read a scanned notice", f'''<h1>Read a scanned notice</h1>{e}
<p>Upload a scanned notice. You get a page that your screen reader can read, with headings and tables. Dates, times and amounts are read twice, and doubtful ones are marked.</p>
<form method="post" action="/read" enctype="multipart/form-data"><label for="file">Scanned notice</label><p class="hint" id="hint">PDF, JPG or PNG. Up to {MAX_PAGES} pages and {MAX_BYTES // 2**20} MB.</p>
<input type="file" id="file" name="file" accept=".pdf,.jpg,.jpeg,.png" required aria-describedby="hint"{bad}><button>Read this notice</button></form>
<h2>Before you start</h2><ul><li>Works best with printed English notices. Hindi is read but not double-checked.</li><li>Handwriting is not read reliably.</li><li>Do not upload identity cards, bank papers or medical records.</li><li>Your file is deleted from this computer's memory about one hour after it is read.</li></ul>''', 400 if error else 200)
@app.get("/")
def home(): return form()
@app.errorhandler(413)
def big(e): return form(f"This file is larger than {MAX_BYTES // 2**20} MB. Choose a smaller file.")
@app.errorhandler(404)
def lost(e): return page("Page not found", '<h1>Page not found</h1><p>This notice may have been deleted, because notices are kept for one hour.</p><p><a class="btn" href="/">Read another notice</a></p>', 404)
@app.post("/read")
def read():
    f = request.files.get("file")
    if not f or not f.filename: return form("Choose a file first.")
    data = f.read()
    if sum(len(j["data"]) for j in list(JOBS.values())) + len(data) > HOLD: return form("Too many notices are kept at the moment. Try again in an hour, or try a smaller file.")
    try: n = len(reader.open_pages(data))          # only the file is kept: its pages as pictures take about 12 MB each, so they are made again when needed
    except BadFile as e: return form(str(e))
    now = time.time()
    if sum(j["state"] in ("waiting", "reading") for j in list(JOBS.values())) >= 20: return form("Too many notices are waiting. Try again in a few minutes.")
    i = secrets.token_urlsafe(12); JOBS[i] = {"t": now, "state": "waiting", "done": 0, "total": n, "data": data}; WORK.put(i); return redirect(url_for("job", i=i), 303)
def get(i): return JOBS.get(i) or abort(404)
def say(j):
    if j["state"] == "waiting": return "Getting Patram ready." if not MODEL["m"] else "Waiting for another notice to finish."
    if j["state"] == "reading": return f"Reading page {min(j['done'] + 1, j['total'])} of {j['total']}. A page usually takes one to two minutes."
    return "Finished. Your notice is ready." if j["state"] == "done" else j.get("error", "This notice could not be read.")
POLL = '''const s=document.getElementById("s"),o=document.getElementById("o");let last=s.textContent;async function t(){try{const r=await fetch(location.pathname+"/state");if(r.status===404){location.reload();return}const j=await r.json();if(j.text!==last){last=s.textContent=j.text}if(j.state==="done"){o.hidden=false;document.title="Ready - "+document.title;return}if(j.state==="failed"){document.title="Not read - "+document.title;return}}catch(e){}setTimeout(t,3000)}document.getElementById("n").hidden=true;setTimeout(t,1500)'''
@app.get("/notice/<i>")
def job(i):
    j = get(i); done = j["state"] == "done"; over = j["state"] in ("done", "failed")
    return page("Reading your notice", f'<h1>Reading your notice</h1><p id="s" role="status">{esc(say(j))}</p><p id="o"{"" if done else " hidden"}><a class="btn" href="/notice/{i}/page">Open the notice</a> <a class="btn" href="/notice/{i}/ask">Ask a question about it</a></p>' + ("" if over else f'<p id="n"><a href="/notice/{i}">Check again</a></p>') + ('<p><a class="btn" href="/">Try another file</a></p>' if j["state"] == "failed" else ""), script="" if over else POLL)
@app.get("/notice/<i>/state")
def state(i): j = get(i); return jsonify(state=j["state"], text=say(j))
@app.get("/notice/<i>/page")
def result(i):
    j = get(i)
    if j["state"] != "done": return redirect(url_for("job", i=i))
    if "download" in request.args: r = Response(j["html"]); r.headers["Content-Disposition"] = 'attachment; filename="notice.html"'
    else: r = Response(j["html"].replace("\n</main>", f'\n</main>\n<footer><nav aria-label="This notice"><ul><li><a href="/notice/{i}/page?download">Download this page</a></li><li><a href="/notice/{i}/ask">Ask a question about this notice</a></li><li><a href="/">Read another notice</a></li></ul></nav></footer>', 1))
    r.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'"; return r
@app.route("/notice/<i>/ask", methods=["GET", "POST"])
def ask(i):
    j = get(i)
    if j["state"] != "done": return redirect(url_for("job", i=i))
    q = request.form.get("q", "").strip()[:300]; n = j["total"]; p = request.form.get("p", "1"); p = int(p) if p.isdigit() and 1 <= int(p) <= n else 1; out = err = ""
    if request.method == "POST":
        if not q: err = "Type a question first."
        else:
            box = {"done": threading.Event()}; WORK.put(((j["data"], p - 1), q, j["ocr"].get(p - 1), box))
            if not box["done"].wait(300): err = "This is taking too long. Try again in a few minutes."
            elif "error" in box: err = box["error"]
            else:
                a = box["a"]; note = f"Please confirm: {', '.join(a['unclear'])}. The second reading did not find {'them' if len(a['unclear']) > 1 else 'it'} on the page." if a["unclear"] else "The dates, times, amounts and numbers in this answer were found on the page by the second reading. The answer can still be wrong, so check it against the notice." if a["checked"] and a["second_reading"] else "This answer was not double-checked."
                out = f'<section aria-labelledby="a"><h2 id="a" tabindex="-1">Answer</h2><p><strong>Question:</strong> {esc(q)}</p><p><strong>Answer:</strong> {esc(a["text"])}</p><p>{esc(note)}</p></section>'
    pick = f'<label for="p">Page number, 1 to {n}</label><input type="text" inputmode="numeric" id="p" name="p" value="{p}">' if n > 1 else ""
    e = f'<div class="error" role="alert"><h2>There is a problem</h2><p><a href="#q">{esc(err)}</a></p></div>' if err else ""
    return page(("Error: " if err else "Answer: " if out else "") + "Ask about this notice", f'<h1>Ask about this notice</h1>{e}{out}<form method="post">{pick}<label for="q">Your question</label><p class="hint" id="qh">For example: What is the last date to apply? Answers take a few seconds.</p><input type="text" id="q" name="q" maxlength="300" required aria-describedby="qh"{" aria-invalid=" + chr(34) + "true" + chr(34) if err else ""}><button>Ask</button></form><p><a href="/notice/{i}/page">Back to the notice</a></p>', 400 if err else 200, 'document.getElementById("a").focus()' if out else "")
def worker():
    """One thread owns the model, because one GPU reads one page at a time."""
    while True:
        w = WORK.get()
        if not MODEL["m"]:
            try: MODEL["m"] = MODEL["make"]()
            except Exception as e: MODEL["error"] = f"Patram could not start: {e}"; print(MODEL["error"], flush=True)
        if isinstance(w, tuple):
            im, q, second, box = w
            try: box["a"] = reader.answer(reader.open_pages(im[0])[im[1]], q, MODEL["m"], second)
            except BadFile as e: box["error"] = str(e)
            except Exception as e: print("ask:", type(e).__name__, e, flush=True); box["error"] = "This question could not be answered because of a fault in the program. Try again."
            box["done"].set(); continue
        j = JOBS.get(w)
        if not j: continue
        if not MODEL["m"]: j.update(state="failed", error=MODEL["error"]); continue
        j["state"] = "reading"
        try:
            ims = reader.open_pages(j["data"]); r = reader.read_document(ims, MODEL["m"], lambda d, t: j.update(done=d)); keys = [reader.page_key(x) for x in ims]; del ims
            if not r["ok"]: j.update(state="failed", error=r["pages"][0]["error"])
            else: j.update(html=r["html"], ocr={k: r["saved"][x]["ocr"] + r["saved"][x]["extra"] for k, x in enumerate(keys) if x in r["saved"]}, seconds=r["seconds"], saved=[r["saved"].get(x) for x in keys], state="done")
        except Exception as e: print("job:", type(e).__name__, e, flush=True); j.update(state="failed", error="This notice could not be read because of a fault in the program. Try again.")
        j["t"] = time.time()
def sweep(now):
    for k in [k for k, j in list(JOBS.items()) if now - j["t"] > KEEP and j["state"] in ("done", "failed")]: JOBS.pop(k, None)
def cleaner():
    while True: time.sleep(60); sweep(time.time())
def start(make): MODEL["make"] = make; threading.Thread(target=cleaner, daemon=True).start(); threading.Thread(target=worker, daemon=True).start()
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--saved"); ap.add_argument("--port", type=int, default=7860); a = ap.parse_args()
    start((lambda: reader.Saved(a.saved)) if a.saved else reader.Patram); app.run("127.0.0.1", a.port, threaded=True)
