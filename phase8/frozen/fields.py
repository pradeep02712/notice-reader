"""Patram asked for a few fields as JSON, with null for what the page does not say, and a check of every answer against the second readings of the page."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "engine")]
import engine
FIELDS = ["notice_date", "last_date", "time", "fee", "phone", "website"]
PROMPT = ('Read this notice and fill in this JSON: {"notice_date": null, "last_date": null, "time": null, "fee": null, "phone": null, "website": null}. '
          "notice_date is the date the notice was issued. last_date is the last date by which the reader must do something; if the notice sets no such date, keep null. time is a clock time. "
          "Copy each value exactly as printed. Keep null for everything the notice does not print. Never guess. Reply with the JSON only.")
flat = lambda s: re.sub(r"[\W_]+", "", re.sub(r"(\d)\s?(st|nd|rd|th)\b", r"\1", str(s).lower()))
def parse(a):
    """The first JSON object in the answer, or None."""
    m = re.search(r"\{.*?\}", a, re.S)
    try: d = json.loads(m[0]) if m else None
    except ValueError: return None
    if not isinstance(d, dict): return None
    clean = lambda v: "" if v is None or str(v).strip().lower() in ("", "null", "none", "n/a", "not stated", "not mentioned", "not specified") else " ".join(map(str, v)) if isinstance(v, list) else str(v).strip()
    return {k: clean(d.get(k)) for k in FIELDS}
def grounded(field, v, readings):
    """Is the value printed on the page, as far as a second reading can tell? Dates and times are compared as values, the rest letter by letter."""
    v = re.sub(r"(\d(?:st|nd|rd|th)),", r"\1", v); readings = [re.sub(r"(\d(?:st|nd|rd|th)),", r"\1", t) for t in readings]; V = [(k, x) for _, _, k, x in engine.values(v) if k in ("date", "time", "amount")]
    if field in ("notice_date", "last_date", "time", "fee"):
        return bool(V) and any(all(any(engine._match(k, x, k2, y) for k2, y, _ in engine._occ(t)) for k, x in V) for t in readings)          # _occ also reads a raised "st" that OCR turned into a sign
    return len(flat(v)) > 4 and any(flat(v) in flat(t) for t in readings)
def score(field, v, want):
    """right, wrong, missed or rightly silent. want: the accepted wordings, [] when the page does not say it."""
    if not v: return "missed" if want else "rightly silent"
    return "right" if any(flat(w) in flat(v) for w in want) else "wrong"
