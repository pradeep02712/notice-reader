# Notice Reader: scanned notices for people who cannot see them

*BharatGen Patram Innovision Hackathon 2026, Track 4 (Built for Bharat)*

## Problem
A blind student opens an exam circular and the screen reader says nothing, because the PDF is a photograph of paper. We counted: of 150 CBSE notices drawn at random from 2023 to 2026, 62 were only pictures; of 70 PDFs from district government sites, 26. (Our own survey, `evidence/`.) Plain OCR gives the words back but loses the table, and a date sheet without its table cannot be used. It also never says when it is unsure, and a blind reader cannot glance at the paper to check.

## Approach
Notice Reader turns a scan into one web page with real headings and tables, and marks what is doubtful.

1. **Patram 1.5 reads the page** (200 dpi) into simple HTML, in 4-bit on one GPU. It may not write layout tags, which saves time.
2. **A second reader checks it.** Tesseract reads the page twice on its own. A cleaned picture and PaddleOCR may confirm a value, but never mark one as doubtful.
3. **Plain code compares the two:** every date, time, amount, number and e-mail address, whether each value stands beside the right row, whether a merged label fits its row, whether a word such as "not" or "must" was lost or changed, and whether a weekday fits its date.
4. **Second try.** Words that the second readers saw and our page lacks are asked for again. If lines or a column are missing, or Patram repeats itself without end, the whole page is read again, if needed in two halves.
5. **Nothing is corrected silently by our code.** A doubtful value is marked, with the other reading beside it. One line at the top links to the marks and to a list of all dates and amounts.

## Results
**Final test: 30 new notices from 15 issuers, none from CBSE.** We locked code, key and scoring before any tool read them, and ran it once.

| | Facts (382) | Table rows (38) | Titles as headings (30) | Seconds a page |
|---|---|---|---|---|
| **Notice Reader** | 357 | 26 | **23** | 92.8 |
| Patram 1.5 alone | **361** | **35** | 5 | 123.8 |
| PaddleOCR, plain text | 352 | 21 | 0 | 1.5 |
| Tesseract | 332 | 23 | 0 | 2.0 |
| PP-StructureV3 | 253 | 26 | 21 | 2.7 |

**Our code does not make Patram read more accurately.** Facts are level, and on table rows we were worse, through two faults of our own: one page crashed because the GPU was full, and one committee list lost its role column (8 rows). Both are repaired. On the same pages today's app gets 371 facts and 35 rows, but **that is not a test score**, because we had seen the pages. What our code adds to Patram is headings, warnings and about a quarter less waiting. Over plain OCR the gain is headings and more whole table rows.

| By kind of fact | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Other numbers (106) | Names, text (151) |
|---|---|---|---|---|---|
| Notice Reader | 64 | 9 (page that crashed) | 43 | 99 | 142 |
| Patram 1.5 alone | 64 | 13 | 43 | 100 | 141 |
| PaddleOCR, plain text | 55 | 12 | 45 | 100 | 140 |

**Time to the answer** (a calculation at 180 words a minute, not a test with people; pages already seen). For 24 questions about a date, time or fee, the median is 33 s with our page, 49 s with Patram alone, 47 s with PaddleOCR. For contacts and places there is no real gain.

**Earlier test: 40 new notices** (34 from CBSE), same method, with an earlier version of the app:

| | Facts (315) | Table rows (88) | Titles as headings (22) | Seconds a page |
|---|---|---|---|---|
| Notice Reader, earlier version | 307 | 85 | 21 | 94.6 |
| Patram 1.5 alone | 308 | 84 | 2 | 118.6 |
| PaddleOCR, plain text | 303 | 73 | 0 | 1.4 |
| Tesseract, best mode | 302 | 20 | 0 | 2.5 |
| PP-StructureV3 | 262 | 46 | 7 | 2.3 |
| Docling + EasyOCR | 231 | 29 | 5 | 4.7 |

**Smaller tests, also earlier versions.** 12 fresh CBSE notices, a small and easy set: 73 of 73 facts, and the same again from the public repository on a clean machine. Five documents from other bodies: 41 of 46 facts.

**Public benchmark: 100 random PubTabNet tables** (earlier version). These are small pictures from scientific articles; we found no public benchmark of Indian notices. TEDS (1 is perfect, merged cells repeated for all): **ours 0.942, Patram alone 0.944, PP-StructureV3 0.867.** On the strict score ours is 0.910 and Patram alone 0.925, because we repeat merged cells for screen readers. "Patram alone" here still used our old shortcut; without it, it may do better. Patram may have seen this data in training; we do not know.

**A correction.** We first reported 292 facts for Patram alone on the 40 notices and said our app had rescued two pages. Both came from a shortcut of ours, now removed (`phase7/RESULTS.md`).

**Speed and cost.** One Tesla T4 (16 GB): about 0.65 pages a minute and $9 per 1,000 pages for the GPU alone (Google list price, $0.35 an hour). Patram uses up to 8.6 GB, PaddleOCR up to 5.6 GB.

**What quantisation does.** We ran Patram alone on the 40 notices in half precision (two T4, 17.5 GB) and in 4-bit (one T4, 8.6 GB), both with our old shortcut. On the 29 pages where neither got stuck, accuracy was the same: 230 against 229 of 238 facts and 77 of 82 rows each, at 57 against 47 seconds a page. But 4-bit got stuck on 11 of 40 pages, against 2. The app has since dropped the shortcut and runs in 4-bit; on the final-test pages it got stuck on one of 30, which its second try then read. Today's app, on the same pages (seen, so not a test score): 371 facts in 4-bit at 105 s a page, 373 (a slightly earlier version) in half precision at 112 s, and 35 of 38 rows in both.

## Failures
- **Silent mistakes.** In the final test, 12 facts were missed on pages without the two faults above, and a warning named only one of them (a later check marks two more). When we changed single words ourselves, 75% were marked, but only 4 of 44 Roman numerals. None is a wrong date or amount.
- **Warnings miss many real mistakes on poor pictures.** When we changed digits ourselves, 98.6% of 1,890 changes were marked, but that is an easy test. Of the 84 number cells Patram really got wrong in PubTabNet, only 32 were marked, and of 95 missing or misplaced numbers, none.
- **Key facts did not work.** In a short list on top (last date, fee, contact) 19 of 157 answers shown as certain were wrong, so we removed it.
- **JSON fields neither.** Asked for six fields as JSON, Patram was right in all 54 values shown on 17 new CBSE notices, but in 7 of 15 last dates on the varied final-test notices it was wrong. So the app does not use them. Asked about a value we had painted over, it said "Not stated" in 25 of 30 cases.
- **Left-out text.** Short lines and single table cells can go missing unnoticed: when we removed table cells ourselves, only 14% were noticed.
- **Slow**, about 60 times slower than plain OCR. One dense fee table and one poster take about 7 minutes.
- Hindi is not double-checked, handwriting is not read reliably, and nobody has checked the keys but the person who wrote them.
- **No blind person has tested it yet.** The automatic accessibility check finds no violations, but that does not prove it is usable. The test plan is ready (`user_test/`).

## Next steps
Sessions with screen-reader users first. Then a second check for Hindi, and faster reading.

## Reproduce
Demo with saved readings: https://pradeep02712.github.io/notice-reader/. Code: https://github.com/pradeep02712/notice-reader. `python evaluate.py` recomputes the test results above from saved outputs in one to two minutes, without a GPU. `phase5/live.py` reads the pages again on a GPU. Scans are linked, not copied. Code: Apache 2.0. Patram 1.5: Apache 2.0, BharatGen.
