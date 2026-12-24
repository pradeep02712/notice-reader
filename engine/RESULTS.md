# Phase 2 results: core engine (24 December 2026)

Patram 1.5 at 16-bit on two Kaggle T4 GPUs. Raw output: `phase2_results.json`. Rescore with `python evaluate.py phase2_results.json short_prefill [n|u]`.
Pages n01-n10 were used to build the engine. Pages u01-u10 were a random pick of scanned CBSE pages, and their key (`truth_unseen.py`) was written before any output for them was read.

## Speed (seconds per page, model only)
| | mean, n01-n10 |
|---|---|
| Phase 1 prompt | 155 |
| Short prompt | 130 |
| Short prompt, reply started for it (chosen) | 70 |

The chosen way **skipped most of n06** (168 tokens against 1,908). Without n06 its mean is 76. The rule for choosing, fixed beforehand, only counted table rows, so it did not see this.
The app now notices skipped lines and reads such a page again without the head start, which takes longer.

## First look at the 10 unseen pages (engine as it was, before any fix)
| | |
|---|---|
| Key facts word for word | 37 of 37 |
| Headings found | 9 of 9, 1 wrong extra |
| Table rows right (one page, u06) | 27 of 29, **2 wrong without any warning** |
| Values marked as doubtful | 21 of 164, 20 of them on u06, all false alarms |

The first automatic score said 0 of 29 rows. That was a fault in the scoring ("24" was not matched with "24th"), corrected before the figures above.

Reading every line against the pictures found more, which the automatic score had missed:
- u06: subjects 421 and 422 lost their exam time, because Patram ended a merged cell two rows early.
- u08: one letter missing in an email address (oavsbbsr became oavsbsr).
- u10: the signatory's name and post were left out.
- u01, u02, u04: printed list numbers lost, so (iv)-(vii) became 1-4.

## After the fixes (these pages are no longer unseen, so this is not a fair test)
| | unseen u01-u10 | development n01-n10 |
|---|---|---|
| Table rows right | 29 of 29 | 68 of 69 |
| Rows wrong without a warning | 0 | 0 |
| One-digit errors put in on purpose, caught | 139 of 143 | 173 of 174 |
| Values swapped between rows, caught | 1 of 7 (OCR could hardly read this table) | 23 of 25 (17 before) |
| Right rows that also carry a mark | 20 | 6 |

The four faults above are now corrected from the second reading (list numbers) or shown to the reader (time, email, missing post).

## Limits
- 20 pages from few issuers, mostly CBSE. The fair test is Phase 4, on 40 pages nobody has tuned on.
- The check is only as good as the OCR. On coloured tables it raises false alarms and misses swaps.
- Hindi has no second reading.
