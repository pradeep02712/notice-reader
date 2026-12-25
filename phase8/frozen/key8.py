"""Answer key for 17 new notices, read by eye on 25 Dec 2026, before any tool had read them and with the prompt already fixed. [] means: the page does not say it.
A last date is a date by which the reader must act. A start date, an exam period or the date of an older circular is not one.
RULE, fixed before the run: the fields go into the app only if, on these pages and after the check against the second readings, at least 95% of the shown values are right and no last date is wrong."""
P1, P2 = ["011-22509256", "22041807"], ["011-24050336"]; WEB = ["cbse.gov.in", "cbse.nic.in"]
def k(nd, last=(), time=(), phone=P2): return {"notice_date": list(nd), "last_date": list(last), "time": list(time), "fee": [], "phone": phone, "website": WEB}
K = {"y01": k(["17.09.2024"], phone=P1), "y02": k(["23.05.2025"]), "y03": k(["07.03.2024"], ["31 of March 2024", "31 March 2024"], phone=P1), "y04": k(["18.01.2024"], ["24.01.2024"], phone=P1), "y05": k(["01/02/2024"], phone=P1),
     "y06": k(["25.09.2024"], phone=P1), "y07": k(["27.06.2023"], phone=P1), "y08": k(["29/05/2023"], phone=P1), "y09": k(["07/10/2026"]), "y10": k(["18/02/2026"]), "y11": k(["15.09.2026"]),
     "y12": k(["24.07.2026"], ["30.09.2026"], phone=["011-22509256", "22509257"]), "y13": k(["19.09.2025"], phone=P1), "y14": k(["07.07.2026"], ["09.07.2026"]), "y15": k(["03.09.2025"], ["22 September 2025", "22, September 2025"], ["11:59 PM"]),
     "y16": k(["04/09/2025"]), "y17": k(["05 March 2026"])}
