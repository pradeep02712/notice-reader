"""Checks the scorer on made-up outputs: a perfect page must get full marks, broken ones must lose the right ones."""
from key import K; import score as S, html
c = lambda x: html.escape(x if isinstance(x, str) else x[1])
good = {n: (f"<h1>{c(k['title'])}</h1>" if k["title"] else "") + "".join(f"<p>{c(f)}</p>" for f in k["facts"]) + "<table>" + "".join("<tr>" + "".join(f"<td>{c(x)}</td>" for x in r) + "</tr>" for r in k["rows"]) + "</table>" for n, k in K.items()}
T, D = S.total(good, "html"); print(T); assert T["facts"] == T["facts_right"] and T["rows"] == T["rows_right"] and T["title"] == T["title_right"], [(n, d["lost"], d["bad"]) for n, d in D.items() if d["lost"] or d["bad"]]
plain = {n: "\n".join(k["facts"]) + "\n" + "\n".join(" ".join(x if isinstance(x, str) else x[1] for x in r) for r in k["rows"]) for n, k in K.items()}
P, D = S.total(plain, "text"); print(P, [(n, d["bad"][:1]) for n, d in D.items() if d["bad"]]); assert P["facts"] == P["facts_right"] and P["rows"] == P["rows_right"] and P["title_right"] == 0
E, _ = S.total({}, "html"); assert E["facts_right"] == E["rows_right"] == E["title_right"] == 0
assert S.score("t23", good["t23"].replace("30.12.2026", "20.12.2026"), "html")["lost"] == ["from 16.12.2026 to 30.12.2026 (up to 5:00 PM)"]
w = good["t08"].replace("25.07.2024", "@").replace("11.04.2024", "25.07.2024").replace("@", "11.04.2024"); assert S.score("t08", w, "html")["rows_right"] == 2      # two dates swapped
m = "<table><tr><th colspan=3>MONDAY 17 JULY, 2023</th></tr><tr><td rowspan=2>10:30 AM - 01:30 PM</td><td>041</td><td>MATHEMATICS STANDARD</td></tr><tr><td>241</td><td>MATHEMATICS BASIC</td></tr><tr><td colspan=3>TUESDAY 18 JULY, 2023</td></tr><tr><td>10:30 AM - 01:30 PM</td><td>184</td><td>ENGLISH (LANGUAGE AND LITERATURE)</td></tr></table>"
assert S.score("t31", m, "html")["rows_right"] == 3
assert S.score("t31", "MONDAY 17 JULY, 2023\n041 MATHEMATICS STANDARD\n10:30 AM - 01:30 PM\n241 MATHEMATICS BASIC", "text")["rows_right"] == 1      # OCR reads a merged time after the first row
assert not S.has("9:45", "19:45") and not S.has("304", "3047") and S.has("20th May, 2023", S.low("20 May 2023"))
q = plain["t08"].replace("25.07.2024", "@").replace("11.04.2024", "25.07.2024").replace("@", "11.04.2024"); assert S.score("t08", q, "text")["rows_right"] == 2
box = '<section class="check"><p>30.12.2026 dhricmrsts@gmail.com</p></section>'; assert S.score("t23", box, "html")["facts_right"] == 0
print("SCORER OK")
