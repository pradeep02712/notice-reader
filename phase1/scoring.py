import re, html
MON = {m: i+1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
def dates(s):
    """All dates in s as (day, month, year or None)."""
    s = re.sub(r"<[^>]+>|\*", "", html.unescape(s)); out = []
    for m in re.finditer(r"(?<!\d)(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(\d{4})(?!\d)", s): out.append((int(m[1]), int(m[2]), int(m[3])))
    for m in re.finditer(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)", s): out.append((int(m[3]), int(m[2]), int(m[1])))
    M = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
    for m in re.finditer(r"(?<!\d)(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:of\s+)?" + M + r"(?:,?\s*(\d{4}))?", s, re.I): out.append((int(m[1]), MON[m[2].lower()], int(m[3]) if m[3] else None))
    for m in re.finditer(r"\b" + M + r"\s+(\d{1,2})(?:st|nd|rd|th)?(?!\d)(?:,?\s*(\d{4}))?", s, re.I): out.append((int(m[2]), MON[m[1].lower()], int(m[3]) if m[3] else None))
    return out
def same(a, b): return a[:2] == b[:2] and (a[2] is None or b[2] is None or a[2] == b[2])
def norm(s): return re.sub(r"[^a-z0-9]+", " ", re.sub(r"<[^>]+>", " ", html.unescape(s)).lower()).strip()
ABSTAIN = re.compile(r"not\s*(found|stated|mentioned|given|specified|provided|available|present)|does\s*n[o']t\s*(state|mention|say|specify)|cannot be (found|determined)|no (information|mention)", re.I)
WORDS = {"three": "3", "six": "6", "fifteen": "15"}
def clean(a): return re.sub(r"<think>.*?(</think>|$)", "", a, flags=re.S).strip()
def grade(ans, exp, kind):
    """correct | wrong | abstained | review. A trap answered with a value is 'invented'."""
    a = clean(ans); ab = bool(ABSTAIN.search(a))
    if kind == "absent": return "correct" if ab else "invented"
    if ab: return "abstained"
    if kind == "date":
        e, g = dates(exp), dates(a)
        if not all(any(same(x, y) for y in g) for x in e): return "wrong"
        return "correct" if all(any(same(x, y) for x in e) for y in g) else "review"
    t = " ".join(WORDS.get(w, w) for w in norm(a).split())
    return "correct" if re.search(r"\b" + re.escape(norm(exp)) + r"\b", t) else "wrong"
def present(text, exp, kind):
    if kind == "date": g = dates(text); return all(any(same(x, y) for y in g) for x in dates(exp))
    return bool(re.search(r"\b" + re.escape(norm(exp)) + r"\b", norm(text)))
def rows_ok(text, rows):
    """Order test, usable for plain OCR text and HTML alike."""
    t = " " + norm(text) + " "; pos = []; cur = 0
    for lab, _ in rows:
        i = t.find(" " + norm(lab) + " ", cur); pos.append(i); cur = i + 1 if i >= 0 else cur
    out = []
    for k, (lab, val) in enumerate(rows):
        if pos[k] < 0: out.append(False); continue
        nxt = next((p for p in pos[k+1:] if p >= 0), pos[k] + 400)
        out.append((" " + norm(val) + " ") in t[pos[k]:nxt + 1])
    return out
def rows_struct(text, rows):
    """Strict test: label and value sit in the same <tr>. Plain OCR has no rows, so it scores 0 by design."""
    trs = [" " + norm(x) + " " for x in re.findall(r"<tr.*?</tr>", text, re.S | re.I)]
    return [any((" "+norm(l)+" ") in r and (" "+norm(v)+" ") in r for r in trs) for l, v in rows]
