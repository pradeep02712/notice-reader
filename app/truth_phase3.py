"""Key for the three PDFs of the Phase 3 run, written from the page pictures on 24 Dec 2026 before their output was read.
ROWS[file, page] = [weekday, day, month, time, code, subject]; FACTS[file, page] = phrases that must appear word for word."""
a, b = "10:30 AM - 01:30 PM", "10:30 AM - 12:30 PM"
D, T, P = "Revised_Class_X_Date_Sheet_31122025.pdf", "Facilities_Type_1_Diabetic_2024_07022024.pdf", "Release_remaining_payment_2022_27032023.pdf"
def rows(m, spec): return [[d.split()[0], d.split()[1], m, t, x.split(" ", 1)[0], x.split(" ", 1)[1]] for d, t, xs in spec for x in xs.split("|")]
F, M = "FEBRUARY, 2026", "MARCH, 2026"
ROWS = {
(D, 1): rows(F, [("TUESDAY 17", a, "041 MATHEMATICS STANDARD|241 MATHEMATICS BASIC"), ("WEDNESDAY 18", a, "064 HOME SCIENCE"), ("FRIDAY 20", b, "407 BEAUTY & WELLNESS|412 MARKETING & SALES|415 MULTI-MEDIA|416 MULTI SKILL FOUNDATION COURSE|418 PHYSICAL ACTIVITY TRAINER|419 DATA SCIENCE"),
    ("SATURDAY 21", a, "101 ENGLISH (COMMUNICATIVE)|184 ENGLISH (LANGUAGE AND LITERATURE)"), ("MONDAY 23", a, "003 URDU COURSE-A|004 PUNJABI|005 BENGALI|006 TAMIL|009 MARATHI|010 GUJARATI|011 MANIPURI|089 TELUGU - TELANGANA")]),
(D, 3): rows(M, [("THURSDAY 5", a, "008 SINDHI|012 MALAYALAM|013 ODIA|014 ASSAMESE|015 KANNADA|091 KOKBOROK"), ("FRIDAY 6", b, "049 PAINTING"), ("SATURDAY 7", a, "087 SOCIAL SCIENCE"), ("MONDAY 9", a, "007 TELUGU|021 RUSSIAN|023 PERSIAN|024 NEPALI|025 LIMBOO|026 LEPCHA"),
    ("MONDAY 9", b, "031 CARNATIC MUSIC (VOCAL)|032 CARNATIC MUSIC MEL INS.|033 CARNATIC MUSIC PER. INS.|034 HINDUSTANI MUSIC VOCAL|035 HINDUSTANI MUSIC (MEL INS)|036 HINDUSTANI MUSIC (PER INS)"), ("MONDAY 9", a, "136 THAI"), ("TUESDAY 10", a, "018 FRENCH")]),
(D, 4): rows(M, [("WEDNESDAY 11", a, "017 TIBETAN|020 GERMAN|076 NATIONAL CADET CORPS|088 BHOTI|092 BODO|093 TANGKHUL|094 JAPANESE|095 BHUTIA|096 SPANISH|097 KASHMIRI|098 MIZO|099 BAHASA MELAYU|254 ELEMENTS OF BOOK KEEPING & ACCOUNTACY")]),
}
FACTS = {
(D, 4): ["Important Instructions will be issued separately", "Read instructions given in Admit Card carefully", "No communication devices are allowed inside examination centre", "31.12.2025", "Controller of Examinations"],
(T, 1): ["Dated: 04.02.2024", "CBSE/COORD/DIABETIC-T1/2/2024/", "CBSE/Coord/ASC/112567/2046 dated 21.02.2017", "Water bottle (500 ml.)", "Sugar tablets/Chocolate/Candy", "Snack items like Sandwich and any high protein diet", "Recommendations of the Medical Specialist for CGM/FGM/Insulin pump", "No request once the schedule is over will be entertained", "Facilities extended to the candidates suffering from Type-1 Diabetes"],
(P, 1): ["Dated: 25.03.2023", "CBSE/Coord/IPS/2022/E-100431", "Payment of Practical/Project Assessment-2022", "wrongly filled 99999 instead of allotted School Code", "the evaluation lasts for about 10-12 days", "The payment of Compartment Examinations 2022 including Centre charges and CNS charges has not been released"],
}
MARKS = {(T, 1): ["(i)", "(ii)", "a)", "b)", "(iii)"]}      # printed marks a reader needs
