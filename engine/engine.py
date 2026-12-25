"""Core engine: Patram's reading of a scanned page + a second reading (OCR) -> an accessible page with doubtful values marked.

    result = convert(patram_html, [ocr_text_1, ocr_text_2])
    result["html"], result["report"]

Nothing here corrects a date, time or amount. A disagreement is shown to the reader, never silently resolved.
"""
import difflib, html, re
import gaps, meaning
from bs4 import BeautifulSoup, Comment, NavigableString

# ---------------------------------------------------------------- values that matter
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_M = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?![a-z])\.?"
_YR = lambda y: None if not y else (2000 + int(y) if len(y) == 2 else int(y))
PATTERNS = [
    ("email address", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), lambda m: m[0].lower()),
    ("date", re.compile(r"(?<![\d/.-])(\d{1,2})\s?([./-])\s?(\d{1,2})\s?\2\s?(\d{4}|\d{2})(?!\d)"), lambda m: (int(m[1]), int(m[3]), _YR(m[4]))),
    ("date", re.compile(r"(?<![a-z])" + _M + r"\s*(\d{1,2})\s*(?:st|nd|rd|th)?\s*,?\s*(\d{4})(?!\d)", re.I), lambda m: (int(m[2]), MONTHS[m[1][:3].lower()], int(m[3]))),          # April 02, 2027
    ("date", re.compile(r"(?<!\d)(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:of\s+)?" + _M + r"(?:,?\s*(\d{4}))?", re.I), lambda m: (int(m[1]), MONTHS[m[2][:3].lower()], _YR(m[3]))),
    ("time", re.compile(r"(?<!\d)(\d{1,2})[:.](\d{2})\s*([ap])\.?\s?m\b\.?", re.I), lambda m: (int(m[1]), int(m[2]), m[3].lower())),
    ("amount", re.compile(r"(?:₹|\brs\.?|\binr)\s*(\d[\d,]*)(?:\.\d+)?(?:\s*/-)?", re.I), lambda m: int(m[1].replace(",", ""))),
    ("amount", re.compile(r"(?<![\w/.-])(\d[\d,]*)\s*/-"), lambda m: int(m[1].replace(",", ""))),
    ("number", re.compile(r"(?<![\w])\d{2,}(?![\w])"), lambda m: m[0]),
    ("number", re.compile(r"(?<![\w./-])\d(?=\s*(?:\(\w+\)\s*)?(?:days?|weeks?|months?|years?|hours?|subjects?|positions?|marks|sessions?|copies)\b)", re.I), lambda m: m[0]),
]
def values(text):
    """[(start, end, kind, value)] in reading order, without overlaps."""
    out, used = [], [False] * len(text)
    for kind, rx, f in PATTERNS:
        for m in rx.finditer(text):
            if any(used[m.start():m.end()]): continue
            v = f(m)
            if kind == "date" and not (1 <= v[0] <= 31 and 1 <= v[1] <= 12): continue
            for i in range(m.start(), m.end()): used[i] = True
            out.append((m.start(), m.end(), kind, v))
    return sorted(out)
def same(kind, a, b):
    if kind == "date": return a[:2] == b[:2] and (a[2] is None or b[2] is None or a[2] == b[2])
    return a == b
words = lambda s: re.findall(r"[a-z0-9]+", s.lower())
HINDI = re.compile(r"[\u0900-\u097f]")

# ---------------------------------------------------------------- 1. Patram HTML -> plain blocks
INLINE = {"span", "b", "strong", "i", "em", "sup", "sub", "a", "u", "font", "small", "label", "br", "mark", "code", "del", "s", "strike", "ins"}
squash = lambda s: re.sub(r"\s+", " ", s).strip()
OPEN, SHUT = "\ue000", "\ue001"          # around crossed-out words; render() turns them into words that are spoken
CROSSED = re.compile(f"{OPEN}([^{SHUT}]*){SHUT}")
def plain(s): return s.replace(OPEN, "").replace(SHUT, "")
def inline_text(node):
    if isinstance(node, Comment): return ""
    if isinstance(node, NavigableString): return str(node)
    if node.name in ("br", "img", "style", "script"): return " "
    s = "".join(inline_text(c) for c in node.children)
    if node.name in ("del", "s", "strike") and s.strip(): return f"{OPEN}{s}{SHUT}"          # crossed out by hand on the scan: kept, and said aloud
    return s if node.name in INLINE else f" {s} "
def parse_table(t):
    grid, span = [], {}
    trs = [r for r in t.find_all("tr") if r.find_parent("table") is t]
    for r, tr in enumerate(trs):
        row, c = [], 0
        def carry():
            nonlocal c
            while (r, c) in span: row.append(span.pop((r, c))); c += 1
        for cell in tr.find_all(["td", "th"], recursive=False):
            carry()
            num = lambda k: max(1, min(60, int(re.sub(r"\D", "", str(cell.get(k, 1))) or 1)))
            cs, rs = num("colspan"), num("rowspan")
            d = {"text": squash(inline_text(cell)), "th": cell.name == "th", "span": cs, "origin": (r, c)}
            for k in range(cs):
                row.append(d if k == 0 else dict(d, cont=True))
                for q in range(1, rs): span[(r + q, c)] = dict(d, repeat=True, cont=k > 0)
                c += 1
        carry(); grid.append(row)
    blank = [g for g in grid if not any(x["text"] for x in g)]; grid = [g for g in grid if any(x["text"] for x in g)]
    if len(grid) == 1 and blank and len(grid[0]) > 1 and all(x["th"] for x in grid[0]): grid.append([{"text": "", "th": False, "span": 1, "origin": None, "blank": True} for _ in grid[0]])      # an empty form keeps its headings
    w = max((len(g) for g in grid), default=0)
    # Patram sometimes ends a merged cell too early, which pushes the next rows one column to the left. When a row is short by
    # exactly the merged cells that stood above it, they are carried on, and the row is reported so the reader confirms it.
    for i, g in enumerate(grid):
        k = w - len(g)
        if not k: continue
        up = grid[i - 1] if i else []
        if k > 0 and len(up) == w and g[0]["span"] < w and any(x["text"] for x in g) and all((x.get("repeat") or x.get("guess")) and x["text"] for x in up[:k]) and not up[k].get("repeat"):
            g[:0] = [dict(x, repeat=True, guess=True) for x in up[:k]]
        else: g += [{"text": "", "th": False, "span": 1, "origin": None} for _ in range(k)]
    return grid
def to_blocks(src):
    src = re.sub(rf"^\s*```\w*|```\s*$|[{OPEN}{SHUT}]", "", src)
    soup = BeautifulSoup(src, "html.parser")
    for t in soup(["style", "script", "head", "title", "meta"]):
        if t.name != "head" or not t.find(["table", "p", "h1", "h2"]): t.decompose()
    out, buf = [], []
    def flush():
        s = squash("".join(buf)); buf.clear()
        if s: out.append({"t": "p", "text": s})
    def walk(n):
        for c in n.children:
            if isinstance(c, Comment): continue
            if isinstance(c, NavigableString): buf.append(str(c)); continue
            if c.name == "img": continue            # logo and signature descriptions are guesses, so they are dropped and counted
            if c.name in INLINE and not c.find(["table", "div", "p", "ul", "ol"]): buf.append(inline_text(c)); continue
            flush()
            if c.name == "table":
                g = parse_table(c)
                if g: out.append({"t": "table", "grid": g})
            elif c.name in ("ul", "ol"):
                items, depth = [], []
                def collect(lst, d):
                    for li in lst.find_all("li", recursive=False):
                        sub = li.find_all(["ul", "ol"], recursive=False); own = squash("".join(inline_text(x) for x in li.children if x not in sub))
                        if own: items.append(own); depth.append(d)
                        for x in sub: collect(x, d + 1)
                collect(c, 0); st = re.sub(r"\D", "", str(c.get("start", "")))
                if items: out.append({"t": c.name, "items": items, "depth": depth, "start": int(st) if st else 1, "marks": [None] * len(items)})
            elif re.fullmatch(r"h[1-6]", c.name): out.append({"t": "p", "text": squash(inline_text(c)), "model_h": int(c.name[1])}) if squash(inline_text(c)) else None
            else: walk(c); flush()
    walk(soup); flush()
    return out, len(soup.find_all("img"))

# ---------------------------------------------------------------- 2. headings and table headers
ISSUER = re.compile(r"\b(BOARD OF|UNIVERSITY|COMMISSION|COUNCIL|MINISTRY|GOVERNMENT OF|INSTITUTE|DIRECTORATE|DEPARTMENT)\b", re.I)
ADDRESS = re.compile(r"\d{3}\s?\d{3}\b.*|phone|website|e-?mail|www\.|\bph\.", re.I)
SUBJECT = re.compile(r"^\s*(subject|sub|विषय)\s*[:.\-–]\s*", re.I)
KIND = re.compile(r"^(circular|notice|notification|vacancy circular|press release|public notice|office memorandum|important|date ?sheet|corrigendum|addendum|सार्वजनिक सूचना|सूचना|परिपत्र)\W*$", re.I)
SALUTE = re.compile(r"^(madam|sir|dear|to\b|copy to|the principal|yours)", re.I)
def caps(s):
    L = [c for c in s if c.isalpha() and c.isascii()]
    return len(L) >= 4 and sum(c.isupper() for c in L) / len(L) > 0.9
def heading_level(b, before_body, nxt):
    s = b["text"]; n = len(s.split())
    if ADDRESS.search(s) or SALUTE.match(s) or re.match(r"^\(.*\)$", s) or re.match(r"^(date|dated)\b", s, re.I) or re.fullmatch(r"[\W\d]*(page)?[\W\d]*(of)?[\W\d]*", s, re.I): return 0
    if SUBJECT.match(s) and n <= 60: return 1
    if KIND.match(s): return 2
    if re.match(r"^\d+\.\d+(\.\d+)*\.?\s+\D", s) and n <= 14: return 3
    if re.match(r"^\d+\.\s+\D", s) and n <= 14 and caps(s): return 2
    if re.search(r"\d/|/\d|/[A-Z]", s) and n <= 6: return 0                         # reference numbers
    if ISSUER.search(s) and before_body and n <= 10: return 0                          # letterhead
    if caps(s) and 1 < n <= 25 and not re.search(r"(REGISTRAR|DIRECTOR|SECRETARY|CONTROLLER|OFFICER)", s): return 2
    if b.get("model_h") and n <= 45 and not s.endswith((",", ";")): return 2
    if n <= 5 and nxt in ("ul", "ol", "table") and not s.endswith((".", ",")) and all(w[0].isupper() for w in s.split() if len(w) > 3): return 2
    if before_body and 6 <= n <= 60 and not re.search(r"[.;,:\-–]$", s) and not HINDI.search(s) and not re.match(r"^[\w ]{0,8}no\.", s, re.I): return 1
    return 0
TITLE_WORD = re.compile(r"\b(examinations?|date ?sheet|time ?table|schedule|notice|notification|results?|admissions?)\b", re.I)
def add_headings(blocks):
    body = next((i for i, b in enumerate(blocks) if b["t"] != "p" or (len(b["text"].split()) >= 15 and re.search(r"[.:\-–]$", b["text"]) and not SUBJECT.match(b["text"]))), len(blocks))
    for i, b in enumerate(blocks):
        if b["t"] != "p": continue
        lv = heading_level(b, i < body, blocks[i + 1]["t"] if i + 1 < len(blocks) else "")
        if lv: b["t"], b["level"] = "h", lv
    hs = [b for b in blocks if b["t"] == "h"]
    top = [b for b in hs if b["level"] == 1]; top = [b for b in top if SUBJECT.match(b["text"])] or top
    if not top:       # a title above the body, else none: continuation pages often have no title
        top = [b for b in hs if blocks.index(b) < body and not re.match(r"^\W*\d", b["text"]) and not re.match(r"^(appendix|annexure)", b["text"], re.I)][-1:]
    if not top:       # letterhead and title read as one heading ("... Delhi Secondary School Main Examination-2026")
        top = [b for b in blocks[:body] if b["t"] == "p" and b.get("model_h") and TITLE_WORD.search(b["text"]) and len(b["text"].split()) <= 25][:1]
        for b in top: b["t"], b["level"] = "h", 1; hs = [x for x in blocks if x["t"] == "h"]
    for b in hs: b["level"] = 1 if top and b is top[0] else max(2, b["level"])
    if top:
        for b in hs[:next(i for i, b in enumerate(hs) if b is top[0])]: b["t"] = "p"; b.pop("level")      # nothing outranks the title
    seen2 = False
    for b in hs:
        if b["t"] != "h" or b["level"] == 1: continue
        if b["level"] == 2: seen2 = True
        elif not seen2: b["level"] = 2           # continuation page: its 2.4, 2.5 have no parent here, so keep them equal
    return blocks
def shape_table(b):
    """Pull title rows out, find the header row, name the row headers. Merged cells are repeated in every row they cover."""
    g = b["grid"]; w = len(g[0]); full = lambda r: w > 1 and r[0]["span"] >= w
    pre = []
    while g and full(g[0]) and len(g) > 1 and (full(g[1]) or (len(g) > 2 and not values(" ".join(x["text"] for x in g[1])) and not full(g[1]))): pre.append(g.pop(0)[0]["text"])
    b["caption"] = pre[0] if pre else None; b["notes"] = pre[1:]
    first = g[0]; cells = [x["text"] for x in first]
    plain = not values(" ".join(cells)) and all(cells) and len(set(cells)) == len(cells) and all(len(c.split()) <= 8 for c in cells)
    later = any(values(" ".join(x["text"] for x in r)) for r in g[1:])
    b["header"] = not full(first) and len(g) > 1 and (all(x["th"] for x in first) or (plain and later and w > 2))
    hd = cells[0].lower() if b["header"] else ""
    b["rowhead"] = (1 if re.match(r"^\W*(s|sl|sr|serial)?\W*no\b|^\W*#", hd) and w > 2 else 0) if b["header"] or w == 2 else None
    b["sections"] = [i for i, r in enumerate(g) if full(r)]
    return b

# ---------------------------------------------------------------- 3. cross-check with the second reading
def _occ(text):
    """Values of an OCR text with the words around them."""
    flat = re.sub(r"\s*\n\s*", " ", text)
    flat = re.sub(r"(?<!\d)([0-3]?\d)(?:[^\w\s,./()-]|t|h){1,3}\s*(?=" + _M + ")", r"\1 ", flat, flags=re.I)   # raised 'th' is often misread: 30% March
    return [(k, v, set(words(flat[max(0, s - 60):s])) | set(words(flat[e:e + 60]))) for s, e, k, v in values(flat)]
_num = lambda k, v: str(v) if k in ("amount", "number") else None
def _match(k, v, k2, v2):
    if k == k2: return same(k, v, v2)
    a, b = _num(k, v), _num(k2, v2)                 # OCR often loses the rupee sign, so amounts may match plain numbers
    return a is not None and a == b
def _blank(s):
    """The text without its values, so a row is recognised by its name and not by the date being checked."""
    for st, en, _, _ in reversed(values(s)): s = s[:st] + " " + s[en:]
    return s
def pieces(blocks):
    """Every text once: (block, cell or item index, text)."""
    for bi, b in enumerate(blocks):
        if b["t"] in ("p", "h"): yield (bi, None), b["text"]
        elif b["t"] in ("ul", "ol"):
            for i, s in enumerate(b["items"]): yield (bi, i), s
        else:
            if b.get("caption"): yield (bi, "cap"), b["caption"]
            for i, s in enumerate(b.get("notes", [])): yield (bi, ("note", i)), s
            for r, row in enumerate(b["grid"]):
                for c, x in enumerate(row):
                    if x["text"] and not x.get("repeat") and not x.get("cont"): yield (bi, (r, c)), x["text"]
def _lines(boxes):
    """Word boxes -> printed lines from top to bottom, each a set of words."""
    out = []; boxes = [[re.sub(r"(\d)([ap]\.?m)\b", r"\1 \2", b[0], flags=re.I), *b[1:]] for b in boxes]
    for t, l, tp, w, h in sorted(boxes, key=lambda b: b[2] + b[4] / 2):
        y = tp + h / 2
        if out and y - out[-1][0] < 0.6 * max(12, min(h, 60)): out[-1][1].extend(words(t))
        else: out.append([y, list(words(t))])          # "01:30PM" is the same as "01:30 PM"
    return [set(ws) for _, ws in out if ws]
def place_check(grid, boxes, max_lines=7):
    """Finds each row on the scan by its words, not its values, keeping the rows in order. Returns the rows whose
    dates, times or amounts are printed somewhere else on the page. This is what catches a date moved to another row."""
    L = _lines(boxes); n, m = len(grid), len(L)
    def label(row):       # cells holding a date, time or amount may be the misplaced ones, so the row is found by its other cells
        cells = [x["text"] for x in row if not x.get("repeat") and not x.get("cont")]
        clean = [c for c in cells if not any(k != "number" for _, _, k, _ in values(c))]
        return {w for c in (clean if any(len(w) > 2 for c in clean for w in words(_blank(c))) else cells) for w in words(_blank(c)) if len(w) > 2}
    own = [label(row) for row in grid]
    if not n or not m: return []
    def fit(r, i, j):
        if not own[r]: return 0
        got = set().union(*L[i:j]); return len(own[r] & got) / len(own[r]) - 0.02 * (j - i)
    best = [[0.0] * (m + 1) for _ in range(n + 1)]; back = {}
    for r in range(1, n + 1):
        for j in range(m + 1):
            best[r][j], back[r, j] = best[r - 1][j], None                              # row not found
            if j and best[r][j - 1] > best[r][j]: best[r][j], back[r, j] = best[r][j - 1], "skip"
            for i in range(max(0, j - max_lines), j):
                f = fit(r - 1, i, j)
                if f > 0.5 and best[r - 1][i] + f > best[r][j] + 1e-9: best[r][j], back[r, j] = best[r - 1][i] + f, i
    where, r, j = {}, n, m
    while r:
        b = back[r, j]
        if b is None: r -= 1
        elif b == "skip": j -= 1
        else: where[r - 1] = (b, j); r, j = r - 1, b
    taken = {k for a, b in where.values() for k in range(a, b)}; out = []
    for r, (a, b) in where.items():
        while a - 1 >= 0 and a - 1 not in taken and where.get(r - 1) and a - 1 >= where[r - 1][1]: a -= 1
        while b < m and b not in taken and where.get(r + 1) and b < where[r + 1][0]: b += 1
        got = set().union(*L[a:b])
        for c, x in enumerate(grid[r]):
            if x.get("repeat") or x.get("cont"): continue
            q = r
            while q + 1 < n and grid[q + 1][c].get("repeat"): q += 1
            end = max([where[i][1] for i in range(r, q + 1) if i in where] + [b]); here = got if q == r else got.union(*L[a:end])
            for st, en, k, v in values(x["text"]):
                if k in ("date", "time", "amount") and not {w for w in words(x["text"][st:en])} <= here: out.append((r, k, x["text"][st:en])); break
    return out
def alike(a, b):
    """Two readings of one e-mail address, not two neighbouring addresses: the part before the @ must be nearly the same."""
    return difflib.SequenceMatcher(None, a.split("@")[0], b.split("@")[0]).ratio() >= 0.75
PLAIN = set("the a an of to for and or in on by with without per this that such any all no is be from as at each".split())
def label_check(blocks, texts):
    """A label merged over several rows may hide a second label that Patram skipped (often one printed sideways). Two signs, either is enough:
    the row's own text names another one ("Normal fee" beside "Late Fee of Rs. 2000"), or no second reading saw the label at all.
    The right label is never guessed. Returns [{block, row, col, text, says}]."""
    flat = lambda s: " " + " ".join(words(s)) + " "; mine = flat(" ".join(s for _, s in pieces(blocks))); seen = [flat(t) for t in texts]; out = []
    for bi, b in enumerate(blocks):
        for r, row in enumerate(b.get("grid", [])):
            for c, x in enumerate(row[:-1]):
                lw = words(x["text"])
                if not x.get("repeat") or x.get("cont") or x.get("guess") or not 1 <= len(lw) <= 6 or values(x["text"]) or HINDI.search(x["text"]) or (b.get("header") and r == 0): continue
                own = [y["text"] for y in row[c + 1:] if y["text"] and not y.get("repeat") and not y.get("cont")]
                if not own or all(y["th"] for y in row if y["text"]): continue                  # heading rows
                says = ""
                if len(lw) > 1:
                    for t in own:
                        m = next((m for m in re.finditer(r"([A-Za-z]+)\s+" + re.escape(lw[-1]) + r"\b", t, re.I) if m[1].lower() not in PLAIN), None)
                        if m and m[1].lower() not in lw: says = m[0]; break
                big = [w for w in lw if len(w) > 2]; unseen = bool(seen and big) and all(s.count(f" {w} ") < mine.count(f" {w} ") for s in seen for w in big)      # word by word, since a label may be printed over two lines
                if says or unseen: out.append({"block": bi, "row": r, "col": c, "text": x["text"], "says": says, "label": squash(" ".join(own))})
    return out
def cross_check(blocks, ocr, boxes=(), extra=()):
    """extra: readings of a cleaned-up picture. They may confirm a value, but they never raise an alarm themselves, since cleaning can remove ink."""
    flags, ocr = [], [o for o in ocr if o and o.strip()]; extra = [o for o in extra if o and o.strip()]
    mine = []
    for where, s in pieces(blocks):
        for st, en, k, v in values(s):
            mine.append({"where": where, "start": st, "end": en, "kind": k, "value": v, "text": s[st:en], "ctx": set(words(s[max(0, st - 60):st])) | set(words(s[en:en + 60])), "ok": False})
    # a. one-to-one matching: each printed value may confirm one value only, closest context first
    left = []
    for o in ocr + extra:
        occ = _occ(o); pairs = []
        for i, m in enumerate(mine):
            for j, (k, v, ctx) in enumerate(occ):
                if _match(m["kind"], m["value"], k, v): pairs.append((-len(m["ctx"] & ctx), i, j))
        ui, uj = set(), set()
        for _, i, j in sorted(pairs):
            if i in ui or j in uj: continue
            ui.add(i); uj.add(j); mine[i]["ok"] = True
        if len(left) < len(ocr): left.append([occ[j] for j in range(len(occ)) if j not in uj])
    for m in mine:
        if not m["ok"]:
            bi, at = m["where"]; ctx0 = m["ctx"]
            if isinstance(at, tuple) and at[0] != "note": ctx0 = ctx0 | {w for x in blocks[bi]["grid"][at[0]] if not x.get("repeat") and not x.get("cont") for w in words(_blank(x["text"])) if len(w) > 2}
            near = [max(((len(ctx0 & ctx), show(k, v)) for k, v, ctx in l if k == m["kind"] and len(ctx0 & ctx) >= 2 and (k != "email address" or alike(m["value"], v))), default=(0, ""))[1] for l in left]
            m["other"] = near[0] if m["kind"] != "number" and near and near[0] and len(set(near)) == 1 else ""          # only when every reading agrees on the other value
        if not m["ok"]: flags.append(dict(m, why="second reading did not find this" if ocr else "no second reading"))
    # b. printed values that every reading by OCR has, but Patram left out
    missing = []
    if len(ocr) > 1:
        rest = [list(x) for x in left[1:]]
        for k, v, ctx in left[0]:
            if k not in ("date", "time", "amount", "email address") or (k == "email address" and any(m["kind"] == k and alike(m["value"], v) for m in mine)): continue          # a misread address is marked in its place, not called missing
            hits = [next((y for y in r if y[0] == k and same(k, v, y[1])), None) for r in rest]
            if all(hits):
                for r, h in zip(rest, hits): r.remove(h)
                missing.append((k, v))
    # c. merged cells: a printed line that names this row but carries another date or time
    row_flags = []
    lines = [l for o in ocr for l in o.split("\n") if l.strip()]
    for bi, b in enumerate(blocks):
        if b["t"] != "table": continue
        names = {r: [w for x in row if not x.get("repeat") and not x.get("cont") for w in words(_blank(x["text"])) if len(w) > 2] for r, row in enumerate(b["grid"])}
        for r, row in enumerate(b["grid"]):
            own = [w for x in row if not x.get("repeat") and not x.get("cont") for w in words(_blank(x["text"])) if len(w) > 2]
            have = [(k, v) for x in row if not x.get("cont") for _, _, k, v in values(x["text"])]
            if not own or not have: continue
            for l in lines:
                lw = words(l)
                if sum(w in lw for w in own) < max(1, 0.75 * len(own)) or any(o != r and names[o] and len(names[o]) > len(own) and sum(w in lw for w in names[o]) >= 0.75 * len(names[o]) for o in names): continue
                odd = [(k, v, l[s:e]) for s, e, k, v in values(l) if k in ("date", "time", "amount") and any(h[0] == k for h in have) and not any(h[0] == k and same(k, v, h[1]) for h in have)]
                if odd: row_flags.append({"block": bi, "row": r, "kind": odd[0][0], "other": squash(l), "label": squash(" ".join(x["text"] for x in row if not x.get("repeat") and not x.get("cont")))}); break
    # d. the same question asked by position: is the value printed beside this row's words? Every reading must say no.
    boxes = [b for b in boxes if b]
    for bi, b in enumerate(blocks):
        if b["t"] != "table" or not boxes: continue
        found = [{(r, t): k for r, k, t in place_check(b["grid"], bx)} for bx in boxes]
        for r, t in set(found[0]).intersection(*found[1:]):
            if any(f["block"] == bi and f["row"] == r for f in row_flags): continue
            c = next(c for c, x in enumerate(b["grid"][r]) if t in x["text"] and not x.get("repeat"))
            if any(f["where"] == (bi, (r, c)) for f in flags): continue                                    # the value itself is already marked
            row_flags.append({"block": bi, "row": r, "kind": found[0][r, t], "other": "", "label": squash(" ".join(x["text"] for x in b["grid"][r] if not x.get("repeat") and not x.get("cont")))})
    for bi, b in enumerate(blocks):              # e. rows completed from the merged cell above
        for r, row in enumerate(b.get("grid", [])):
            if any(x.get("guess") for x in row) and not any(f["block"] == bi and f["row"] == r for f in row_flags):
                kinds = [k for x in row if x.get("guess") for _, _, k, _ in values(x["text"])]
                row_flags.append({"block": bi, "row": r, "kind": kinds[0] if kinds else "first cell", "other": "", "merged": squash(" ".join(x["text"] for x in row if x.get("guess") and not x.get("cont"))), "label": squash(" ".join(x["text"] for x in row if not x.get("repeat") and not x.get("cont")))})
        for r, row in enumerate(b.get("grid", [])[1:], 1):      # the merged cell above ended in the wrong place, so the next one may start in the wrong place too
            for c, x in enumerate(row):
                if b["grid"][r - 1][c].get("guess") and not x.get("repeat") and values(x["text"]) and r + 1 < len(b["grid"]) and b["grid"][r + 1][c].get("repeat") and not any(f["block"] == bi and f["row"] == r for f in row_flags):
                    row_flags.append({"block": bi, "row": r, "kind": values(x["text"])[0][2], "other": "", "edge": squash(b["grid"][r - 1][c]["text"]), "col": c, "label": squash(" ".join(y["text"] for y in row if y is not x and not y.get("repeat") and not y.get("cont")))}); break
    told = [(k, v) for f in row_flags for _, _, k, v in values(f["other"])]
    missing = [(k, v) for k, v in missing if not any(k == a and same(k, v, b) for a, b in told)]       # already reported on its row
    return {"checked": len(mine), "confirmed": sum(m["ok"] for m in mine), "unclear": flags, "missing": missing, "rows": row_flags, "labels": label_check(blocks, ocr + extra), "second_reading": bool(ocr)}
def meaning_check(blocks, readings, skip, chk):
    """A lost or added "not", another word than the printed one, a weekday that does not fit its date, and sentences that no second reading saw (engine/meaning.py). Returns [{where, start, end, short, other}]."""
    P = [(w, t) for w, t in pieces(blocks) if w[0] not in skip and not blocks[w[0]].get("added")]; T = [t for _, t in P]; out = []
    taken = {(f["block"], f["row"]) for f in chk["rows"] + chk["labels"]}          # those cells are marked already
    for f in meaning.lost_words(T, readings) + meaning.swapped(T, readings) + meaning.wrong_day(T, lambda s: [(a, b, v) for a, b, k, v in values(s) if k == "date"]) + meaning.invented(T, readings):
        w, s = P[f["piece"]]; a, b = f["start"], f["end"]; t = s[a:b]
        if isinstance(w[1], tuple) and (w[0], w[1][0]) in taken or any(x["where"] == w and x["start"] < b and a < x["end"] for x in chk["unclear"] + out): continue
        out.append({"where": w, "start": a, "end": b, "other": f.get("says", ""), "day": f.get("day", ""), "short": t if len(t.split()) <= 12 else " ".join(t.split()[:12]) + " ..."})
    return out
def handwriting(blocks, ocr):
    """Short lines the second reading does not support at all, or a signature repeated above the printed name."""
    seen = [set(words(o)) for o in ocr if o and o.strip()]
    if not seen: return []
    out = []
    for i, b in enumerate(blocks):
        if b["t"] != "p" or HINDI.search(b["text"]): continue
        ws = words(b["text"])
        if not ws or len(ws) > 4 or ws == ["to"] or re.fullmatch(r"\W*\d{1,3}\W*|\W*page\W*\d+.*", b["text"], re.I): continue
        near = " ".join(x["text"] for x in blocks[i + 1:i + 3] if x["t"] == "p" and x["text"].startswith("("))
        if not any(w in s for w in ws for s in seen) or (len(ws) == 1 and len(ws[0]) <= 2) or (near and set(ws) <= set(words(near))):
            b["hand"] = True; out.append(b["text"])
    return out
def left_out(blocks, ocr):
    """Printed lines that every second reading has but Patram's text does not: a sign that Patram skipped part of the page."""
    ocr = [o for o in ocr if o and o.strip()]
    if len(ocr) < 2: return []
    big = lambda s: [w for w in re.findall(r"[a-z]{3,}", s.lower())]
    have = set(w for _, s in pieces(blocks) for w in big(s)); out = []
    others = [[set(big(l)) for l in o.split("\n")] for o in ocr[1:]]
    flat = " " + " ".join(w for _, s in pieces(blocks) for w in words(s)) + " "; same_line = [{tuple(words(l)) for l in o.split("\n")} for o in ocr[1:]]
    for l in ocr[0].split("\n"):
        if re.search(r"\S@\S|www\.|https?:", l): continue                       # contact lines are often half Hindi
        lw = tuple(words(l))
        if 3 <= len(lw) and 2 <= len(set(big(l))) < 5 and {"of", "the", "to", "for", "and", "with", "by", "in"} & set(lw) and all(len(w) > 1 for w in lw) and all(lw in x for x in same_line) and " " + " ".join(lw) + " " not in flat and sum(w in have for w in big(l)) < len(big(l)): out.append(squash(l)); continue
        ws = set(big(l))
        if len(ws) < 5 or not {"the", "of", "to", "and", "for", "in", "is", "be", "by", "on", "with", "from", "will", "shall", "are"} & set(words(l)) or sum(w in ("the", "of", "to", "and", "for", "in", "is", "be", "by", "on", "with", "from", "will", "shall", "are", "a", "an", "at") for w in words(l)) < 2 and len(ws) < 8 or sum(w in have for w in ws) >= 0.5 * len(ws): continue
        if all(any(len(ws & x) >= 0.7 * len(ws) for x in o) for o in others): out.append(squash(l))
    return out
MARK = re.compile(r"^\W{0,3}?(\(?(?:\d{1,3}|[a-zA-Z]|[ivxIVX]{1,5})[.)])\s*(?=\S)(.*)")
def list_marks(blocks, ocr):
    """The numbers printed before list items: (iv), 2., (a). Patram drops them, and a list renumbered from 1 would misname a clause."""
    seen = []
    for o in ocr:
        d = {}
        for l in o.split("\n"):
            m = MARK.match(l.strip())
            if m and len(words(m[2])) >= 2: d.setdefault(tuple(words(m[2])[:4]), []).append(m[1])
        seen.append(d)
    for b in blocks:
        if b["t"] not in ("ul", "ol"): continue
        for i, s in enumerate(b["items"]):
            if MARK.match(s): continue
            w = words(s)[:4]; got = set()
            for d in seen:
                hit = {x for x in d.get(tuple(w), [])} or {x for k, v in d.items() if len(set(v)) == 1 and len(k) == len(w) and sum(a == c for a, c in zip(k, w)) >= max(2, len(w) - 1) for x in v}
                if len(hit) == 1: got |= hit
            if len(got) == 1: b["marks"][i] = got.pop()
        for d in set(b["depth"]):          # a), _, c): the gap is certain when every mark that was read fits one run of letters
            at = [i for i, x in enumerate(b["depth"]) if x == d]; got = [(k, re.fullmatch(r"(\(?)([a-z])([.)])", b["marks"][i])) for k, i in enumerate(at) if b["marks"][i]]
            if len(got) >= 2 and len(got) < len(at) and d == 0 and all(m for _, m in got) and len({(ord(m[2]) - k, m[1], m[3]) for k, m in got}) == 1:
                k, m = got[0]
                for q, i in enumerate(at):
                    c = ord(m[2]) - k + q
                    if 97 <= c <= 122: b["marks"][i] = m[1] + chr(c) + m[3]
        b["bullets"] = bool(ocr) and not any(b["marks"]) and b["start"] == 1      # no number was seen beside any item, so none is invented
def list_html(b, item):
    """Real numbered list when the printed numbers run 2, 3, 4; otherwise the printed marks are kept as text."""
    top = [i for i, d in enumerate(b["depth"]) if d == 0]; m = [b["marks"][i] for i in top]
    nums = [int(re.sub(r"\D", "", x)) if x and re.fullmatch(r"\d+\.", x) else None for x in m]; off = {n - k for k, n in enumerate(nums) if n is not None}
    plain = all(x is None or n is not None for x, n in zip(m, nums)) and len(off) <= 1; start = off.pop() if plain and off else b["start"]
    if plain and ((b["t"] == "ol" and not b.get("bullets")) or any(m)) and start >= 1: tag, attr = "ol", f' start="{start}"' if start != 1 else ""
    elif any(m): tag, attr = "ul", ' role="list" class="marks"'
    else: tag, attr = "ul", ""
    def run(i, d):          # items of depth d from i on
        out = ""
        while i < len(b["items"]) and b["depth"][i] >= d:
            if b["depth"][i] > d: i += 1; continue
            mk = b["marks"][i]; body = (esc(mk) + " " if mk and (d or "marks" in attr) else "") + item(i); j = i + 1; sub = ""
            if j < len(b["items"]) and b["depth"][j] > d:
                e = j
                while e < len(b["items"]) and b["depth"][e] > d: e += 1
                has = any(b["marks"][k] for k in range(j, e)); sub, _ = run(j, b["depth"][j]); sub = f'<ul{" role=" + chr(34) + "list" + chr(34) + " class=" + chr(34) + "marks" + chr(34) if has else ""}>{sub}</ul>'; j = e
            lang = ' lang="hi"' if len(HINDI.findall(b["items"][i])) > len(re.findall("[A-Za-z]", b["items"][i])) else ""
            out += f"<li{lang}>{body}{sub}</li>"; i = j
        return out, i
    return f"<{tag}{attr}>{run(0, 0)[0]}</{tag}>"
def fix_spacing(blocks, ocr):
    """Rejoin short names in capitals that Patram split ('NCP CR') when the second reading only ever has them joined. Spacing only,
    no letters change. Long ones are left alone: there it is usually OCR that lost the space ('SOCIALSCIENCE')."""
    joined = set(re.findall(r"\b[A-Z]{4,7}\b", " ".join(ocr))); allo = " ".join(ocr); n = 0
    def f(s):
        def g(m):
            nonlocal n
            if m[1] + m[2] in joined and m[0] not in allo: n += 1; return m[1] + m[2]
            return m[0]
        return re.sub(r"\b([A-Z]{2,}) ([A-Z]{2,})\b", g, s)
    for b in blocks:
        if "text" in b: b["text"] = f(b["text"])
        if "items" in b: b["items"] = [f(x) for x in b["items"]]
        for row in b.get("grid", []):
            for x in row: x["text"] = f(x["text"])
    return n

# ---------------------------------------------------------------- 4. accessible page
CSS = "body{max-width:46rem;margin:1.5rem auto;padding:0 1rem;font:1.1rem/1.6 system-ui,sans-serif;color:#111;background:#fff;overflow-wrap:anywhere}table{border-collapse:collapse;margin:1rem 0;overflow-wrap:normal}th,td{border:1px solid #555;padding:.4rem .6rem;text-align:left;vertical-align:top}caption{text-align:left;font-weight:700;padding:.3rem 0}mark{background:#ffe58a;color:#111}.check{border:2px solid #111;padding:.5rem 1rem;margin:1rem 0}.scroll{overflow-x:auto}.marks{list-style:none;padding-left:1.5rem}"
esc = html.escape
def show(kind, v):
    if kind == "date": return f"{v[0]:02d}.{v[1]:02d}" + (f".{v[2]}" if v[2] else "")
    if kind == "time": return f"{v[0]}:{v[1]:02d} {v[2].upper()}M"
    return f"₹{v}" if kind == "amount" else str(v)
UNCLEAR = lambda other="": f"(unclear, second reading says {esc(other)})" if other else "(unclear, please confirm)"
UNCLEAR_RX = re.compile(r"\((?:unclear, second reading says [^()]*|unclear, please confirm)\)")
def first_id(cells, i): return "" if any(f'id="{i}"' in c for c in cells) else f' id="{i}"'
def page_name(blocks, title=None):
    H = [b for b in blocks if b["t"] == "h" and b["level"] == 1]
    cap = next((b["caption"] for b in blocks if b["t"] == "table" and b["caption"]), None)
    return title or (SUBJECT.sub("", H[0]["text"]) if H else cap or "Scanned notice page (no title on this page)"), bool(H)
def parts(blocks, chk, hand, images, pre="", shift=0):
    """One page as HTML parts: [(html, is the page title)], and the list of things to check."""
    ids, fl = {}, {}; spans, items, tables = find_values(blocks, pre)
    for n, f in enumerate(chk["unclear"], 1): fl.setdefault(f["where"], []).append((f["start"], f["end"], f"{pre}check-{n}")); ids[f"{pre}check-{n}"] = f
    rows = {(f["block"], f["row"]): (i, f) for i, f in enumerate(chk["rows"], 1)}
    for n, f in enumerate(chk.get("meaning", []), 1): fl.setdefault(f["where"], []).append((f["start"], f["end"], f"{pre}words-{n}")); ids[f"{pre}words-{n}"] = f
    def body(where, s, first=True):
        out, p = "", 0; M = fl.get(where, [])
        for st, en, i in sorted(M + [v for v in (spans.get(where, []) if first else []) if not any(v[0] < e and a < v[1] for a, e, _ in M)]):
            a = f' id="{i}"' if first else ""
            if i not in ids: out += esc(s[p:st]) + f"<span{a}>{esc(s[st:en])}</span>"; p = en; continue
            out += esc(s[p:st]) + f"<mark{a}>{esc(s[st:en])} {UNCLEAR(ids[i].get('other'))}</mark>"; p = en
        return out + esc(s[p:])
    lang = lambda s: ' lang="hi"' if len(HINDI.findall(s)) > len(re.findall("[A-Za-z]", s)) else ""
    o = []
    note = []
    for i, f in ids.items():
        if "short" in f: note.append(f'<li><a href="#{i}">{esc(plain(f["short"]))}</a>: ' + (f'the second reading says “{esc(f["other"])}”. This changes the meaning.' if f["other"] else f'the day and the date do not fit together. This date is a {f["day"]}. The mistake may be in the notice itself.' if f.get("day") else "the second reading did not see this sentence. It may not be on the scan.") + "</li>"); continue
        note.append(f'<li><a href="#{i}">{esc(f["text"])}</a>: {("second reading says " + esc(f["other"])) if f.get("other") else esc(f["why"])}.</li>')
    for i, f in rows.values(): note.append(f'<li><a href="#{pre}row-{i}">{esc(f["label"])}</a>: the {f["kind"]} may be wrong. ' + (f'“{esc(f["merged"])}” was copied from the row above, because the table was not clear here.' if f.get("merged") else f'The table was not clear here, and the row above has “{esc(f["edge"])}”.' if f.get("edge") else f'The second reading of this line is “{esc(f["other"])}”.' if f["other"] else "The second reading did not find it beside this row.") + "</li>")
    labels = {(f["block"], f["row"], f["col"]): (i, f) for i, f in enumerate(chk.get("labels", []), 1)}
    for i, f in labels.values(): note.append(f'<li><a href="#{pre}label-{i}">{esc(f["label"])}</a>: the label “{esc(f["text"])}” may be wrong for this row. ' + (f'The row itself says “{esc(f["says"])}”.' if f["says"] else "The second reading did not find this label, so another label may be printed here.") + "</li>")
    for x in chk.get("crossed", []): note.append(f"<li>“{esc(x)}” looks crossed out by hand on the scan, so it may no longer apply. Patram can mark a few words too many or too few here.</li>")
    for k, v in chk["missing"]: note.append(f"<li>{esc(show(k, v))}: the second reading found this {k} on the scan, but it is missing here.</li>")
    if chk.get("cut"): note.insert(0, "<li>This page was too long to read in one go. Text near the end may be missing.</li>")
    for l in chk.get("left_out", []): note.append(f"<li>This printed line may be missing here: “{esc(l)}”.</li>")
    lost = [w for w in chk.get("gaps", []) if w not in " ".join(chk.get("left_out", [])).lower()]
    if lost: note.append("<li>Some printed text is missing here. The second reading saw these words, which are not on this page: " + esc(", ".join(lost[:12])) + ".</li>")
    if chk.get("repeats"): note.append("<li>A column or a repeated entry may be missing here. The second reading saw these words again and again, but this page hardly has them: " + esc(", ".join(chk["repeats"][:12])) + ".</li>")
    if chk.get("added"): note.append(f'<li><a href="#{pre}added">Some text was left out at first</a>. It was read separately and is at the end of the page, not in its printed place.</li>')
    if hand: note.append(f"<li>{len(hand)} handwritten or unreadable mark{'s' if len(hand) > 1 else ''} left out.</li>")
    for bi, b in enumerate(blocks):
        if b["t"] == "h":
            lv = min(6, b["level"] + shift); own = f' id="{pre}added"' if b.get("added") else ""; o.append(f'<h{lv}{own}{lang(b["text"])}>{body((bi, None), b["text"])}</h{lv}>')
            if b["level"] == 1: o[-1] += TITLE_END
        elif b["t"] == "p": o.append("<p>[Handwritten mark, not read]</p>" if b.get("hand") else f'<p{lang(b["text"])}>{body((bi, None), b["text"])}</p>')
        elif b["t"] in ("ul", "ol"): o.append(list_html(b, lambda i: body((bi, i), b["items"][i])))
        else:
            for i, s in enumerate(b["notes"]): o.append(f'<p>{body((bi, ("note", i)), s)}</p>')
            g, w = b["grid"], len(b["grid"][0])
            nt = sum(x["t"] == "table" for x in blocks[:bi + 1]); t = [f'<div class="scroll" role="region" tabindex="0" id="{pre}table-{nt}" aria-label="Table {nt}{" on page " + pre[1:-1] if pre else ""}"><table>']
            if b["caption"]: t.append(f'<caption>{body((bi, "cap"), b["caption"])}</caption>')
            if b["header"]: t.append("<thead><tr>" + "".join(f'<th scope="col">{body((bi, (0, c)), x["text"])}</th>' for c, x in enumerate(g[0])) + "</tr></thead>")
            t.append("<tbody>")
            for r, row in enumerate(g):
                if r == 0 and b["header"]: continue
                if r in b["sections"]:
                    t.append(("</tbody><tbody>" if t[-1] != "<tbody>" else "") + f'<tr><th scope="rowgroup" colspan="{w}">{body((bi, (r, 0)), row[0]["text"])}</th></tr>'); continue
                if row[0].get("blank"): t.append(f'<tr><td colspan="{w}">[Blank, to be filled in]</td></tr>'); continue
                rf = rows.get((bi, r)); cells = []
                for c, x in enumerate(row):
                    if x.get("cont") and not x.get("repeat"): continue
                    if x.get("cont"): continue
                    src = next(((bi, (q, c)) for q in range(r, -1, -1) if not g[q][c].get("repeat")), None) if x.get("repeat") else (bi, (r, c))
                    s = body(src, x["text"], not x.get("repeat"))
                    if (bi, r, c) in labels: s = f'<mark id="{pre}label-{labels[bi, r, c][0]}">{esc(x["text"])} {UNCLEAR()}</mark>'
                    if rf and (c == rf[1]["col"] if rf[1].get("edge") else any(k == rf[1]["kind"] for *_, k, _ in values(x["text"])) if not rf[1].get("merged") else x.get("guess")): s = f'<mark{first_id(cells, f"{pre}row-{rf[0]}")}>{esc(x["text"])} {UNCLEAR()}</mark>'
                    tag = "th" if c == b["rowhead"] else "td"; sp = f' colspan="{x["span"]}"' if x["span"] > 1 else ""
                    cells.append(f'<{tag}{" scope=" + chr(34) + "row" + chr(34) if tag == "th" else ""}{sp}{lang(x["text"])}>{s}</{tag}>')
                t.append("<tr>" + "".join(cells) + "</tr>")
            o.append("".join(t) + "</tbody></table></div>")
    doubt = {i: next(k for a, e, k in fl[w] if a < en and st < e) for i, _, w, st, en in items if any(a < en and st < e for a, e, _ in fl.get(w, []))}
    return o, note, (pre, items, tables, doubt)
TITLE_END = "<!--title-->"
CUE = re.compile(r"last date|due date|deadline|closing|latest by|not later than|on or before|\b(?:before|by|till|until|upto|up to)\b|extended|without late fee", re.I)
def find_values(blocks, pre=""):
    """The places outside tables that hold a date, time or amount, quoted as they stand on the page. Those beside words such as "last date" come first, the notice's own
    date last. It quotes and never says what a date is for: a list that did (key facts) was wrong too often. Returns (spans {where: [(start, end, id)]}, [(id, quote, where, start, end)], tables)."""
    spans, items, tables, nt = {}, [], [], 0
    for bi, b in enumerate(blocks):
        if b["t"] == "table":
            nt += 1
            if any(k in ("date", "time", "amount") for row in b["grid"] for x in row for _, _, k, _ in values(x["text"])): tables.append(nt)
    for w, s in pieces(blocks):
        if blocks[w[0]]["t"] == "table" or blocks[w[0]].get("hand"): continue
        V = [(a, e) for a, e, k, _ in values(s) if k in ("date", "time", "amount")]
        for x, y in meaning.sentences(s):
            v = [(a, e) for a, e in V if x <= a < y]
            if not v: continue
            i = f"{pre}value-{len(items) + 1}"; before, after = s[x:v[0][0]].split(), s[v[-1][1]:y].split()
            q = squash(("... " if len(before) > 10 else "") + " ".join(before[-10:]) + " " + s[v[0][0]:v[-1][1]] + ("" if not s[v[-1][1]:v[-1][1] + 1].strip() else "\0") + " " + " ".join(after[:5]) + (" ..." if len(after) > 5 else "")).replace("\0 ", "")
            rank = 0 if CUE.search(s[x:y]) else 2 if re.search(r"\bdated?\b", " ".join(before[-3:]), re.I) or len(before) + len(after) < 2 else 1
            spans.setdefault(w, []).append((v[0][0], v[0][1], i)); items.append((rank, i, q, w, v[0][0], v[0][1]))
    return spans, [x[1:] for x in sorted(items, key=lambda x: x[0])], tables
MOST = 12
def value_list(groups):
    """groups: [(page label or "", id prefix, items, tables, ids of doubtful places)]. The list goes to the end of the page; a link at the top leads to it."""
    out = ""
    for lab, pre, items, tables, doubt in groups:
        li = [f'<li><a href="#{doubt.get(i, i)}">{esc(plain(q))}</a>{" (please confirm)" if i in doubt else ""}</li>' for i, q, *_ in items[:MOST]] + ([f"<li>{len(items) - MOST} more places are not listed.</li>"] if len(items) > MOST else []) + [f'<li><a href="#{pre}table-{n}">Table {n}</a> also holds dates, times or amounts.</li>' for n in tables]
        if li: out += (f"<h3>{esc(lab)}</h3>" if lab else "") + f"<ul>{''.join(li)}</ul>"
    return out and f'<section class="check" aria-labelledby="dates"><h2 id="dates">Dates, times and amounts</h2><p>Quoted from the page, deadlines first where the words show one.</p>{out}</section>'
def check_box(chks, notes, images, hindi, values=""):
    """(top, end). The top says in a few seconds what was double-checked and leads to the rest, because a screen reader speaks it before the notice itself. notes: [(page label or "", [li])]"""
    n = sum(len(x) for _, x in notes); done, tot = sum(c["confirmed"] for c in chks), sum(c["checked"] for c in chks); none = [c for c in chks if not c["second_reading"]]
    lost = any(c["missing"] or c.get("left_out") or c.get("gaps") or c.get("repeats") or c.get("cut") for c in chks)
    if len(none) == len(chks): head = "No second reading was available, so nothing on this page has been double-checked."
    else: head = f"{done} of {tot} dates, amounts and numbers matched a second reading." + (" Some text may be missing." if lost else "") + (f" {len(none)} page{'s' if len(none) > 1 else ''} had no second reading." if none else "")
    head += (f' <a href="#confirm">{n} thing{"s" if n > 1 else ""} to confirm</a>.' if n else "") + (' <a href="#dates">List of dates and amounts</a>.' if values else "")
    lst = "".join((f"<h3>{esc(l)}</h3>" if l else "") + f"<ul>{''.join(x)}</ul>" for l, x in notes if x)
    more = [] if len(none) == len(chks) else ["Dates, times, amounts, numbers and email addresses were compared with a second reading of the scan." + (" This file also holds real text, and the page was checked against it." if any(c.get("file_text") for c in chks) else "") + " A mistake in other words, a short line or a table cell can still go unnoticed."]
    if images: more.append(f"{images} logo{'s' if images > 1 else ''} or signature image{'s' if images > 1 else ''} not described.")
    if hindi: more.append("Hindi text was not double-checked.")
    end = '<section class="check" aria-labelledby="confirm"><h2 id="confirm">About this reading</h2>' + (f"<p>Please confirm these before you rely on them:</p>{lst}" if n else "") + "".join(f"<p>{x}</p>" for x in more) + "</section>"
    return f'<section class="check" aria-labelledby="chk"><h2 id="chk">Reading check</h2><p>{head}</p></section>', values + ("\n" if values else "") + end
def shell(name, body, lang="en-IN"):
    name = plain(name); body = body.replace(OPEN, "[crossed out by hand on the scan: ").replace(SHUT, "]")
    return f'<!DOCTYPE html>\n<html lang="{lang}">\n<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(name)}</title><style>{CSS}</style></head>\n<body>\n<main>\n{body}\n</main>\n</body>\n</html>\n'
has_hindi = lambda blocks: any(HINDI.search(s) for _, s in pieces(blocks))
def render(blocks, chk, hand, images, title=None):
    name, own = page_name(blocks, title); o, note, vals = parts(blocks, chk, hand, images); box, end = check_box([chk], [("", note)], images, has_hindi(blocks), value_list([("", *vals)]))
    body = "\n".join(o) + "\n" + end
    body = body.replace(TITLE_END, "\n" + box, 1) if own else f"<h1>{esc(name)}</h1>\n{box}\n{body}"
    return shell(name, body)
def render_document(pages, title=None):
    """Several converted pages as one accessible document. A page that could not be read is said so, never skipped.
    pages: results of convert(), or {"error": "..."}"""
    good = [p for p in pages if "blocks" in p]
    if len(pages) == 1 and good: return render(good[0]["blocks"], good[0]["report"], good[0]["report"]["handwriting"], good[0]["report"]["images"], title)
    name = title or next((page_name(p["blocks"])[0] for p in good if page_name(p["blocks"])[1]), None) or (page_name(good[0]["blocks"])[0] if good else "Document could not be read")
    out, notes, vals = [], [], []
    for n, p in enumerate(pages, 1):
        lab = f"Page {n} of {len(pages)}"
        out.append(f'<section aria-labelledby="p{n}"><h2 id="p{n}">{lab}</h2>')
        if "blocks" not in p: out.append(f'<p class="check">{esc(p["error"])}</p></section>'); notes.append((lab, [f'<li><a href="#p{n}">This page could not be read.</a></li>'])); continue
        c = p["report"]; o, note, v = parts(p["blocks"], c, c["handwriting"], c["images"], f"p{n}-", 2 if page_name(p["blocks"])[1] else 1)
        out.append("\n".join(o).replace(TITLE_END, "") + "</section>"); notes.append((lab, note)); vals.append((lab, *v))
    box, end = check_box([p["report"] for p in good], notes, sum(p["report"]["images"] for p in good), any(has_hindi(p["blocks"]) for p in good), value_list(vals)) if good else ("", "")
    nav = '<nav aria-label="Pages"><ul>' + "".join(f'<li><a href="#p{n}">Page {n}</a></li>' for n in range(1, len(pages) + 1)) + "</ul></nav>"
    return shell(name, f"<h1>{esc(name)}</h1>\n{box}\n{nav}\n" + "\n".join(out) + "\n" + end)

def convert(patram_html, ocr=(), title=None, boxes=(), cut=False, extra=(), added="", file_text=False):
    """added: HTML of text that Patram left out at first and read when asked for it alone. It goes under its own heading at the end."""
    ocr = list(ocr); blocks, images = to_blocks(patram_html)
    joined = fix_spacing(blocks, ocr); list_marks(blocks, ocr)
    for b in blocks:
        if b["t"] == "table": shape_table(b)
    hand = handwriting(blocks, ocr); add_headings(blocks)
    for b in blocks:
        if b.get("hand") and b["t"] == "h": b["t"] = "p"
    if added: blocks += [{"t": "h", "level": 2, "text": "Text that was left out at first", "added": True}] + to_blocks(added)[0]
    skip = {i for i, b in enumerate(blocks) if b.get("hand")}
    chk = cross_check([dict(b, text="") if i in skip else b for i, b in enumerate(blocks)], ocr, boxes, extra)
    chk.update(file_text=file_text, cut=cut, left_out=left_out(blocks, ocr), added=bool(added))
    mine = " ".join(x for _, x in pieces(blocks)); chk["gaps"] = gaps.find_gaps(mine, ocr + list(extra)); chk["repeats"] = gaps.find_repeats(mine, ocr + list(extra)); chk["meaning"] = meaning_check(blocks, ocr + list(extra), skip, chk)
    chk["crossed"] = [squash(x) for _, t in pieces(blocks) for x in CROSSED.findall(t) if squash(x)]
    return {"html": render(blocks, chk, hand, images, title), "blocks": blocks, "report": dict(chk, handwriting=hand, images=images, rejoined=joined)}
