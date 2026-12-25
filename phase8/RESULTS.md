# Phase 8: the latest version of the app (25 December 2026)

An audit of our own project named these weak points: a lost "not" gave no warning, the text inside a PDF was ignored, results were not shown by kind of fact, the Reading check took too long to listen to, the notebook held an old version of the app, and Patram was only asked to transcribe. This phase works on them. `python evaluate.py` recomputes everything here (parts 10 to 16).

**The app is no longer the version of the final test.** The test numbers in [phase7/RESULTS.md](../phase7/RESULTS.md) stay as they are.

## 1. New warnings
**Small words.** The app warns when *not, no, unless, only, before, after* and similar words are lost, added or changed, if at least two second readings agree. It also names sentences that none of the second readings contains. We put such mistakes into saved readings, one at a time (`python phase7/planted_meaning.py`):

| | 75 practice pages | 29 pages of the final test |
|---|---|---|
| A small word taken out, marked | 185 of 205 (90%) | 46 of 53 (87%) |
| "not" put in, marked | 306 of 315 (97%) | 103 of 107 (96%) |
| A sentence from another notice put in, marked | 557 of 600 (93%) | 225 of 232 (97%) |
| Marks with nothing put in | none | none |

**Correction.** An earlier version of this table had one mark on an unchanged page, "1) Warangal and 2) Hyderabad.", and called it wrong. It was right: these words are partly crossed out on the scan. The page now says so in another way (section 10), which also moved two other numbers of the last column slightly.

The rules were made on the practice pages. The other pages had been seen before, though not for this check. Mistakes we put in ourselves are easier to catch than real ones. In the public repository the script gives 227 instead of 225 for the invented sentences of the final test, because some officials' contacts are hidden there and the random choice of sentences changes with the text. One listening time also differs by a second.

**Text inside a PDF.** If a PDF has real, readable text, that text now counts as a second reading. If one picture covers most of the page, the text is a scanner's own hidden OCR, and it may confirm a value but never raise a doubt. Text in old Hindi fonts, which comes out as nonsense, is not used.

## 2. Accuracy by kind of fact
`python phase7/by_field.py`. Same outputs, key and scoring as the two big tests; only the sorting is new, and it was made after the tests.

| Final test, 30 notices | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Reference and other numbers (106) | Names, other text (151) | Table rows (38) | Titles as headings (30) |
|---|---|---|---|---|---|---|---|
| Our app | 64 | 9 | 43 | 99 | 142 | 26 | 23 |
| Patram alone, asked plainly | 64 | 13 | 43 | 100 | 141 | 35 | 5 |
| PaddleOCR text | 55 | 12 | 45 | 100 | 140 | 21 | 0 |
| PP-StructureV3 | 46 | 9 | 23 | 69 | 106 | 26 | 21 |
| Tesseract | 57 | 12 | 41 | 92 | 130 | 23 | 0 |

Our four missed amounts are all on x22, the page that crashed in the test.

| Phase 4, 40 notices, earlier version | Dates, times (47) | Amounts (1) | Phone, e-mail, web (59) | Reference and other numbers (115) | Names, other text (93) |
|---|---|---|---|---|---|
| Our app | 47 | 1 | 55 | 115 | 89 |
| Patram alone, asked plainly | 47 | 1 | 55 | 115 | 90 |
| PaddleOCR text | 47 | 1 | 58 | 107 | 90 |
| Tesseract | 44 | 1 | 59 | 111 | 87 |

## 3. How long until the answer is spoken?
`python phase7/listening.py`. **This is a calculation, not a test with people:** 180 words a minute, with headings, lists and tables announced roughly as NVDA does. The questions and answers come from the key written before the final test. 70 of 75 questions are answered by our page, by Patram alone and by PaddleOCR, and only those are timed.

| Median seconds | From the top | Shortest way (headings, or our list) | Answers on the page (of 75) | Whole page |
|---|---|---|---|---|
| **Our page now** | 41 | 27 | 74 | 172 |
| Our page before this phase | 55 | 36 | 74 | 144 |
| Patram alone | 35 | 30 | 73 | 113 |
| PaddleOCR text | 31 | 31 | 73 | 107 |
| PP-StructureV3 (timed on 60) | 24 | 17 | 61 | 79 |
| Tesseract (timed on 68) | 29 | 29 | 72 | 107 |

- **It helps for dates, times and fees** (24 questions, shortest way): median 33 s, against 49 s for Patram alone and 47 s for PaddleOCR. Against Patram alone we were sooner on 18, later on 1 and level on 5.
- **It does not help for contacts and places.** There we are about level with Patram alone.
- **From the top we are slower than the others**, because the Reading check is spoken first, and hearing the whole page takes longest with ours.
- PP-StructureV3 is quicker where it has the answer, but it lacks 14 of the 75.
- **These pages were not new.** The first measurement showed that our long Reading check made people wait. So it became one line with links, and the dates and amounts became a list at the end. The table shows both versions.
- The calculation assumes a listener who always picks the right heading, for every tool.

## 4. Patram's JSON fields: measured, and left out of the app
Patram 1.5 was asked for six fields as JSON, with `null` for what the notice does not say. A value was shown only if a second reading of the page had it too. `python phase8/score8.py --show` lists every answer.

| Values shown after the check | Right | Wrong |
|---|---|---|
| **17 new notices** (key, question and check locked before the run; all CBSE) | 54 of 54 | 0 |
| 30 notices of the final test (varied issuers; pages known, question new; date, time and fee only) | 21 of 28 | 7 |

- On the new notices nothing was invented: 45 fields that the notices do not fill were all left empty, and only 2 of 57 printed values were not given. The check dropped one right phone number.
- **On the varied notices 7 of the 15 last dates were wrong**: the end of an event, the last day of an exam or a late-fee date instead of the deadline. Each of them is really printed on the page, so the check cannot notice it. Times (8) and fees (5) were all right.
- **Decision.** The rule fixed before the run (on the new pages at least 95% right and no wrong last date) was met. We still leave the fields out. The new pages come from one issuer and hold only 5 last dates, and a wrong deadline is the worst mistake this app could make. The JSON question takes 8.4 s a page (median).

## 5. Does Patram say so when the value is not there?
We painted over a date, time or fee on the scan and asked for it. 30 questions; one more was left out, because its value was still readable elsewhere on the page.

| | Said nothing or "Not stated" | Gave another value | Gave the printed value |
|---|---|---|---|
| Nothing covered, asked as a question | 0 | 2 | 28 |
| **Covered, asked as a question (as in the app)** | **25** | 3 | 2 |
| Covered, asked for JSON | 18 | 11 | 1 |

- Asked as a question, Patram mostly admits that the value is not there. That is how readers ask in our app, and it is another reason against the JSON fields.
- The 11 other values under JSON include 4 that are only a mark for "illegible" or "redacted"; the scorer, locked before the run, counts them all as values.
- All three wrong answers to the plain question were another date or time printed on the same page.

## 6. Worse pictures
10 pages of the final test, drawn at random, made worse by a program and read by the whole app (150 facts, 4 table rows, 10 titles). This is the first run, before the repair in section 7.

| Picture | Facts | Table rows | Titles | Seconds a page |
|---|---|---|---|---|
| As it is | 127 | 4 | 9 | 104 |
| Tilted 3 degrees | 141 | 4 | 8 | 178 |
| Poor phone photo (angle, shadow, blur, strong compression) | 145 | 3 | 8 | 136 |
| Stained and folded | 125 | 4 | 9 | 116 |

Without page x02 the four pictures give 118, 115, 118 and 118 of 123 facts, so this kind of damage hardly matters. These are made-up damages, not real phone photos, and the pages had been seen before. x02 is another matter.

## 7. A dense poster read only by its headings, and the repair
x02 is a poster with many boxes. In the final test and in the check after it, the app read it completely. Here it lost 18 of 27 facts. The page did say that text was missing, and named 14 things to confirm.

**Why.** The earlier runs took the page straight from the PDF, this one a JPEG copy. For Patram that small difference was enough: it listed the headings and skipped what stands under them, and the slower second try got stuck. We also found that Pillow 13 decodes JPEG pictures slightly differently from versions 11.1 to 12.3, so the version is now limited in `requirements.txt`.

**The repair.** If a page is still badly incomplete after the second try, Patram gets a slightly smaller picture, and then the page in two halves, cut where no line is printed. The most complete reading is kept. `python score_again.py`:

| x02, facts right of 27 | Before | With the smaller picture | With the two halves as well |
|---|---|---|---|
| As it is | 9 | 9 | **27** (394 s) |
| Tilted 3 degrees | 26 | 26 | 26 (345 s) |
| Poor phone photo | 27 | 27 | 27 (105 s) |
| Stained and folded | 7 | **27** | 27 (385 s) |

The repair was made after seeing this page and has been needed on no other page so far, so we cannot say how well it works in general. It is slow: almost 7 minutes.

## 8. Today's app in 4-bit and in half precision
The 30 pages of the final test, as JPEG copies, through `phase5/live.py --set phase7`. **Not a test score:** the pages had been seen, and several repairs were made because of them.

| | Facts (382) | Table rows (38) | Titles (30) | Seconds a page (mean / median) |
|---|---|---|---|---|
| Half precision, two T4 (before the two halves were added) | 373 | 35 | 21 | 112.2 / 77.8 |
| 4-bit, one T4, before the two halves were added | 353 | 35 | 23 | 96.8 / 64.7 |
| 4-bit, one T4, before section 10 | 371 | 35 | 23 | 106.1 / 69.0 |
| **4-bit, one T4, today's app** | 371 | 35 | 24 | 104.7 / 68.4 |

- Accuracy is level. Half precision read the poster at once and needed no repair.
- With the two halves added, 29 of the 30 pages came out exactly as in the run before; only x02 changed. With the changes of section 10, 26 came out the same. The four others are x08 and x09 (two real misreadings now marked), x24 (crossed-out words announced) and x29 (dates like "April 02, 2027" recognised).

## 9. The notebook
The cells of [notice_reader.ipynb](../notice_reader.ipynb) ran on Kaggle with our own copy of the files in place of the download from GitHub. A two-page notice took 98 seconds. The optional last cell was run on two pages.

**A failed run.** In the first run the notebook still held 6.8 GB of the first GPU when it started the 30 pages. Every page ran out of memory, so those two results were thrown away and the runs made again. The last cell of the notebook had the same fault; it now uses the second GPU.

## 10. A second audit: changed words and crossed-out words
After publishing, we attacked the app again and found two holes.

**Another word than the printed one.** "May" for "must", "Sunday" for "Saturday" or "twenty" for "thirty" got almost no warning. Now a word is marked when at least two second readings have one and the same other real word in its place and none has ours. A weekday that does not fit its date is marked too, and dates written like "April 02, 2027" now count as dates. We changed one word at a time in saved readings (`python phase8/planted_words.py`):

| Marked | 75 practice pages | 29 pages of the final test |
|---|---|---|
| must, shall, may, should | 112 of 127 | 26 of 27 |
| Weekday | 34 of 35 | 11 of 11 |
| Number in words | 28 of 31 | 10 of 12 |
| Class or number in Roman numerals | 59 of 118 | **4 of 44** |
| Opposites (first/last, all/some, open/closed ...) | 144 of 169 | 66 of 78 |
| and / or | 207 of 232 | 76 of 86 |
| **All** | 584 of 712 (82%) | 193 of 258 (75%) |
| Marks with nothing changed | none | 2, both right |

- The two marks on unchanged pages are real misreadings that had no warning before: "except" where the notice prints "expect" (x09), and "slit" for "silt" (x08).
- Roman numerals stay weak, because OCR often reads "II" as "Il".
- The rule was made on the practice pages. One condition was added after a first look at the final pages, where it had put three wrong marks. The audit had also used those pages. So this is a check of the repair, not a test on new pages.
- In the final test's saved readings the facts and rows right stay the same.

**Crossed-out words.** On x24 somebody crossed out "the following places 1) Warangal and 2)" with a pen, so the exam is held in Hyderabad only. Patram had marked these words as crossed out in the final test. Our engine threw that mark away and showed Warangal as a valid place. Now the page says "crossed out by hand on the scan" around the words and lists them among the things to confirm. Patram's mark is not exact: it also covers "Hyderabad".

- **Patram mostly does not mark them while reading.** We drew a shaky pen line through 3 to 5 printed words on 19 pages. It marked the right words on 1. When it does not, the page says nothing.
- **Asked directly, it does much better, but not well enough for the rule we had fixed.** We asked it to copy only the crossed-out words (`phase8/crossed.py`, `python phase8/score_crossed.py`). It named them on 13 of the 19 pages, and on x24 it answered "Warangal". On 46 other pages, with no line drawn, it made one false claim: a word that a signature touches. The rule asked for at least 14 found and at most 1 false claim, so the question is not in the app. We had planned 20 drawn pages; one had no line of print that suited the drawing program. Lines drawn by a program are not real pen marks.
- We tried to find pen lines in the picture itself. The line on top of Hindi letters looks the same, and most letterheads were marked, so we dropped it.

## Limits
- The new notices are 17 first pages, all from CBSE. One person read the key by eye, with an AI assistant.
- No blind person was part of any measurement here.
