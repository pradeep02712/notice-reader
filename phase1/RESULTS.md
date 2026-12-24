# Phase 1 result: GO (run 24 Dec 2026, Kaggle, 2x Tesla T4)

Copied from the notebook's printed summary. Raw output: `phase1_results.json`, regraded locally with the same scores. **Read the correction below.**

| Measure | Patram 1.5 | Tesseract (better of 2 modes per page) |
|---|---|---|
| Key fact per notice (gate: 9 of 10) | 10/10 | not asked |
| Facts answered correctly | 30/30 | not asked |
| "Not on the page" questions refused | 10/10 | not asked |
| Fact text present in full-page output | 30/30 | 27/30 |
| Table rows read in the right order (see correction) | 53/53 | 41/53 |
| Table rows inside a real HTML row | 53/53 | not applicable |

Pages cut off: 0 of 10. Speed: about 4 s per question, 155 s per full page (107-182 s).

Limits: 10 pages, 7 of them with scored tables, mostly CBSE. The answer key was read by one person's assistant
and has not been checked by a human. Rows are scored for presence, so invented extra rows or text would not be caught.

## Correction after reading the output against the pages (same day)

The 53/53 table score is too generous: for n04 it checked subject codes and names, not the exam time in the merged cell.
- **n04, serious:** 845 Physical Activity Trainer is printed as 10:30 AM - 12:30 PM. Patram's HTML merges it into the
  10:30 AM - 01:30 PM cell. With times counted, that row is wrong: 52 of 53.
- **n07:** handwritten "02/XII/2025" (2 December) is described in image alt text as 02/11/2025.
- **Handwriting:** initials were turned into words or digits ("2" on n01, "Him" on n09); "IDD" became "1DD" on n08.
- **Logos:** descriptions were sometimes invented, e.g. "Celebrating the Panchayati Raj" on n09 (printed: the Mahatma).
- **Spacing:** "NCPCR" came out as "NCP CR" on n08.
- **Structure:** 9 of 10 pages have no HTML heading at all, although the prompt asked for headings; n04 and n05 tables have no header cells.
- **Waste:** styling code is about half of the output (51% of characters), so it is a direct target for speed.

All ten pages have now been read in full against the pictures. n02, n05 and n06 were read later; no printed-text error was found on them.
