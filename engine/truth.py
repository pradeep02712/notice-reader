"""Stricter key for the 10 development pages, read by eye from the images. Each row lists everything that must sit in that row,
including dates and times printed once in a merged cell. These pages were used to build the engine: they are not a fair final test."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "phase1"))
def _n04():
    a, b = "10:30 AM - 01:30 PM", "10:30 AM - 12:30 PM"; D = {}
    for day, d, w, xs in [("Day 1","23.10.2026","FRIDAY",[("028","POLITICAL SCIENCE",a),("030","ECONOMICS",a),("041","MATHEMATICS",a),("241","APPLIED MATHEMATICS",a)]),
        ("Day 2","24.10.2026","SATURDAY",[("037","PSYCHOLOGY",a),("054","BUSINESS STUDIES",a),("845","PHYSICAL ACTIVITY TRAINER",b)]),
        ("Day 3","26.10.2026","MONDAY",[("044","BIOLOGY",a),("802","INFORMATION TECHNOLOGY",a),("812","MARKETING",a),("821","MULTIMEDIA",None),("843","ARTIFICIAL INTELLIGENCE",b)]),
        ("Day 4","27.10.2026","TUESDAY",[("064","HOME SCIENCE",a),("065","INFORMATICS PRACTICES",a),("083","COMPUTER SCIENCE",a)]),
        ("Day 5","28.10.2026","WEDNESDAY",[("301","ENGLISH CORE",a)])]:
        # 821 has a blank time cell on the scan. 843's cell prints the time only; 845's too. Their date comes from the day block.
        for c, s, t in xs: D[c] = [x for x in ([d] if c not in ("845", "843", "821") else []) + ([t] if t else []) + [c, s] if x]
    return list(D.values())
_hol = """01/01/2026|Thursday|New Year;15/01/2026|Thursday|Pongal;16/01/2026|Friday|Thiruvalluvar Day/Mattu Pongal;26/01/2026|Monday|Republic Day;20/03/2026|Friday|Ramzan (Id-ul-Fitr);03/04/2026|Friday|Good Friday;14/04/2026|Tuesday|Tamil New Year;01/05/2026|Friday|May Day;28/05/2026|Thursday|Bakrid (Id-ul-Adha);15/08/2026|Saturday|Independence Day;26/08/2026|Wednesday|Milad-Un-Nabi;14/09/2026|Monday|Vinayagar Chathurthi;02/10/2026|Friday|Gandhi Jayanthi;19/10/2026|Monday|Saraswathi Pooja/Ayudha Pooja;01/11/2026|Sunday|Puducherry Liberation Day;08/11/2026|Sunday|Deepavali;25/12/2026|Friday|Christmas"""
_sup = "Remuneration ₹250/- per day and conveyance ₹250 per day".replace("₹", "")
ROWS = {
"n02": [["Calculate attendance for Class X and XII under Rule 14(i)","School","Up to 1 January of the academic session"],
        ["Compile shortage cases separately","School","By 7 January of the academic session"],
        ["Communicate any deficiencies in the submitted cases","CBSE Regional Office","Within 15 days of receipt","latest by 21 January"],
        ["Submit documents","School","Within 7 days","latest by 28 January"],["Complete approval of condonation cases","CBSE","By 7 February of the examination year"]],
"n03": [["1","Student submits request to the school","At the earliest"],["2","School obtains the Certificate of Participation","Well before forwarding the case to CBSE"],
        ["3","School forwards complete recommendation","On or before 31 December 2026"],["4","Regional Office communicates the decision","By 15 January 2027"],
        ["5","Rescheduled examination for Class XII","Preferably within 15 days after the last examination"],["6","Rescheduled examination for Class X","up to 3 subjects missed"]],
"n04": _n04(),
"n05": [["Original Last Date","22.05.2026"],["Extended Date","23.05.2026"]],
"n07": [[str(i)] + r.split("|") for i, r in enumerate(_hol.split(";"), 1)],
"n08": [[str(i),a,"01",b] for i,(a,b) in enumerate([("Senior Technical Expert (Education)","Annexure-II"),("Junior Consultant (Education)","Annexure-III"),("Senior Consultant (IT)","Annexure-IV"),("Junior Consultant (IT)","Annexure-V"),("Young Professional (IT Project Management)","Annexure-VI"),("Young Professional (On Line Policy)","Annexure-VII")],1)],
"n09": [["Examination Fee payment","1st Phase","16.04.2026-(around Noon) to 20.04.2026"],["LOC Submission-and Examination fee payment","2nd Phase","16.04.2026-20.04.2026"],["LOC Submission- and Examination Fee payment","3rd Phase with late fee","21.04.2026-22.04.2026"]],
"n10": [["(a)","Physics","Home Science","01 Assistant Superintendent","01 Laboratory Assistant","01 Laboratory Bearer"],["(b)","Computer Subjects","01 Assistant Superintendent","01 Laboratory Assistant","01 Laboratory Bearer"],
        ["(c)","Music and Dance","01 Instrument Player","01 Music/Dance Room Helper"],["(d)","Other Subjects","01 Assistant Superintendent","01 Laboratory Bearer"],["(e)","Sanitation/Cleaning","01 Sanitation/Cleaning Staff per day"]]
       + [[k,s,_sup] for k,s in [("(f)","Assistant Superintendent"),("(g)","Laboratory Assistant"),("(h)","Laboratory Bearer"),("(i)","Instrument Player"),("(j)","Music/Dance Room Helper"),("(k)","Sanitation/Cleaning Staff")]]
       + [["(l)","Fine Arts","35/- per candidate","700/- per examiner","more than 20","300/- towards"],["(m)","All other subjects having Practical component","25/- per candidate","500/- per examiner","more than 20","300/- towards"],["(n)","Physical Education","25/- per candidate","500/- per examiner","more than 20","300/- towards"]],
}
# Headings a sighted reader sees in the body (bold or centred titles), without letterhead lines. The first is the page title, or None.
HEADS = {
"n01": ["Online portal for availing exemptions/facilities by CWSN students"],
"n02": [None,"2.3 Daily attendance records","2.4 Monitoring and parental warnings","2.5 Verification and inspections","2.6 No post-submission alteration","3. TIMELINE AND SUBMISSION OF SHORTAGE OF ATTENDANCE CASES"],
"n03": [None,"2. PROCEDURE FOR SUBMISSION OF REQUESTS","3. IMPORTANT DATES AND ACTIONS"],
"n04": ["DATE SHEET FOR CLASS-XII"], "n05": ["Extension of Date for Obtaining Scanned Copies"], "n06": ["Extension of last date of admission for academic year 2025-26"],
"n07": ["PUBLIC HOLIDAYS"], "n08": ["Filling up of 6 (six) positions"], "n09": ["Submission of List of Candidates (LOC) for Class X","Important Instructions"],
"n10": ["SCALE OF STAFF, RATES OF REMUNERATION"],
}
