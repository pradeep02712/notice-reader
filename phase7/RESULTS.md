# Phase 7, part A: a fair baseline

25 December 2026, Kaggle, 2 x Tesla T4, half precision, the same 40 pages, key and scorer as Phase 4. `python score_baseline.py` recomputes the table.

**What was wrong.** In Phase 4, "Patram alone" was the first reading of our own app. That reading started with a shortcut of ours (we began the answer with `<body>`) to save time. So Patram was judged with our handicap. Here it gets the same request in plain words, without the shortcut.

| | Facts right (of 315) | Table rows right (of 88) | Titles marked as headings (of 22) | Pages with nothing missed (of 40) | Pages where it got stuck | Seconds a page |
|---|---|---|---|---|---|---|
| Our system (Phase 4) | 307 | 85 | 21 | 31 | - | 94.6 |
| Patram alone, asked plainly | **308** | 84 | 2 | **33** | 0 | 118.6 |
| Patram with our shortcut (called "Patram alone" in Phase 4) | 292 | 83 | 3 | 27 | 2 | 70.9 |

**What this means**
- **Our code does not read more accurately than Patram alone.** 307 against 308 facts and 85 against 84 rows are the same within chance.
- **There was no rescue.** Asked plainly, Patram read t21 and t37 without trouble and got all 13 facts. Our shortcut had made it get stuck; our app then repaired our own damage.
- What our code did add in this test: headings (21 against 2 of 22 titles), warnings on doubtful values, and a shorter time (94.6 s against 118.6 s a page).

These 40 pages had been seen by the time of this run, but Patram was not tuned on them, and nothing about the request was chosen by looking at them.

# Phase 7, part B: missing text

**The fault (Phase 6).** On a colourful leaflet Patram left out two whole boxes, one with an income limit, and the page gave no warning.

**What the app does now**
1. It looks for ordinary English words that the second readings saw and our page lacks (`engine/gaps.py`), next to the older checks for skipped lines and for dates, times and amounts. Missing e-mail addresses are now noticed too.
2. It asks Patram for that piece alone, by a word printed in it, up to three times. A piece is kept only if it holds the missing word.
3. The piece is shown at the end of the page under its own heading, "Text that was left out at first", because its printed place is not known. If it cannot be read, the page lists the missing words.

## Rehearsal on a GPU: 26 pages we had seen before
25 December 2026, Kaggle, 4-bit, one T4 for each copy of the app. `python score_rehearsal.py`.
- **The leaflet: both boxes came back, 11 of 11 facts** (7 of 11 in Phase 6).
- Text was asked for again on no other page. On t23, where "Deputy Secretary" was lost in Phase 4, Patram read it this time, so there was nothing to notice.
- No page got stuck. Mean 78.0 s a page, median 74.1 s, on one GPU.

## How much missing text does it notice?
We took one piece at a time out of 75 saved pages and ran the checks again (`python planted_gaps.py`).

| Piece taken out | Noticed |
|---|---|
| 40 words or more | 76 of 77 (99%) |
| 20-39 words | 160 of 167 (96%) |
| 10-19 words | 193 of 275 (70%) |
| 4-9 words | 146 of 296 (49%) |
| Up to 3 words | 58 of 259 (22%) |
| A table cell | 101 of 721 (14%) |
| Text with a date, time, amount or e-mail address (part of the rows above, no table cells) | 147 of 160 (92%) |

With nothing taken out, 2 of the 75 pages were marked, both rightly (t23, t38). A third, t40, was marked for the stamp "Scanned with OKEN Scanner"; the app now ignores such stamps.

**Limits.** The checks were tuned on many of these pages, so none of this is a fair score; the 31 new notices are kept for that. A piece whose words also stand elsewhere on the page is hard to notice. Hindi text is not covered. The check needs `pyspellchecker`; without it only the older checks run.

## A speed fault found on the way
Two copies of the app on one machine made each page take over 10 minutes, because Tesseract's threads blocked one another. Each call now uses one thread and the calls run side by side: 26.9 s before and 6.5 s after for one page on our laptop.

# Phase 7, part C: key facts

Patram is asked for nine facts (what it is, issued by, for whom, what to do, last date, time, fee, place or website, contact). The app checks each answer against the page and the second readings before showing it.

**How it was judged.** Patram's saved answers from the rehearsal (26 pages seen before, no new GPU run) were compared with a key written by hand from the page texts and, where needed, the scans. `python facts_practice.py before` and `python facts_practice.py` recompute the table.

| 26 practice pages, 9 facts each (234) | Rules at the rehearsal | Rules now |
|---|---|---|
| Right, shown as certain | 121 | 122 |
| Right, shown with "please confirm" | 3 | 4 |
| Wrong, shown with "please confirm" | 2 | 3 |
| **Wrong, shown as certain** | **9** | **1** |
| On the page but not found | 10 | 10 |
| Not on the page, and rightly not shown | 89 | 94 |

**What was changed (rules only; Patram's request is the same)**
- A last date is shown as certain only if words such as "last date", "till" or "extended to" stand before it. The notice's own date does not count. If the page gives other deadlines too, the reader is told so and asked to confirm.
- A last date needs a date or a period, a time needs a clock time, and a fee needs a figure or the word "free".
- A time printed beside another date says which date it belongs to.
- "Copy to: Web admin" is no longer taken as the reader's task.
- "Reminder-6" as a description gives way to the printed subject line.
- "Issued by" is certain only if it names an office or body. The scheme name on the leaflet is now marked, not corrected.
- "Not found on this notice" became "Not found: ... The notice may still say it below", because 10 facts were on the page and Patram did not find them.

**This is not a fair score.** The key was written after seeing the answers, and the rules were made on these same pages. Only the 31 new notices can show how well this works.

**Still wrong or missing**
- One wrong answer still looks certain: on u05, a notice for information only, "What to do" says "Continue to be offered for 2025-2026".
- The 10 missed facts: audience (3), time in exam tables (2), place or website (2), fee, contact and issuer (1 each). A new request to Patram might find some; that needs a GPU run and was not tried.

# Phase 7: the final test on 30 new notices (25 December 2026)

**How it was done.** The app's code was frozen (`frozen/CODE_SHA256.txt`) before any new page was opened. The key and the scoring script were locked (`frozen/KEY_SHA256.txt`) before any tool had read the pages. The run was made once, on Kaggle's free T4 GPUs. `python score_test.py misses` recomputes everything; `python test_look.py` gives the extra look.

30 scanned notices from 15 issuers, none from CBSE: 382 facts, 38 table rows, 30 titles.

| | Facts | Table rows | Title is a heading | Pages with nothing missed | Seconds a page (mean / median) |
|---|---|---|---|---|---|
| **Our app** | 357 (91-96%) | 26 | 23 | 21 | 92.8 / 84.5 |
| Patram alone, asked plainly | 361 (92-96%) | 35 | 5 | 21 | 123.8 / 111.3 |
| PaddleOCR text | 352 (89-94%) | 21 | 0 | 11 | 1.5 / 1.4 |
| PP-StructureV3 | 253 (61-71%) | 26 | 21 | 2 | 2.7 / 2.3 |
| Tesseract | 332 (83-90%) | 23 | 0 | 10 | 2.0 |

The ranges are 95% Wilson ranges. They treat facts as independent, but facts on one page are not, so the true uncertainty is larger.

**What this shows**
- On facts, our app and Patram alone are level. We do not read more than Patram alone.
- On table rows our app was worse: 26 against 35 of 38.
- Our app was better at titles (23 against 5 of 30) and used about a quarter less time, although it also makes the second readings and the key facts.
- Patram alone got stuck on 2 of 30 pages (x02, x11), and our app read both. Our own fast way gets stuck on x22; in the test this showed as a crash (see below, and the check after the repairs).

**Two faults of ours**
1. **x22, a fee table with due dates, was not read at all.** The app ran out of GPU memory, because PaddleOCR was holding 5.6 GB of the same GPU. The reader was told "This page could not be read", but trying again would probably fail too. Patram alone read this page, with 2 of its 4 table rows. All 13 facts and 4 rows count as missed above.
2. **x05, a committee list, lost everyone's role** (Chairman, Member). Patram alone kept them for 7 of 8 people. The gap check brought back one role. For the rest there was only the general sentence that a table cell can be missing. This accounts for 8 of the 12 missed rows.

Without x22 (worked out after seeing the results, not the locked score): facts 357 against 348 of 369, rows 26 against 33 of 34.

**Gap check.** It asked again for pieces on 4 pages (x04, x05, x07, x09) and won back 5 facts, among them the phone numbers for body donation on x09, day and night. It missed most of x05 and part of the signature block on x07. Two pages (x08, x15) were read twice because of misread letterheads ("Gniversity of Delhi"), which cost about 145 and 96 seconds. On x07 the postcode, phone number and e-mail address of the letterhead are missing from the page; only the e-mail address was named in the warning. The other missed facts outside x07 and x22 are small misreadings of letters. None is a wrong date or amount.

**Marks.** Two handwritten numbers were read wrongly (3527 as 3627, 641 as 6441); both were marked "please confirm".

## Key facts did not hold up

| 30 new pages, 9 facts each (270) | Count |
|---|---|
| Right, shown as certain | 138 |
| Right, shown with "please confirm" | 8 |
| Wrong, shown with "please confirm" | 5 |
| **Wrong, shown as certain** | **19** |
| On the page but not found | 27 (8 of them on x22) |
| Not on the page, and rightly not shown | 73 |

On the practice pages only 1 wrong answer looked certain; here it was 19 of the 157 shown as certain (12%).
- 9 are "What it is: Notification", which is true but tells the reader nothing. The key asked for the subject.
- 2 are last dates that are not deadlines: the end of an event (x16) and the last day of an exam (x20).
- 6 are "What to do" and 2 are "For whom". Some are plainly wrong (x18: "Copy to"), and at least one (x12) is a fair answer that the key's wording did not accept. The locked count stands.
- "Issued by", "Time", "Fee", "Place or website" and "Contact" had no wrong answers, but 19 were missed.

The rule set before the test was: if the key facts fail on new pages, they are left out and that is reported.

## Limits
- Run history: the first start was cancelled after about 36 minutes, because the notices' websites did not answer Kaggle. No page had been read. The same pages, checked by checksum, were then supplied as a private dataset. Only that loading step in `cell_test.py` differs from the frozen copy. The frozen copy of that one script is not in the public repository, because it names a private Kaggle secret; its checksum is in `frozen/CODE_SHA256.txt`.
- One notice (x03) turned out to be the same as a practice page and was left out before the run, so 30 count, not 31. x04 is another page of a document whose holiday table was in practice.
- Notice x02 prints four officials' mobile numbers and three of their e-mail addresses. In the public repository they are replaced by placeholders (`HIDDENMOB1`, `hidden_2@example.org`), the same in the key and in all outputs. The scores are the same. So the public `frozen/key7_before_run.py` no longer matches its checksum in `frozen/KEY_SHA256.txt`; the unchanged original is kept by us.
- The key was written by eye by the same person who built the app (with an AI assistant) and has not been checked by anyone else.
- Handwriting and Hindi are not scored.
- These 30 pages have now been seen. Any later fix needs new pages for a fair score.

# After the final test: key facts removed, two faults repaired (25 December 2026)

The app is now **not exactly the version that was tested**. The repairs were made after seeing the 30 pages, so they have no fair score, and the test numbers above stay as they are.

- **Key facts are out of the app.** The rules, their test and the scorer are kept in `key_facts/` and `facts_score.py` as a record. In the test they took 14.4 s a page on average.
- **GPU memory (x22).** PaddleOCR is asked to give back unused GPU memory after each page. If the GPU is still full, the app closes PaddleOCR and makes the same request once more. PaddleOCR starts again for its next page.
- **Lost column (x05).** A new check counts repeated words. If two second readings have a word three times or more, and our page has it less than half as often, a column may be lost. The app then reads the page once more with all tags allowed, and keeps that reading only if it is more complete. Otherwise the page warns the reader.

**Checked without a GPU**
- 11 of 11 test files pass, with new tests for both repairs, using stand-ins for Patram and PaddleOCR.
- On 115 saved pages the new check marks 3 (`repeats_check.py`), and all three really had text missing: x05, x09 and the loan leaflet. The rule was made after seeing x05.
- Saved readings of the final test turned into pages again: 31 of 33 documents are the same apart from the key facts, x05 now gets the new warning, and x22 has no saved reading (`replay.py`).

**Checked on a real GPU** (Kaggle, the same 30 pages, `python score_recheck.py`). This is **not a second test score**: the repairs were made after seeing these pages.

| Same 30 pages | Facts (382) | Table rows (38) | Titles (30) | Seconds a page (mean / median) |
|---|---|---|---|---|
| App of the final test | 357 | 26 | 23 | 92.8 / 84.5 |
| Repaired app | 370 | 35 | 23 | 88.8 / 69.3 |

- x05 won back 7 of its 8 roles. The eighth row fails on a misread name ("Aion" for "Aiom"), as with Patram alone.
- x22 is read: 13 of 13 facts and 2 of 4 rows. In the other two rows the last column shows 14-12-2026 where 07-01-2027 is printed. That is Patram's own mistake, and Patram alone misses the same two rows. Both cells say "please confirm", and the page reports 07.01.2027 as missing.
- No page lost a fact or a row that it had in the final test.
- **x22 takes about 7 minutes.** Our fast way of asking gets stuck there until its limit, and only the second, slower reading succeeds. That is also what filled the GPU.
- The first repair was not enough: Patram kept the memory, PaddleOCR then failed on x22 and the app stopped using it for the pages after that. Now Patram gives its unused memory back too, and a full GPU costs PaddleOCR one page only (it is dropped for good after the fourth time). A second run on 6 pages (`recheck2.log`) had PaddleOCR on all of them, x22 included. The table above is from before this last change, which does not touch how Patram reads.

# Today's README on a clean machine (25 December 2026)

A fresh, private Kaggle machine (Linux, Python 3.13, Tesla T4), starting from `git clone` of the public repository. Each copy of the app could see one GPU only. `python score_clean.py` lists every step and recomputes the scores.

**What broke**
- **`fetch_pages.py` crashed at once.** A misplaced comment of ours had cut off part of a line, and we had published it without running that script again. So "Try it without a GPU" stopped at its second command, and three later steps had no pages. It was repaired in public the same day, and those steps were run again on a second clean machine, with the same repair.
- `evaluate.py` took 110 s, not "about a minute". The README now says one to two minutes.

**What worked as written:** every install step, the saved samples, all parts of `evaluate.py`, the web app with questions, the command line, `phase5/live.py`, PaddleOCR next to Patram on one 16 GB GPU, and 11 of 11 tests (after `playwright install --with-deps`, as the README says).

**Known and not our fault:** on Kaggle one of 75 scans does not download (ugc.gov.in sends a web page), and `fetch_pages.py phase7` was stopped after 10 minutes because some sites do not answer. The checksum lists of `frozen/` match, apart from the two files explained above.

**What the app read there.** All these pages had been seen before, so this is a check of the installation, not a test score.

| | Facts | Table rows | Titles | Seconds a page |
|---|---|---|---|---|
| 5 documents of Phase 6, through the web app | 45 of 46 (41 before) | 1 of 2 (2) | 3 of 4 (2) | 31 to 45; the first 242, with loading the model |
| 12 notices of Phase 5 | 72 of 73 (73) | 19 of 19 (19) | 6 of 7 (7) | mean 50.2 (72.9) |
| One Hindi page | 10 of 11 (11) | | | 148.5 |

- The leaflet that lost two boxes in Phase 6 is now read with all 11 facts, and the question about the income limit is answered.
- New small mistakes, which the earlier version did not make: "Camerman" for "Cameraman" in a table, with no warning; the list line "Rejected payment details update" on v02 is missing with no warning that names it, though two other lost lines came back; on v09 the word "Annexure" became the main heading instead of the title; one Hindi month is spelled differently from the key.
- The wrong letter in the NCERT e-mail address is still there, and still marked with the right address beside it.
