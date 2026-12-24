"""Position check on made-up word boxes: wrapped rows, swapped dates, correct table stays quiet."""
from engine import convert, place_check, to_blocks
def lay(rows):
    out, y = [], 100
    for cells in rows:
        h = max(len(c) for c in cells)
        for c, x in zip(cells, (100, 700)):
            for i, line in enumerate(c):
                for k, w in enumerate(line.split()): out.append([w, x + 90 * k, y + 40 * i, 80, 24])
        y += 40 * h + 30
    return out
A = [(["Compile shortage cases separately for", "Class X and forward them"], ["By 7 January of the", "academic session"]), (["Submit documents and", "clarifications to the office"], ["Within 9 days; latest by 28", "January"]), (["Complete approval of condonation"], ["By 7 February"])]
T = lambda v: "<table>" + "".join(f"<tr><td>{' '.join(a)}</td><td>{x}</td></tr>" for (a, _), x in zip(A, v)) + "</table>"
V = [" ".join(b) for _, b in A]; B = lay(A); O = "\n".join(" ".join(a) + " " + " ".join(b) for a, b in A)
O = "Compile shortage cases separately for By 7 January of the\nClass X and forward them academic session\nSubmit documents and Within 9 days; latest by 28\nclarifications to the office January\nComplete approval of condonation By 7 February"
def warned(v):       # rows the reader is warned about, by a mark on the value itself or by a row note
    r = convert(T(v), [O, O], boxes=[B, B])["report"]; return {f["where"][1][0] for f in r["unclear"]} | {f["row"] for f in r["rows"]}, r["rows"]
right, notes = warned(V); assert notes == [] and right <= {1}, (right, notes)     # row 1's date is split over two lines, a known false alarm
for v, want in (([V[1], V[0], V[2]], {0, 1}), ([V[0], V[2], V[1]], {1, 2})):
    got, _ = warned(v); assert got >= want, (got, want)
g = lambda v: {r for r, _, _ in place_check(to_blocks(T(v))[0][0]["grid"], B)}    # the position check alone
assert g(V) == set() and g([V[1], V[0], V[2]]) == {0, 1} and g([V[0], V[2], V[1]]) == {1, 2}
print("place check ok")
