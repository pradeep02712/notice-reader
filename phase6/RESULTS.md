# Phase 6: the public repository on a clean machine, and new documents

24 December 2026. We followed our own README on a fresh Kaggle machine (Linux, Python 3.13, 2 x Tesla T4), starting from `git clone` of the public repository. We ran it twice: once as published, and once after repairing what broke. `python phase6/score_phase6.py` prints everything below from the saved outputs.

## 1. What broke, and what we did
| In the first run | Cause | Now |
|---|---|---|
| 3 of 9 tests failed | One scan could not be downloaded, and two tests only worked outside `/kaggle/working` | Repaired. 9 of 9 passed in the second run |
| The PaddleOCR setup stopped at `python -m venv` | That command does not work on Kaggle's Python | The README now uses `uv`. It worked in the second run |
| `evaluate.py` took 116 s, not "about a minute" | A slower processor than ours | The README says one to two minutes (126 s in the second run) |
| Two of our new documents could not be downloaded | The ncert.nic.in server leaves out part of its security certificate | Not our code. For these files the second run skipped the certificate check and compared each file's checksum with our copy instead |

**Still open:**
- `fetch_pages.py` gets 74 of 75 files on Kaggle. For notice n06 the UGC site sends Kaggle a web page instead of the PDF; the same link worked from our own computer. No score needs this file.
- On Kaggle the browser test needs `python -m playwright install --with-deps chromium`. Without `--with-deps`, 8 of 9 tests passed.
- We ran a shortened copy of `phase5/phase5_patram.ipynb` (2 notices, 3 tables) and passed the Hugging Face token to it directly. The full notebook, and its own look-up of the `HF_TOKEN` secret, were not run again.

The tenth test (axe-core) needs a file that is not in the repository, so it is left out here.

## 2. The 12 notices again, on the clean machine
`python phase5/live.py --set new`: **73 of 73 facts, 19 of 19 rows, 7 of 7 titles**, the same as in Phase 5. Mean 73.3 s a page, median 69.1 (72.9 and 68.3 before).

## 3. Five new documents from other bodies
Sent through the web app as a visitor would. None is from CBSE. The key was written and frozen before any tool read them (`frozen/`). The set is far too small for a percentage.

| Document | Facts | Table rows | Title as heading | Seconds |
|---|---|---|---|---|
| w1 NCERT notice, scanned | 8 of 9 | 2 of 2 | yes | 251.0, with loading the model |
| w2 NCERT press release | 7 of 7 | | yes | 48.3 |
| w3 IGNOU catalogue page | 8 of 8 | | | 223.2, with loading the model |
| w4 PM-Vidyalaxmi leaflet | **7 of 11** | | no | 46.8 |
| w5 CSIR website certificate | 11 of 11 | | no | 43.3 |
| **Total** | **41 of 46** | **2 of 2** | **2 of 4** | |

- **The leaflet is a bad and silent failure.** The app left out two whole boxes: "Collateral free and guarantor free education loans", and the box with the 3% interest help and the ₹8.00 lakh income limit. There was no warning. The page even said "5 of 5 dates, times, amounts, numbers and email addresses matched". That line counts only what is on our page, not what was left out. Asked "Up to what family income is 3% interest subvention given?", the app answered ₹8.00 Lakhs, which is right.
- **The wrong e-mail address was caught.** On w1 Patram read `onlinehelpdesk2@` for `onlinehelpdeskr2@`. The page marked it and gave the right address beside it.
- **Wrong main heading.** On the certificate the approval number became the main heading, not the title.
- The other two questions on w1 were answered correctly: the last date, and "Not stated on this page" for a fee the notice does not mention.

## 4. One Hindi page
The Hindi version of the NCERT notice: **11 of 11 facts, 2 of 2 rows, title as heading**, 186.6 s. But reading the page against the scan showed a mistake that our key does not test: "स्क्रीनिंग" (screening) was read as "स्त्रीनिंग", twice, with no warning. Hindi words are not double-checked; the page says so. One page proves very little.

## 5. Limits
- One person wrote the key, and nobody else has checked it.
- After the first run we changed `score_phase6.py` in one place: it looked for "w3" while the results were saved as "w3.pdf", and it now also reads the second run's file. The key and the matching rules are unchanged.
- We did not change how the app reads, to suit these pages. After the run we added one sentence to the Reading check: "This check cannot see text that was left out." It tells the reader about the gap; it does not find it.
