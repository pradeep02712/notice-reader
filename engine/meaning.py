"""Two mistakes that turn a notice upside down without touching any number: a lost "not", and a sentence that was never printed.

lost_words: a small word such as "not" or "unless" is on our page and not on the scan, or the other way round. It is found by its neighbours: the same words
stand on both sides of it, at least two second readings agree, and they do not have the sentence the way we do. Notices often say a thing once with "not" and once without. invented: a sentence that hardly any second reading supports, on a page they otherwise read well.
Nothing is corrected. Both only mark the place."""
import collections, datetime, difflib, re
import gaps
SMALL = set("not no never nor neither without cannot except unless only excluding ineligible invalid unable before after".split())
TOKEN = re.compile(r"\bno[.:](?=\s*[A-Z0-9])|[a-z0-9]+", re.I)          # "No." before a reference number is one token, so it is not the word "no"
AROUND = ((2, 2), (3, 1), (1, 3))          # how many words on the left and right must be the same
def toks(s): return [m[0].lower() for m in TOKEN.finditer(s)]
def _small(T, i):
    """Is T[i] a word that decides the meaning? "No" in "Ref. No. 12" is not."""
    return T[i] in SMALL and not (T[i] == "no" and (i + 1 >= len(T) or re.search(r"\d", T[i + 1]) or (i and T[i - 1] in REF)))
REF = set("ref reference letter file circular notification order sl sr serial phone mobile tel telephone fax account roll page advt cbse section room contact f s".split())
def _index(T):
    """Where each run of 4 words starts."""
    D = {}
    for i in range(len(T) - 3): D.setdefault(tuple(T[i:i + 4]), []).append(i)
    return D
def _whole(T, i):
    """The word with its neighbours, as runs of 5 words."""
    return [tuple(T[i - l:i + r + 1]) for l, r in AROUND if i >= l and i + r < len(T)]
def lost_words(texts, readings):
    """texts: the pieces of our page. Returns [{piece, start, end, says}]: characters start to end are doubtful, and the second readings have `says` there."""
    R = [toks(t) for t in readings if t and t.strip()]
    if len(R) < 2: return []
    count = lambda T, n: collections.Counter(tuple(T[i:i + n]) for i in range(len(T) - n + 1)); runs, four = [count(T, 5) for T in R], [count(T, 4) for T in R]; ours = [toks(t) for t in texts]; out = []
    mine = {n: sum((count(T, n) for T in ours), collections.Counter()) for n in (4, 5)}
    for p, s in enumerate(texts):
        M = list(TOKEN.finditer(s)); T = [m[0].lower() for m in M]; D = _index(T); own = {tuple(T[i:i + 5]) for i in range(len(T) - 4)}; votes = {}
        for k, S in enumerate(R):          # 1. they have the word, we do not (or have another word there)
            for i in range(len(S)):
                if not _small(S, i): continue
                for l, r in AROUND:
                    if i < l or i + r >= len(S): continue
                    if tuple(S[i - l:i + r + 1]) in own: break
                    a, b = S[i - l:i], S[i + 1:i + r + 1]
                    for q in D.get(tuple(a + b), []): votes.setdefault((q + l, q + l, S[i]), set()).add(k)
                    for q in range(l, len(T) - r):
                        if T[q] != S[i] and T[q - l:q] == a and T[q + 1:q + r + 1] == b: votes.setdefault((q, q + 1, S[i]), set()).add(k)
        for (a, b, w), v in votes.items():
            here = [tuple(T[a - l:b + r]) for l, r in AROUND if a >= l and b + r <= len(T)]; N = four if a == b else runs; v = {k for k in v if any(mine[len(h)][h] > N[k][h] for h in here)}
            against = sum(any(N[k][h] >= mine[len(h)][h] for h in here) for k in range(len(R)) if k not in v)
            if len(v) >= 2 and len(v) > against:
                x, y = max(0, a - 1), min(len(T), b + 1); out.append({"piece": p, "start": M[x].start(), "end": M[y - 1].end(), "says": " ".join(T[x:a] + [w] + T[b:y])})
        for i in range(len(T)):          # 2. we have the word, they do not
            if not _small(T, i) or any(w in runs[k] for w in _whole(T, i) for k in range(len(R))): continue
            v = sum(any(tuple(T[i - l:i] + T[i + 1:i + r + 1]) in four[k] for l, r in AROUND if i >= l and i + r < len(T)) for k in range(len(R)))
            if v >= 2: x, y = max(0, i - 1), min(len(T), i + 2); out.append({"piece": p, "start": M[x].start(), "end": M[y - 1].end(), "says": " ".join(T[x:i] + T[i + 1:y])})
    seen, keep = set(), []
    for f in out:
        if not any(f["piece"] == p and f["start"] < e and s < f["end"] for p, s, e in seen): seen.add((f["piece"], f["start"], f["end"])); keep.append(f)
    return keep
ROMAN = set("ii iii iv v vi vii viii ix x xi xii".split()); SHORT = set("to of in on or by is be no if as at an we it do up am pm".split())
def _real(w):
    """An ordinary word, not one that OCR made up."""
    F = gaps.FREQ; return w in ROMAN or w in SHORT or (len(w) > 2 and w.isalpha() and F is not None and F[w] >= 50)
def _between(T):
    """{(words on the left, words on the right): the words that stand between them}."""
    D = {}
    for l, r in AROUND:
        for i in range(l, len(T) - r): D.setdefault((l, *T[i - l:i], *T[i + 1:i + r + 1]), set()).add(T[i])
    return D
def swapped(texts, readings):
    """Another word than the printed one: "may" for "must", "twenty" for "thirty", "Class X" for "Class XII". Marked when at least two second readings have one and the same
    other real word between the same neighbours, and no reading has ours there. These readings must also have our word less often than we do, and theirs more often. The neighbours may stand in the next cell or paragraph. Returns the same as lost_words."""
    S = [toks(t) for t in readings if t and t.strip()]; R = [_between(t) for t in S]; N = [collections.Counter(t) for t in S]
    if len(R) < 2: return []
    A = [(p, m) for p, s in enumerate(texts) for m in TOKEN.finditer(s)]; T = [m[0].lower() for _, m in A]; mine = collections.Counter(T); out = []
    for i, w in enumerate(T):
        if not _real(w): continue
        votes = collections.Counter(); keys = [(l, *T[i - l:i], *T[i + 1:i + r + 1]) for l, r in AROUND if i >= l and i + r < len(T)]
        for D, n in zip(R, N):
            seen = set().union(*(D.get(k, ()) for k in keys))
            if w in seen: votes.clear(); break
            votes.update(x for x in seen if n[w] < mine[w] and n[x] > mine[x])          # a word that stands elsewhere on both pages equally often was not swapped, only its neighbours differ
        if len(votes) != 1: continue
        (x, n), (p, m) = votes.most_common(1)[0], A[i]
        if n < 2 or not _real(x) or w.endswith(x) or x.endswith(w): continue          # "evaluation" for "re-evaluation" is a hyphen lost at the end of a line
        y = [A[j][1] for j in (i - 1, i, i + 1) if 0 <= j < len(A) and A[j][0] == p]; out.append({"piece": p, "start": y[0].start(), "end": y[-1].end(), "says": " ".join(x if q is m else q[0] for q in y)})
    return out
DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
DAY = re.compile(r"\b(" + "|".join(DAYS) + r")\b", re.I)
def wrong_day(texts, dates):
    """A weekday beside a full date that fell on another day: one of the two is wrong, on our page or on the scan. dates(text) gives [(start, end, (day, month, year))]."""
    out = []
    for p, s in enumerate(texts):
        D = [d for d in dates(s) if d[2][2]]
        for m in DAY.finditer(s):
            near = [d for d in D if re.fullmatch(r"[\s,()\-–]*", s[m.end():d[0]] if d[0] >= m.end() else s[d[1]:m.start()])]
            if len(near) != 1: continue
            a, b, (d, mo, y) = near[0]
            try: day = datetime.date(y, mo, d).weekday()
            except ValueError: continue
            if DAYS[day] != m[0].lower(): out.append({"piece": p, "start": min(a, m.start()), "end": max(b, m.end()), "day": DAYS[day].capitalize()})
    return out
HINDI = re.compile(r"[\u0900-\u097f]")
def sentences(s):
    """(start, end) of each sentence."""
    out, a = [], 0
    for m in re.finditer(r"[.;:?!](?=\s+[A-Z(])", s): out.append((a, m.end())); a = m.end()
    return [(x + len(s[x:y]) - len(s[x:y].lstrip()), y) for x, y in out + [(a, len(s))] if s[x:y].strip()]
MIN, FEW, WELL = 5, .34, .7
def invented(texts, readings):
    """[{piece, start, end}] of sentences with at least MIN words whose neighbouring word pairs are hardly ever in a second reading. If the readings fail on this page
    in general (a blurred scan, a Hindi page), they cannot tell, and nothing is marked."""
    R = [toks(t) for t in readings if t and t.strip()]
    if not R: return []
    pairs = {(a, b) for T in R for a, b in zip(T, T[1:])}; vocab = {w for T in R for w in T}; S = []
    for p, s in enumerate(texts):
        for a, b in sentences(s):
            T = toks(s[a:b])
            if len(T) < MIN or HINDI.search(s[a:b]): continue
            S.append((p, a, b, sum(x in pairs for x in zip(T, T[1:])) / (len(T) - 1), T))
    if len(S) < 3 or sorted(x[3] for x in S)[len(S) // 2] < WELL: return []
    near = lambda w: w in vocab or bool(difflib.get_close_matches(w, vocab, 1, .8))
    return [{"piece": p, "start": a, "end": b} for p, a, b, share, T in S if share <= FEW and sum(near(w) for w in T) <= .8 * len(T)]
