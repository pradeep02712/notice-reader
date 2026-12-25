"""Key for the key facts of the 26 practice pages, written by hand from the pages on 25 December 2026, AFTER seeing the app's answers. It is for finding faults, not for a
fair score. Each list holds the printed wordings that count as right; a field that is not listed is not on the page. Run: python facts_practice.py [before]"""
import json, pathlib, sys
import facts_score as F
import engine, facts
CB, PH, OLD, W = ["Central Board of Secondary Education", "CBSE"], ["24050336-42"], ["22509256-59"], ["www.cbse.gov.in", "CBSE website"]
KEY = {
 "n01": dict(what_it_is=["Online portal for availing exemptions"], issued_by=CB, for_whom=["Heads of the Schools"], what_to_do=["submit them through the CWSN Portal"], last_date=["18.12.2026"], where_or_website=W + ["CWSN Portal"], contact=PH),
 "n02": dict(what_it_is=["Attendance Compliance Circular", "shortage of attendance"], issued_by=CB, for_whom=["school"], what_to_do=["shortage"], last_date=["7 January"]),
 "n03": dict(what_it_is=["Special Provisions for Sports Events"], issued_by=CB, for_whom=["student", "school"], what_to_do=["written request to the school"], last_date=["31 December 2026"]),
 "n04": dict(what_it_is=["Date sheet for Class-XII"], issued_by=CB, for_whom=["Class-XII"], time=["10:30 AM"]),
 "n05": dict(what_it_is=["Extension of Date for Obtaining Scanned Copies"], issued_by=CB, for_whom=["stakeholders", "candidates", "students"], what_to_do=["extended timeline"], last_date=["23.05.2026"], where_or_website=W, contact=PH),
 "n06": dict(what_it_is=["Extension of last date of admission"], issued_by=["University Grants Commission"], for_whom=["HEIs", "students"], what_to_do=["revised timeline", "verify the recognition status"], last_date=["10th April, 2026"], where_or_website=["deb.ugc.ac.in", "UGC DEB"], contact=["23236288", "secy.ugc@nic.in"]),
 "n07": dict(what_it_is=["Public Holidays"], issued_by=["Pondicherry University"]),
 "n08": dict(what_it_is=["Vacancy circular", "Filling up of 6"], issued_by=["National Commission for Protection of Child Rights"], for_whom=["experienced candidates"], what_to_do=["typed application"], last_date=["15 days from the date of issue"], where_or_website=["Chanderlok Building"]),
 "n09": dict(what_it_is=["Submission of List of Candidates"], issued_by=CB, for_whom=["Head of School"], what_to_do=["fee"], last_date=["22.04.2026", "20.04.2026"], time=["around Noon (printed beside 16.04.2026"], where_or_website=W, contact=PH),
 "n10": dict(what_it_is=["Scale of staff"], for_whom=["examiners"], what_to_do=["support staff"], fee_or_amount=["250"]),
 "t21": dict(what_it_is=["Daily updation of the data in OECMS"], issued_by=CB, for_whom=["Centre Superintendents"], what_to_do=["update the information in the OECMS portal"], where_or_website=W + ["OECMS portal"], contact=OLD),
 "t23": dict(what_it_is=["Opening of Online Portal for Submission of Interim Reports"], issued_by=["Department of Health Research"], for_whom=["1st and 2nd Year Batch"], what_to_do=["Submit their Interim Reports"], last_date=["30.12.2026"], time=["5:00 PM"], where_or_website=["DHR-ePMS"], contact=["dhricmrsts@gmail.com"]),
 "t37": dict(what_it_is=["Process for verification, photocopy and revaluation"], issued_by=CB, for_whom=["schools affiliated to CBSE and situated in Manipur"], what_to_do=["inform the Regional Office, Guwahati"], last_date=["26.05.2023"], where_or_website=W + ["Guwahati"], contact=OLD),
 "u01": dict(issued_by=CB, for_whom=["Schools/officials"], what_to_do=["send their bills"], last_date=["24.05.2023"], where_or_website=W + ["Regional Office"]),
 "u02": dict(what_it_is=["Board Examinations Class X and Class XII in the Middle East"], issued_by=CB, for_whom=["Schools affiliated to CBSE"], what_to_do=["Stay in touch with their schools"], where_or_website=W, contact=PH),
 "u03": dict(what_it_is=["Registration Data of Candidates"], issued_by=CB, for_whom=["Schools affiliated with CBSE"], what_to_do=["Registration Data"], last_date=["16.10.2025"], where_or_website=W, contact=PH),
 "u04": dict(issued_by=CB, for_whom=["school"], what_to_do=["instructions strictly", "Regional Office"], time=["9:45"], where_or_website=W),
 "u05": dict(what_it_is=["Addendum Number-1 to the draft policy"], issued_by=CB, for_whom=["Class X"], where_or_website=W, contact=OLD),
 "u06": dict(time=["10:30 AM"]),
 "u07": dict(what_it_is=["CCTV"], for_whom=["schools who wish", "examination centers"], what_to_do=["comply"]),
 "u08": dict(for_whom=["Heads of Directorates"], issued_by=CB, what_to_do=["disseminate the information"], where_or_website=W),
 "u09": dict(what_it_is=["No extension of last date"], issued_by=CB, for_whom=["Principals"], what_to_do=["Submission of List of Candidates"], last_date=["28/09/2023"], where_or_website=W, contact=OLD),
 "u10": dict(issued_by=CB + ["Controller of examinations"], where_or_website=W),
 "w3": dict(what_it_is=["Marketing Cell"], issued_by=["Indira Gandhi National Open University", "Marketing Cell"], for_whom=["general public"], what_to_do=["write to"], where_or_website=["www.ignou.ac.in"], contact=["29572010", "registrarmpdd@ignou.ac.in"]),
 "w4": dict(what_it_is=["Vidyalaxmi"], issued_by=["education.gov.in", "Ministry of Education"], for_whom=["students enrolled"], what_to_do=["Apply online"], fee_or_amount=["7.50 Lakhs", "10 lakh"], where_or_website=["pmvidyalaxmi", "education.gov.in"]),
 "w5": dict(what_it_is=["Website Quality Certificate"], issued_by=["STQC"], for_whom=["Council of Scientific & Industrial Research"], last_date=["27th April"], where_or_website=["www.csir.res.in", "CGO Complex"])}
def saved():
    H = pathlib.Path(__file__).resolve().parent; A, V = {}, {}
    for g in (0, 1): D = json.loads((H / f"rehearsal_{g}.json").read_text(encoding="utf-8")); A.update(D["app"]); V.update(zip(D["app"], D["saved"].values()))
    return A, V
def again():
    """Today's rules on Patram's saved answers."""
    A, V = saved(); out = {}
    for n, v in V.items(): out[n] = facts.judge(facts.parse(v["facts"]), "\n".join(t for _, t in engine.pieces(engine.convert(v["html"], v["ocr"], boxes=v["boxes"], extra=v["extra"], added=v.get("added", ""))["blocks"])), v["ocr"] + v["extra"])
    return out
if __name__ == "__main__":
    A, _ = saved(); F.total({n: [("Place or website" if l == "Where" else l, v, s) for l, v, s in d["facts"]] for n, d in A.items()} if "before" in sys.argv else again(), KEY)
