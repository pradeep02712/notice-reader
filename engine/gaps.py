"""Text that is printed on the page but missing from our page.

Patram sometimes leaves out a whole box of a colourful page without a word. The other checks compare what IS on our page, so they cannot see this.
Here every OCR reading, even the one of the cleaned picture, may point at a gap: a word counts as left out when it is an ordinary English word,
stands in a line that reads like English (a Hindi letterhead read as gibberish does not), and nothing like it is on our page.
One such word in one reading proves nothing, so a page is only marked when two readings agree on two words, or one reading has two."""
import collections, difflib, re
try:
    from spellchecker import SpellChecker
    FREQ = SpellChecker(distance=1).word_frequency
except ImportError: FREQ = None          # without the word list this check is off, and the page says so
SHARE, NEAR, MIN = .75, .8, 5
EMBLEM = {"digital", "india", "power", "empower", "scanned", "scanner"}          # not part of the notice: the logo "Digital India - Power To Empower" and stamps such as "Scanned with OKEN Scanner"
WORD = re.compile(r"[A-Z]?[a-z]+|[A-Z]+")
def english(line, mine):
    """Does this line read like English? Most of its longer words must be real ones."""
    w = [re.sub(r"^\W+|\W+$", "", x) for x in re.findall(r"[^\s|]+", line)]; w = [x for x in w if re.search("[A-Za-z]", x)]; big = [x for x in w if len(x) > 2]
    good = [x for x in big if WORD.fullmatch(x) and (FREQ[x.lower()] >= 1000 or x.lower() in mine)]
    return w if big and len(good) / len(big) >= SHARE and len(w) <= 3 * len(big) else []
def find_gaps(text, readings):
    """text: all text of our page. readings: every OCR reading. Returns the left-out words, in printed order, or []."""
    if FREQ is None: return []
    mine = set(re.findall(r"[a-z]{3,}", text.lower())); glued = "".join(re.findall("[a-z]", text.lower())); memo = {}
    def lost(w):
        if w not in memo: memo[w] = len(w) >= MIN and w not in EMBLEM and FREQ[w] >= 50 and w not in glued and not difflib.get_close_matches(w, mine, 1, NEAR)
        return memo[w]
    S = []
    for t in readings:
        s = {}
        for l in (t or "").split("\n"):
            for x in english(l, mine):
                if WORD.fullmatch(x) and lost(x.lower()): s.setdefault(x.lower())
        S.append(list(s))
    best = max(S, key=len, default=[])
    both = [w for w in dict.fromkeys(w for s in S for w in s) if sum(w in s for s in S) > 1]
    if len(both) < 2 and len(best) < 2: return []
    return both if len(both) >= 2 else best
def find_repeats(text, readings):
    """A lost column: the same word, such as "Member" beside each name, stands on the page again and again but hardly at all on ours. find_gaps cannot see this when
    the word, or a longer form of it, also stands elsewhere. A word counts when two readings have it three times or more and our page less than half as often."""
    if FREQ is None: return []
    glued = "".join(re.findall("[a-z]", text.lower())); C = [collections.Counter(re.findall(r"[a-z]{4,}", (t or "").lower())) for t in readings]
    seen = {w: sorted((c[w] for c in C), reverse=True)[1] for w in dict.fromkeys(w for c in C for w in c)} if len(C) > 1 else {}
    return [w for w, k in seen.items() if k >= 3 and FREQ[w] >= 50 and w not in EMBLEM and 2 * glued.count(w) < k]
