"""Key facts first: what the notice asks, by when, how much and where. Patram picks them out in one short answer and may say "Not stated".
No fact is taken on trust: every date, time, amount, number and e-mail address must be found by the second reading, and the words must be printed on the page."""
import html, json, re, engine
FIELDS = [("what_it_is", "What it is"), ("issued_by", "Issued by"), ("for_whom", "For whom"), ("what_to_do", "What to do"), ("last_date", "Last date"), ("time", "Time"), ("fee_or_amount", "Fee or amount"), ("where_or_website", "Place or website"), ("contact", "Contact")]
ASK = {"what_it_is": "subject or title of the notice", "issued_by": "name of the office or body that issued it, never a date or a file number", "for_whom": "who must read or act", "what_to_do": "the action asked for, in one sentence", "last_date": "the date by which the reader must act, never the date of the notice itself", "time": "time of the event or deadline", "fee_or_amount": "amount to pay or receive", "where_or_website": "place or website", "contact": "phone or e-mail"}
PROMPT = "Read only what a reader must know to act on this notice. Reply with one flat JSON object with these keys: " + "; ".join(f"{k} ({ASK[k]})" for k, _ in FIELDS) + ". Copy each value exactly as printed on the page, as short as possible. If the page does not print it, write \"Not stated\". If it is printed but cannot be read, write \"Unreadable\". Do not guess."
NONE = re.compile(r"^\W*(not (?:stated|mentioned|given|specified|applicable|available|provided|printed)|none|null|n/?a|nil|unknown)?\W*$", re.I)
def parse(raw):
    """Patram's answer -> {key: value}. A broken or cut answer gives the fields that are complete, never a guess."""
    raw = re.sub(r"<think>.*?(</think>|$)", "", raw or "", flags=re.S); m = re.search(r"\{.*\}", raw, re.S); d = None
    if m:
        try: d = json.loads(m[0])
        except ValueError: pass
    if not isinstance(d, dict): d = {k: v for k, v in re.findall(r'"(\w+)"\s*:\s*"((?:[^"\\]|\\.)*)"', raw)}
    def flat(v):
        if isinstance(v, dict): v = v.get("value", v)
        if isinstance(v, dict): v = "; ".join(f"{a}: {flat(b)}" for a, b in v.items() if flat(b))
        if isinstance(v, (list, tuple)): v = "; ".join(filter(None, map(flat, v)))
        return engine.squash(re.sub(r"<[^>]*>", " ", str(v))) if v not in (None, False, True) else ""
    return {k: flat(d[k]) for k, _ in FIELDS if k in d}
DUE = re.compile(r"last (?:date|day)|on or before|not later|latest|deadline|due date|extend|clos(?:e|es|ing)|\b(?:before|till|until|up ?to|within|valid)\b|\bby\b.{0,20}$|\d{4}\W*(?:\(.{0,20}\)\W*)?(?:to|-|–)\W*$", re.I | re.S)
OWN = re.compile(r"\bdated?\b\W*(?:the\W*)?$", re.I)          # "Dated 05.11.2026" is the date of a notice, not a last date
BODY = re.compile(r"\b(?:board|ministry|department|directorate|division|commission|council|university|college|school|institut\w*|academy|society|trust|authority|agency|corporation|committee|office|officer|registrar|director|secretary|controller|commissioner|magistrate|principal|government|govt|services|centre|center|cell|bank|court|hospital|union|association|foundation|mission|nigam|parishad|sangathan|samiti|vidyalaya)\b", re.I)
CLOCK = re.compile(r"\d\W*(?:[ap]\W?m\b|hrs|hours|o.?clock)|\d[:.]\d\d|\b(?:noon|midnight)\b", re.I)
SPAN = re.compile(r"\b\d+\W*(?:\([a-z -]+\)\W*)?(?:working\W*)?(?:days?|weeks?|months?)\b", re.I)
places = lambda v, text: list(re.finditer(r"\W*".join(map(re.escape, re.findall(r"\w+", v))) or r"(?!)", text, re.I))
def due(text, at, back=120):
    """Do the words printed before this place say that a last date follows?"""
    before = text[max(0, at - back):at]; return bool(DUE.search(before)) and not OWN.search(before[-20:])
def copied(v, text):
    """Is this printed only in a "Copy to ..." line? Such a line is about office papers, not about the reader."""
    p = places(v, text); return bool(re.match(r"\W*copy to\b", v, re.I)) or bool(p) and all(re.search(r"\bcopy to\b", text[max(0, m.start() - 40):m.start()], re.I) for m in p)
def dates(text): return [(a, b, v) for a, b, k, v in engine.values(text) if k == "date"]
def subject(text):
    m = re.search(r"^\W*sub(?:ject)?\s*[:.-]+\s*(\S.{9,})$", text, re.I | re.M); return engine.squash(m[1])[:300] if m else ""
def judge(ans, text, second):
    """[(label, value, state)]. ok: printed and double-checked. unclear: show it, ask to confirm. absent: nothing usable. unreadable.
    text: the page, one piece a line. The rules below only drop or mark an answer, or add words printed on the page; none invents one."""
    have = set(engine.words(text)); seen = set(w for o in second for w in engine.words(o or "")); out = []; D = dates(text); last = dates(ans.get("last_date") or "")
    for k, label in FIELDS:
        v = ans.get(k); more = ""
        if v is None: continue
        if k == "what_it_is" and not re.search(r"[a-z]{5}", re.sub(r"reminder|circular|notice|notification|order|office|memorandum|annexure|appendix|public|press|release|stated|unreadable", "", v.lower())) and subject(text): v = subject(text)          # "Reminder-6" says nothing; the printed subject does
        if re.match(r"^\W*(unreadable|illegible|unclear)\b", v, re.I): out.append((label, "", "unreadable")); continue
        if NONE.match(v) or k in ("for_whom", "what_to_do") and copied(v, text) or k == "time" and not CLOCK.search(v) or k == "fee_or_amount" and not re.search(r"\d|\bfree\b|\bno fee", v, re.I) or k == "last_date" and not (last or SPAN.search(v)): out.append((label, "", "absent")); continue
        c = engine.cross_check([{"t": "p", "text": v}], second) if second else {"unclear": [], "second_reading": False}
        w = [x for x in engine.words(v) if len(x) > 2]; sure = bool(second) and not c["unclear"] and sum(x in have or x in seen for x in w) >= .8 * len(w)
        if k == "issued_by": sure = sure and bool(BODY.search(v) or re.fullmatch(r"\W*[A-Z]{2,8}\W*", v)) and not re.search(r"\d{4}(?!\d)", v)          # a date, a file number or a scheme is not an office
        if k == "last_date":
            sure = sure and any(due(text, m.start()) for m in places(v, text)) or sure and any(engine.same("date", x[2], y[2]) and due(text, y[0]) for x in last for y in D)
            if any(due(text, a, 60) and not any(engine.same("date", d, x[2]) for x in last) for a, _, d in D): more, sure = " (this page gives other deadlines too)", False          # which one is the reader's? Only the reader can tell
        if k == "time" and last:          # a time printed beside another date must not be taken for the time of the last date
            near = [min(D, key=lambda d: min(abs(d[0] - m.end()), abs(m.start() - d[1])), default=None) for m in places(v, text)]
            if near and all(near) and not any(engine.same("date", n[2], x[2]) for n in near for x in last): more = f" (printed beside {text[near[0][0]:near[0][1]]})"
        out.append((label, v + more, "ok" if sure else "unclear"))
    return out
def section(rows, page=""):
    """The first section of the page. Facts that Patram did not find are named, so that the reader knows what to look for."""
    show = [r for r in rows if r[2] in ("ok", "unclear", "unreadable")]
    if not any(r[2] in ("ok", "unclear") for r in show): return ""
    esc = html.escape; li = "".join(f"<li><strong>{esc(l)}:</strong> " + ("printed, but not readable" if s == "unreadable" else f"<mark>{esc(v)} (unclear, please confirm)</mark>" if s == "unclear" else esc(v)) + "</li>" for l, v, s in show)
    gone = [l.lower() for l, _, s in rows if s == "absent"]
    return f'<section class="check facts" aria-labelledby="facts"><h2 id="facts">Key facts{esc(page)}</h2><ul>{li}</ul>' + (f"<p>Not found: {esc(', '.join(gone))}. The notice may still say it below.</p>" if gone else "") + "<p>Picked out by a computer. Check them in the notice below.</p></section>"
