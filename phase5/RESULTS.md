# Phase 5: two fixes, 12 fresh notices and a public benchmark

24 December 2026, Kaggle, 2 x Tesla T4. `python evaluate.py` in the main folder recomputes every number here from the saved outputs.

**Note, 25 December 2026.** "Patram alone" in this file is the first reading of our app, which used a shortcut of ours. On the 40 pages of Phase 4 that shortcut held Patram back (`../phase7/RESULTS.md`). Patram asked plainly was not run on the pages in this file.

## 1. What we changed after the 40-notice test
- **PaddleOCR (PP-OCRv6 medium) is an extra checker** beside Tesseract. It may confirm a value; it never raises an alarm. The app works without it.
- **The late-fee label.** If a label is merged over a row whose own text disagrees ("Normal fee" beside "Late Fee of Rs. 2000"), the page now warns. It does not guess the right label.
- Smaller: a suggested e-mail address can no longer be the neighbouring one; the headings of a blank form are table headings.

Then the code, the new answer key and the scorer were frozen with checksums (`frozen/`).

### The 40 notices again. These pages were already seen, so this is not a fair test
| | Facts (315) | Rows (88) | Titles (22) | Warnings in the text |
|---|---|---|---|---|
| First look, the fair score | 307 | 85 | 21 | 102 |
| After the fixes, without PaddleOCR | 307 | 85 | 21 | 105 |
| After the fixes, with PaddleOCR | 307 | 85 | 21 | **16** |

### Does the extra checker hide mistakes? One digit changed at a time in Patram's readings
| | Digits changed | Exactly that value marked | Noticed somewhere on the page |
|---|---|---|---|
| Without PaddleOCR | 1,740 | 96.9% | 98.6% |
| With PaddleOCR | 1,890 | 96.0% | 98.6% |

All 165 changed e-mail letters were marked in both. **These are mistakes we made up, on clear pages. Real mistakes are harder to catch: see section 3.**

## 2. Twelve fresh notices, first look
The first 12 usable pages, in a fixed random order (seed 5050), from 443 links not used before. One was skipped because it lists students' roll numbers. The key was written by eye before any tool read the pages.

| | Facts (73) | Table rows (19) | Titles as headings (7) | Pages with nothing missed (12) |
|---|---|---|---|---|
| **Our system** | **73** | **19** | **7** | **12** |
| Patram alone | 72 | 19 | 2 | 11 |
| Tesseract, psm 6 | 70 | 4 | 0 | 9 |
| PaddleOCR, plain text | 70 | 13 | 0 | 8 |

- No warnings, and no mistakes found among the things in the key.
- One page (v11) was read twice; the second reading brought back "Controller of Examinations".
- Mean 72.9 s a page, median 68.3 s, slowest 151.2 s. PaddleOCR's part is about 2 s. Patram's peak memory was 7.9 + 9.0 GB; the two GPUs held 11.9 + 9.7 GB in all, with PaddleOCR loaded.
- **Do not read this as 100% accuracy.** It is a small set, all from CBSE, mostly plain letters; 16 of the 19 rows are on one page. The 40-notice test is the better guide.

## 3. Public benchmark: 100 tables from PubTabNet
**Which and why.** [PubTabNet](https://github.com/ibm-aur-nlp/PubTabNet) is a public table benchmark, and its annotations have a licence that allows this use (CDLA-Permissive-1.0). It is not a good match: tables from English scientific articles, not Indian notices. We found no public benchmark of scanned Indian notices.

**Method.** 100 random tables (seed 6060) of the 9,115 in the validation split we used. The pictures are small (about 72 dpi), so they were enlarged to 200 dpi with a white border; every tool got the same picture. The score is TEDS, the paper's own measure, in our own short version (`teds.py`), so do not compare these numbers with published ones. Our pages repeat merged cells in every place they cover, for screen readers. So we give the strict score, and a score where merged cells are repeated for every tool and for the answer.

| | TEDS, strict | TEDS, merged cells repeated (95% range) | Structure only | Seconds a table |
|---|---|---|---|---|
| **Our system** | 0.910 | 0.942 (0.922-0.960) | 0.982 | 84.7 |
| Patram alone | **0.925** | **0.944** (0.923-0.961) | 0.983 | |
| PP-StructureV3 | 0.859 | 0.867 (0.836-0.897) | 0.981 | 1.2 |

- **Our code does not improve these tables.** It is level with Patram alone, and 0.015 lower on the strict score (95% range 0.004-0.027), because of the repeated cells.
- Both are ahead of PP-StructureV3: ours by 0.075 (95% range 0.044-0.110), better on 83 tables and worse on 15. The gain is in the text of the cells; the structure scores are the same.
- Patram may have seen PubTabNet in training. We do not know, and it would favour Patram.
- 8 tables were read twice; 2 still ended too early.

### Did our warnings catch real mistakes here? Mostly not
We looked at this after seeing the scores (`table_errors.py`). 90 of the 100 tables have a grid of the same size as the answer, so their cells can be paired: 3,970 cells with a number.

| | Cells | With a warning | Silent |
|---|---|---|---|
| Both have a number, but the digits differ | 84 (2.1%) | 32 | **52** |
| Number missing, extra or in another cell | 95 (2.4%) | 0 | **95** |

61 right cells also carried a warning. Some of the silent ones are small (a footnote number, "S0" for "50"), but others are plain wrong values (0.96 for 0.86). A typical one is "22 times" for "≥2 times".

So the warnings caught **38%** of the changed digits here, against 98.6% of the mistakes we made up. These pictures are much smaller and blurrier than our notices, and a mistake that Patram and the second reader share cannot be seen by comparing them. **No warning does not mean no mistake.**

## 4. Limits
- One person wrote the keys. Nobody else has checked them.
- All 12 fresh notices are from CBSE.
- Hindi was not scored.
- **No blind person has tested the app yet.** The plan and materials are in `user_test/`.
