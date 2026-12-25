"""Key facts: reading Patram's answer, checking it, showing it. Run: python test_facts.py"""
import pathlib, sys; sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / "app"), str(pathlib.Path(__file__).resolve().parents[2] / "engine")]
import reader, facts
from PIL import Image
P, J, S = facts.parse, facts.judge, facts.section
assert P('```json\n{"last_date": "18.12.2026", "time": "Not stated", "extra": "x"}\n```') == {"last_date": "18.12.2026", "time": "Not stated"}
assert P('{"issued_by": "CBSE", "last_date": "18.12.2026", "contact": "cut of') == {"issued_by": "CBSE", "last_date": "18.12.2026"}          # a cut answer
assert P("no idea") == P("") == P(None) == {} and P('{"contact": ["a@b.in", "011-1"], "fee_or_amount": {"value": "Rs. 5"}, "time": null}') == {"contact": "a@b.in; 011-1", "fee_or_amount": "Rs. 5", "time": ""}
text = "CBSE circular. Schools must upload the data by 18.12.2026. Fee Rs. 200."; two = [text, text]
r = lambda **k: {l: (v, s) for l, v, s in J(k, text, two)}
assert r(last_date="18.12.2026")["Last date"][1] == "ok" and r(last_date="19.12.2026")["Last date"][1] == "unclear"          # a wrong date is never shown as sure
assert r(what_to_do="Upload the data")["What to do"][1] == "ok" and r(what_to_do="Visit the nearest hospital")["What to do"][1] == "unclear"          # words that are not on the page
own = "Dated: 05.11.2026. Schools must upload the data by 18.12.2026."; g = lambda **k: J(k, own, [own, own])[0][2]
assert g(last_date="05.11.2026") == "unclear" and g(last_date="18.12.2026") == "ok" and g(issued_by="05.11.2026") == "unclear"          # the notice's own date is not its last date
page = "CBSE\nReminder-6\nDated: 05.11.2026\nSubject: Registration of candidates for 2026\nFee payment 16.04.2026 (around Noon) to 20.04.2026\nWith late fee up to 22.04.2026\nPM Scheme for loans\nCopy to: Web admin with the request to upload"
q = lambda **k: J(k, page, [page, page])[0][1:]
assert q(what_it_is="Reminder-6") == ("Registration of candidates for 2026", "ok") and q(for_whom="Web admin")[1] == q(what_to_do="Copy to: Web admin")[1] == "absent"          # a general word gives way to the printed subject; office copies are not for the reader
assert q(last_date="22.04.2026") == ("22.04.2026 (this page gives other deadlines too)", "unclear") and q(last_date="2026")[1] == "absent" and q(last_date="05.11.2026")[1] == "unclear"
assert J({"last_date": "22.04.2026", "time": "around Noon"}, page, [page, page])[1][1:] == ("around Noon (printed beside 16.04.2026)", "ok") and q(time="as early as possible")[1] == q(fee_or_amount="normal fee")[1] == "absent"
assert q(issued_by="PM Scheme for loans")[1] == "unclear" and q(issued_by="CBSE")[1] == "ok"
assert r(time="Not stated")["Time"][1] == r(time="")["Time"][1] == "absent" and r(time="Unreadable")["Time"][1] == "unreadable" and J({"last_date": "18.12.2026"}, text, [])[0][2] == "unclear"
h = S(J({"last_date": "19.12.2026", "what_to_do": "Upload the data", "time": "Not stated"}, text, two)); assert "19.12.2026 (this page gives other deadlines too) (unclear, please confirm)" in h and "Not found: time." in h and "<script" not in S([("From", "<script>", "ok")])
assert S(J({"time": "Not stated"}, text, two)) == S([]) == ""
print("KEY FACTS RULES PASSED (no longer part of the app)")
