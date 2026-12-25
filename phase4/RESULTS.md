# Phase 4: 40 new notices, our system against OCR tools

24 December 2026, Kaggle, 2 x Tesla T4. `python report.py` recomputes every score below from the saved outputs; add `--misses` to list each miss.

**Correction, 25 December 2026.** "Patram alone" below is Patram with a shortcut of ours, which held it back. Asked plainly it gets 308 facts, 84 rows and 2 titles, never gets stuck, and takes 118.6 s a page. So our code does not read more accurately than Patram alone, and the "rescue" below only repaired what our own shortcut had caused. See `../phase7/RESULTS.md`.

## Method
- **Pages.** One random page (seed 4040) from each image-only document we had found and not used before. 72 candidates; the first 40 that passed a fixed screening rule (English notices, circulars, annexures and forms). `pages/sources.json` has every link.
- **Key.** Written by eye before any tool read the pages: 315 facts (word for word), 88 table rows, 22 titles. The key, the scorer and our engine were frozen with checksums before the run (`frozen/`).
- **Rules, same for every tool.** A fact needs every letter and digit right. A row needs all its cells kept together. A title must be marked as a heading. Plain-text tools may put a row's words in any order.
- **Changed after the first look, all in the other tools' favour:** Tesseract's table mode (psm 6) added; rows also scored without their serial number or letter; PP-StructureV3's `#` lines accepted as headings; PaddleOCR's plain text added, because PP-StructureV3 drops signature blocks as pictures. Our own output was not re-run or tuned.

## Results
| | Facts right (of 315) | Table rows right (of 88) | Rows, ignoring serial numbers | Titles marked as headings (of 22) | Pages with nothing missed (of 40) | Seconds a page |
|---|---|---|---|---|---|---|
| **Our system** | **307 (97%)** | **85** | **85** | **21** | **31** | 94.6 |
| Patram with our shortcut | 292 (93%) | 83 | 83 | 3 | 27 | 70.9 |
| PaddleOCR (PP-OCRv6 medium, see correction), plain text | 303 (96%) | 73 | 74 | 0 | 23 | 1.4 |
| Tesseract, psm 6 | 302 (96%) | 20 | 30 | 0 | 21 | 2.5 |
| Tesseract, default | 299 (95%) | 10 | 28 | 0 | 20 | 2.5 |
| PaddleOCR document mode (PP-StructureV3) | 262 (83%) | 46 | 47 | 7 | 7 | 2.3 |
| Docling + EasyOCR | 231 (73%) | 29 | 32 | 5 | 4 | 4.7 |

**How to read this.** On single facts we are level with the best plain OCR: 307 against 303 is within chance (95% ranges 95-99% and 93-98%). The real difference is in tables and headings. Plain OCR gives a blind reader lines of text with no table and no headings; its rows were counted right if the words merely stayed close together, in any order. Among the tools that build real tables and headings, the next best kept 46 rows and 7 titles.

"Pages with nothing missed" means nothing in the key was missed on that page, not that the page is perfect. The other tools ran with default settings; tuning might improve them.

## Our 11 misses, checked against the scans
| Pages | What went wrong | Did the reader get a warning? |
|---|---|---|
| t13, t14 | **The Rs. 2000 late-fee row is labelled "Normal fee".** The label "With Late fee" is printed sideways and Patram skipped it. The amount and the words "Late Fee" in the next cell are right. | No |
| t03, t08 | Patram silently "corrected" wording: "Re-valuation" to "re-evaluation", "freezed" to "frozen". | No |
| t23 | "Deputy Secretary" under the signature is missing. | No |
| t31 | Subject 303 has the time of the next block (12:30 instead of 01:30 PM). | Half: the code is marked, the time is not |
| t16, t27 (3) | Letters wrong in email addresses. | Yes, though for one address the suggested reading was the neighbouring address |
| t38 | "Controller of Examinations" is missing. | Yes |

So 5 were flagged, 1 half-flagged and 5 silent.

## What our engine adds to Patram
- **Rescue (withdrawn, see the correction at the top).** On t21 and t37 Patram, with our shortcut, got stuck repeating itself and gave none of the 13 facts. The app noticed, read the page again, and got all 13.
- **Structure.** 21 of 22 titles are headings, against 2 from Patram alone (3 with our shortcut).
- Automatic accessibility check (axe-core, WCAG 2.1 A and AA): 0 violations on 40 pages (`check_axe.py`). This does not prove the pages are usable; no screen-reader user has tried them yet.

## Weak points
- **Too many false alarms on dense tables.** 102 marks in the text: 86 are on two pages (t31 date sheet 65, t29 subject list 21), nearly all on right values, because Tesseract, our second reader, cannot read those tables. Of the other 16, 4 were real errors and 12 were on right values.
- **Slow.** Mean 94.6 s a page (median 79 s, 0.63 pages a minute). The two stuck pages took about 7 minutes each; without them the mean is 77 s. The OCR tools take 1 to 5 s.
- **Cost.** About $18 per 1,000 pages, counting only the two GPUs at Google's list price of $0.35 per T4 per hour (cloud.google.com/compute/gpus-pricing, read through a search result; check before quoting).
- The headings of a blank form (t10) are not marked as table headings.

## Limits of this test
- 34 of the 40 pages are from CBSE. Some layouts and address lists resemble pages used earlier, though no document was reused.
- One person's key, not checked by anyone else yet.
- 88 rows come from 12 pages, and 48 of them from two pages (t29, t31), so the row score leans on those. Without them the order is the same: our system 38 of 40, Patram with our shortcut 38, plain PaddleOCR 27, PP-StructureV3 25, Tesseract (psm 6) 19, Docling 10.
- English notices only. Hindi text was not scored.
- Not done: the planned 100 recreated scans. The 100 public benchmark tables were done later, in Phase 5 (`../phase5/RESULTS.md`).

## 4-bit Patram (first reading only, no engine)
| | Half precision, 2 x T4 | 4-bit (nf4), 1 x T4 |
|---|---|---|
| Peak GPU memory | 8.3 + 9.2 GB | 8.6 GB |
| Pages where it got stuck repeating itself | 2 of 40 | **11 of 40** |
| All 40 pages: facts / rows | 292 / 83 | 229 / 77 |
| The 29 pages where neither got stuck: facts of 238 / rows of 82 | 230 / 77 | 229 / 77 |
| Seconds a page on those 29 | 57 | 47 |

So 4-bit fits one GPU and reads as well when it works, but gets stuck far more often. Not usable as it was then. Whether the app's second reading would rescue those pages was not tested.

**Later (25 December):** these runs used our old shortcut. The app has dropped it and now runs in 4-bit; on the 30 pages of the final test it got stuck on one, x22 (`../phase7/RESULTS.md`).

## Most useful next fix (measured, not yet in the app)
Letting PaddleOCR confirm values, next to Tesseract, cuts the marks from 102 to 13 on these pages. All 4 wrong e-mail addresses stay marked and the scores do not change (`check_second_reader.py`). It would add about 1.4 s a page. This was measured on the test pages themselves, so it is a promising sign, not a fair score. It also needs the planted-error test from Phase 3 before it goes in, because a second reader that confirms too easily would hide mistakes.

## Correction (Phase 5)
This file first called PaddleOCR's plain-text model "PP-OCRv5". The run used PaddleOCR 3.8.0 with `lang="en"` and no version chosen, and that release then picks **PP-OCRv6 medium** (seen in its source, `_pipelines/ocr.py`, and when the same call was run again). The run did not log the model name. No score changes.

## Run notes
The 4-bit test and the plain PaddleOCR run were done in a second Kaggle run, because the first session closed for inactivity after the main results were saved. Versions: transformers 4.57.6, Tesseract 5.3.4, paddleocr 3.8.0, paddlepaddle-gpu 3.3.1, docling 2.159.2, easyocr 1.7.2.
