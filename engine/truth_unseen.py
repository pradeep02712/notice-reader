"""Key for the 10 unseen pages, written from the images on 24 Dec 2026 before any model output for them was read.
ROWS: [section date, cells...]. FACTS: phrases holding a date, time, number or duty that must appear word for word."""
def _u06():
    a, b = "10:30 AM - 01:30 PM", "10:30 AM - 12:30 PM"
    D = [("TUESDAY 24","FEBRUARY, 2026",a,"154 ELEMENTS OF BUSINESS|303 URDU COURSE-B"),("WEDNESDAY 25","FEBRUARY, 2026",a,"086 SCIENCE"),
         ("THURSDAY 26","FEBRUARY, 2026",b,"401 RETAIL|403 SECURITY|404 AUTOMOTIVE|405 INTRODUCTION TO FIN. MARKETS|406 INTRODUCTION TO TOURISM|408 AGRICULTURE|409 FOOD PRODUCTION|410 FRONT OFFICE OPERATIONS|411 BANKING & INSURANCE|413 HEALTH CARE|414 APPAREL|420 ELECTRONICS & HARDWARE|421 FOUNDATION SKILL FOR SCIENCES|422 DESIGN THINKING & INNOVATION"),
         ("FRIDAY 27","FEBRUARY, 2026",b,"165 COMPUTER APPLICATIONS|402 INFORMATION TECHNOLOGY|417 ARTIFICIAL INTELLIGENCE"),
         ("SATURDAY 28","FEBRUARY, 2026",a,"016 ARABIC|119 SANSKRIT(COMMUNICATIVE)|122 SANSKRIT|131 RAI|132 GURUNG|133 TAMANG|134 SHERPA"),("MONDAY 2","MARCH, 2026",a,"002 HINDI COURSE-A|085 HINDI COURSE-B")]
    return [[d.split()[0], d.split()[1], m, t, x.split(" ", 1)[0], x.split(" ", 1)[1]] for d, m, t, xs in D for x in xs.split("|")]
ROWS = {"u06": _u06()}
FACTS = {
"u01": ["within two months from the date of the issue of this circular i.e. latest by 24.05.2023 for the release of payments","category 5, schools will send their bills for Centre charges","Compartment examinations – 2022","If the payment is not claimed by 24.05.2023, the same will be forfeited","received upto 24/05/2023 as per instructions"],
"u02": ["Date: 03 March 2026","circular dated 01.03.2026","postpone the examinations scheduled for Thursday, 05 March 2026 and Friday, 06 March 2026, for both Class X and Class XII","review the situation on Thursday, 05 March 2026","examinations scheduled from 07 March onwards"],
"u03": ["REMINDER-06","Date: 16.10.2025","2025-2026 is 16.10.2025 with the normal fee","dated 11.09.2025, the following requests were made"],
"u04": ["45 minutes before the start of the examinations i.e. latest by 9:45 A.M.","at least a day before the start of the examination","For Board examinations 2024 only","CBSE/Coord/ASC/112567/2046 dated 21.02.2017"],
"u05": ["Dated: 26.02.2025","on its website on 25.02.2025","Punjabi(004), Russian(021), Nepali(024), Limboo(025), Lepcha (026), Sindhi(008), Malayalam(012), Odia(013), Assamese(014), Kannada(015), Kokborok (091), Telugu (007), Arabic(016) and Persian(023)"],
"u06": [],
"u07": ["retained for two months from the date of declaration of results","On each 10 rooms, an invigilator","implemented from 2025 examinations"],
"u08": ["18 Institutional Area, Shaheed Jeet Singh Marg, New Delhi-110016","Sector-62, Institutional Area, Noida-201309","Room No. 101, D-1 Wing","Sikkim -737101","Itanagar- 791111","Port Blair -744101","Building No. 202"],
"u09": ["Dated: 26.09.2023","CBSE/CE/PS/Coord/2023 dated 06.09.2023","2023-24 dated 15.09.2023","last date i.e. 28/09/2023","dated 17/08/2023 meticulously"],
"u10": ["The results of the petitioners and the similarly placed candidates have been placed under Subjudice (SJD) category"],
}
HEADS = {"u01":[None],"u02":["Board Examinations Class X and Class XII in the Middle East Regions"],"u03":["Today is the last date for submission of Registration Data"],"u04":[None],
"u05":["ADDENDUM NUMBER-1 TO THE DRAFT POLICY"],"u06":[None],"u07":[None,"4.3. Access and Review","4.4. Responsibilities","4.5. Training and Awareness","4.6. Evaluation and Improvement","5. Implementation"],"u08":[None],
"u09":["No extension of last date for filling up correct information"],"u10":[None]}
