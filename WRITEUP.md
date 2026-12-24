# Notice Reader: scanned notices for people who cannot see them

*BharatGen Patram Innovision Hackathon 2026, Track 4 (Built for Bharat)*

## Problem
A blind student opens an exam circular and the screen reader says nothing, because the PDF is a photograph of paper. We counted: of 150 CBSE notices drawn at random from 2023 to 2026, 62 were only pictures; of 70 PDFs from district government sites, 26. (Our own survey, `evidence/`.) Plain OCR gives the words back but loses the table, and a date sheet without its table cannot be used. It also never says when it is unsure, and a blind reader cannot glance at the paper to check.

## Approach
Notice Reader turns a scan into one web page with real headings and tables, and marks what is doubtful.

1. **Patram 1.5 reads the page** (200 dpi) into simple HTML. We start its answer for it, which cut reading time from 130 to about 70 seconds a page in our first tests.
2. **A second reader checks it.** Tesseract reads the page twice on its own. A cleaned picture and PaddleOCR may confirm a value, but never raise an alarm.
3. **Plain code compares the two:** every date, time, amount, number and e-mail address, whether each value stands beside the right row, and whether a merged label fits its row.
4. **Rescue.** Asked for the fast way, Patram sometimes skips lines or repeats itself without end. The app notices and reads the page again.
5. **Nothing is corrected silently by our code.** A doubtful value is marked, with the other reading beside it. A list at the top links to each mark.

## Results
**Main test: 40 new notices** (34 from CBSE). We wrote the key by eye and froze code, key and scorer before any tool read them. Every tool got the same pages and rules; the others ran with default settings.

| | Facts (315) | Table rows (88) | Titles as headings (22) | Seconds a page |
|---|---|---|---|---|
| **Notice Reader** | **307** | **85** | **21** | 94.6 |
| Patram 1.5 alone | 292 | 83 | 3 | 70.9 |
| PaddleOCR, plain text | 303 | 73 | 0 | 1.4 |
| Tesseract, best mode | 302 | 20 | 0 | 2.5 |
| PP-StructureV3 | 262 | 46 | 7 | 2.3 |
| Docling + EasyOCR | 231 | 29 | 5 | 4.7 |

We are **not** better at single facts than plain OCR: 307 against 303 is within chance. The gain is structure. Plain OCR's rows counted as right if the words merely stayed close together.

**12 fresh notices** after two fixes, frozen again (all CBSE, a small and easy set): 73 of 73 facts, 19 of 19 rows, 7 of 7 titles. PaddleOCR got 70, 13 and 0. Mean 72.9 s a page. Run again from the public repository on a clean machine: the same scores.

**Five new documents, none from CBSE:** 41 of 46 facts, 2 of 2 rows, 2 of 4 titles. Four of the five misses are on one leaflet (see "Failures").

**Public benchmark: 100 random PubTabNet tables.** These are small pictures from scientific articles, so not a close match; we found no public benchmark of Indian notices. TEDS (1 is perfect, merged cells repeated for all): **ours 0.942, Patram alone 0.944, PP-StructureV3 0.867.** On the strict score ours is 0.910 and Patram alone 0.925, because we repeat merged cells for screen readers. So on these tables the credit is Patram's, not our code's. Patram may have seen this data in training; we do not know.

**What our code adds to Patram.** On two pages Patram got stuck and gave none of 13 facts; the app read them again and got all 13. Titles marked as headings rose from 3 to 21 of 22. When we changed one digit at a time in Patram's readings, the page showed a warning for 98.6% of 1,890 changes. Real mistakes are harder to catch, as "Failures" below shows.

**Speed and cost.** On two Tesla T4 GPUs: 0.63 pages a minute, 17.5 GB of memory, about $18 per 1,000 pages for the GPUs alone (Google list price, $0.35 an hour each). In 4-bit Patram fits one T4 (8.6 GB) and reads as well when it works, but it got stuck on 11 of 40 pages instead of 2, so we do not use it.

## Failures
- **Silent mistakes.** 5 of our 11 misses in the main test carried no warning. Twice Patram "corrected" the printed text ("freezed" became "frozen"). Two late-fee rows were labelled "Normal fee", because the label is printed sideways. The app now warns about that label, but still cannot read it.
- **Warnings miss many real mistakes on poor pictures.** In the PubTabNet tables, 84 number cells had changed digits and only 32 of them carried a warning. Another 95 had a missing or misplaced number, and none was marked. When both readers make the same mistake, comparing them shows nothing.
- **False alarms.** The first version made 102 marks, nearly all on right values, most of them on two dense tables. With PaddleOCR as a second checker it is 16, measured on the same pages, so not a fair test.
- **Slow**, about 40 to 70 times slower than plain OCR, and it needs a large GPU.
- **Left-out text.** On a colourful leaflet the app dropped two whole boxes, one with an income limit, and gave no warning. The Reading check counts only what is on our page; it now says so, but the app still does not notice such gaps.
- Hindi is not double-checked. On the one page we scored, 11 of 11 facts were right, but one ordinary word was misread twice.
- One person wrote the keys, and nobody else has checked them.
- **No blind person has tested it yet.** The automatic accessibility check finds no violations, which is not the same as being usable. The test plan and materials are ready (`user_test/`).

## Next steps
Sessions with screen-reader users first, and changes from what they say. Then a second check for Hindi, sideways labels, a faster and more stable small model, and notices from more issuers.

## Reproduce
`python evaluate.py` recomputes the test results above from saved outputs in one to two minutes, without a GPU. `phase5/live.py` reads the pages again on a GPU. Scans are linked, not copied. Code: Apache 2.0. Patram 1.5: Apache 2.0, BharatGen.
