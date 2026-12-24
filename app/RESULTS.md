# Phase 3 results: the working reader, run live on a GPU (24 December 2026)

Kaggle, 2 x T4, Patram 1.5 in half precision. Five files (10 pages) went through the real web app. `phase3_results.json` holds the raw output; `python score_phase3.py phase3_results.json` recomputes the re-scored figures below.

## New pages (first look)
Pages 1, 3 and 4 of the CBSE Class X date sheet and page 1 of two circulars. Their key (`truth_phase3.py`) was written from the pictures before their output was read. The PDFs are not new documents: page 2 of each was already in the Phase 2 set, so layouts were partly familiar.

| | Live app, before fixes | After fixes (no longer unseen) |
|---|---|---|
| Exam rows exactly right (day, date, time, code, subject) | 53 of 54 | 54 of 54 |
| Facts word for word | not scored on the live output | 20 of 20 |

The one wrong row was our fault, not Patram's: "SOCIAL SCIENCE" was joined to "SOCIALSCIENCE", with no mark. Date, time and code were right.

## Questions
6 of 6 answered correctly in about 5 s each, including "Not stated on this page" for a fee the page does not give. One right answer (the Science date) was wrongly marked for confirmation. Six questions is a small sample.

## Speed and memory
- 8 PDF pages: mean 72 s a page (37 to 96 s). n01: 89 s. n06, where Patram skipped most of the page and it was read again: 199 s. All 10 pages: mean 87 s.
- Model load 27 s. Peak GPU memory 8.0 + 9.0 GB.

## What changed after the run
- **Fewer false alarms.** A third OCR reading of a cleaned picture may confirm a value, never raise an alarm. Marks on the 20 Phase 2 pages: 31 to 8. Date sheet, 4 pages: 65 to 7.
- **Cost of that, measured** (`check_extra.py`, one digit changed at a time, three rounds, 28 pages): marked exactly 98.8% (1295/1311) without it, 97.9% (1522/1554) with it; noticed somewhere on the page 99.7% both ways. The totals differ because only values that start unmarked are tested. These are artificial errors, not Patram's own.
- Letterhead and title read as one heading now gives a page title.

## Known limits
- Values that move to the wrong row are caught less reliably than wrong digits. In the Phase 2 swap test 23 of 25 were caught on n pages, but only 1 of 7 on u06, whose coloured table OCR can hardly read.
- Some right rows still carry a mark.
- The fixes were tested on saved readings, not in a second live GPU run.
- Hindi is not double-checked. No screen-reader user has tried it. The automatic accessibility check found no violations, which is not the same as being usable.
- Rules were tuned on these pages, so only the Phase 4 test on 40 new notices gives a fair score.
