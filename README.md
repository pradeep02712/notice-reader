# Notice Reader

**Turns a scanned notice into a page a screen reader can use, and says which dates, times and amounts it is not sure about.** Built on [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B) for the BharatGen Patram Innovision Hackathon 2026, Track 4 (Built for Bharat).

Many Indian education notices are published as pictures of paper. A screen reader finds nothing in them. Plain OCR gives back the words, but not the table or the headings, so a blind student hears a date sheet as a stream of numbers. Notice Reader gives back one web page with real headings, real tables, and a "Reading check" at the top.

**What we measured** (final test: 30 new notices from 15 issuers, none from CBSE; code, answer key and scoring locked before any tool read them):

| | Facts right (of 382) | Table rows right (of 38) | Titles marked as headings (of 30) | Seconds a page |
|---|---|---|---|---|
| **Notice Reader** | 357 | 26 | **23** | 92.8 |
| Patram 1.5 alone | **361** | **35** | 5 | 123.8 |
| PaddleOCR, plain text | 352 | 21 | 0 | 1.5 |
| Tesseract | 332 | 23 | 0 | 2.0 |
| PaddleOCR document mode (PP-StructureV3) | 253 | 26 | 21 | 2.7 |

**The reading is Patram's own: our code does not make it more accurate.** On facts we are level with Patram alone, and on table rows we were worse. Two faults of ours caused the lost rows: one page crashed because the GPU was full, and one table lost a column. Both are repaired, and on the same 30 pages today's app gets 371 facts and 35 rows. **That is not a test score**, because the repairs were made after seeing those pages.

What our code adds is headings, warnings on doubtful values, and about a quarter less waiting than Patram alone. Good plain OCR is close on single facts and far faster, but gives no headings and keeps fewer table rows together. All results: [Results](#results).

**No blind or low-vision person has tested it yet.** The plan is in [user_test/](user_test/README.md).

## Where to find what the track asks for
| Asked for | Where |
|---|---|
| A working product | [Demo page](https://pradeep02712.github.io/notice-reader/) with saved readings, [Try it without a GPU](#try-it-without-a-gpu), or [notice_reader.ipynb](notice_reader.ipynb) on a free Kaggle GPU for your own document |
| One script that prints the results | `python evaluate.py` |
| At least 30 target documents, accuracy per field | 30 in the final test, 40 in Phase 4: [by kind of fact](#by-kind-of-fact) |
| Public benchmark | PubTabNet, 100 tables: [Results](#results) |
| Pages a minute, response time, cost, memory, quantisation | [Results](#results) |
| Failures | [Limits](#limits) |
| Write-up, two pages | [WRITEUP.pdf](WRITEUP.pdf) |

## Try it without a GPU
**Quickest look:** the [demo page](https://pradeep02712.github.io/notice-reader/) shows three real notices read earlier. It does not read new files. The same page is in `docs/index.html`.

Needs Python 3.11 or later. Three real CBSE circulars are replayed from saved Patram readings. Fetching them needs the internet.

```
pip install -r requirements.txt
python fetch_pages.py samples
cd app
python web.py --saved samples/readings.json
```
Open http://127.0.0.1:7860 and upload `app/samples/date_sheet.pdf`. In this mode a new document is refused, never guessed. On Windows, set `PYTHONUTF8=1` first.

## Read a new notice
Needs one GPU with 16 GB of memory (we used a Tesla T4), [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html), and a free Hugging Face account that has accepted Patram's terms on its model page.

```
pip install -r requirements-gpu.txt
hf auth login
cd app
python web.py                                  # the web app, http://127.0.0.1:7860
python reader.py notice.pdf -o notice.html     # or one file
```
The model revision is fixed in the code. Patram runs in 4-bit and used up to 8.6 GB. With the setting `NOTICE_FULL=1` it runs in half precision instead, which needs about 18 GB on two GPUs. In our last runs loading took about 3 minutes, download included.

**Optional second checker, PaddleOCR.** It removes most false alarms (102 marks became 16 on 40 test pages, which we had already seen by then). It needs its own environment and up to 5.6 GB on the same GPU; on a laptop processor it was too slow, and the app then carries on without it. On Linux, in the repository folder:
```
pip install uv
uv venv --python 3.11 app/paddle-env
uv pip install --python app/paddle-env/bin/python -r requirements-paddle.txt
uv pip install --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/
```

**On Kaggle (free GPU, nothing to install):** upload [notice_reader.ipynb](notice_reader.ipynb), choose *GPU T4 x2*, turn the internet on, add your Hugging Face token as a secret called `HF_TOKEN`, and run all. It reads a sample with today's app; put your own file or a web address in cell 3. The last cell can repeat the final test. The notebook also has steps for Colab, which we have not tried.

## Reproduce the results
```
python evaluate.py              # recomputes all our test results from saved outputs: no GPU, no internet, one to two minutes
python evaluate.py --misses     # and every single miss
```
The older parts rescored to the same numbers on Windows (Python 3.13) and Linux (Python 3.14). On 25 December we followed this README from `git clone` on a clean Kaggle machine and repaired the one thing that broke ([phase7/RESULTS.md](phase7/RESULTS.md)); an earlier version had gone through the same check ([phase6/RESULTS.md](phase6/RESULTS.md)). To make the readings again instead of trusting ours, on a GPU:
```
python fetch_pages.py phase4 phase5      # downloads the original public notices
python phase5/live.py --set new          # 12 pages
python phase5/live.py --set phase4       # 40 pages
python fetch_pages.py phase7 && python phase5/live.py --set phase7       # the 30 pages of the final test
```
These use today's app, so they will not give exactly the Phase 4 and 5 numbers; another GPU or library version can also change a few words. The `frozen/` folders in `phase4/`, `phase5/`, `phase6/` and `phase7/` hold the code and keys as they were before each run, most of them with checksums. In the Phase 7 key, some officials' phone numbers and e-mail addresses are hidden, so that one file no longer matches its checksum ([why](phase7/RESULTS.md)). `python fetch_pages.py phase7` downloads the notices of the final test (it works from our computer; on Kaggle several of the sites do not answer).

Tests: `pip install -r requirements-dev.txt`, `python -m playwright install chromium` (on a new Linux machine add `--with-deps`), `python fetch_pages.py`, `python run_tests.py`. If a site does not send one of the scans (on Kaggle, ugc.gov.in did not), the tests still run.

## How it works
1. **Patram 1.5** reads the page picture (200 dpi) into simple HTML. It is not allowed to write layout tags, which saves time.
2. **Tesseract** reads the page twice, on its own. A third reading of a cleaned picture, and PaddleOCR if installed, may confirm a value but never mark one as doubtful. They also help to notice missing words.
3. **The engine** (`engine/engine.py`, plain Python) compares every date, time, amount, number and e-mail address, checks that each table value stands beside the right row, and looks for merged labels that do not fit their row. It also warns when a small word that turns the meaning around (not, no, unless, only, before, after) is lost, added or changed, when the second readings agree on another word than ours, when a weekday does not fit its date, and when a sentence is found in none of the second readings. Words that Patram marks as crossed out by hand are announced as such. If a PDF has real text inside, that text is used as one more reading.
4. **Second try.** If words are missing, Patram is asked for that piece again, and it is shown at the end of the page. If printed lines or a column are missing, or Patram got stuck repeating itself, the whole page is read again with all tags allowed. If much is still missing, Patram gets a slightly smaller picture, and then the page in two halves. The most complete reading is kept.
5. **One accessible page.** One short line at the top says how many values matched and links to what needs confirming. A list at the end quotes the dates, times and amounts with the words around them, deadlines first, each linked to its place. The engine never corrects a value silently. A doubtful one is marked, with the other reading beside it when there is one. Readers can also ask Patram a question about the page.

## Results
| What | Where |
|---|---|
| 40 new notices against five other tools; speed, memory, cost, 4-bit | [phase4/RESULTS.md](phase4/RESULTS.md) |
| Fixes after that test, planted mistakes, 12 fresh notices, PubTabNet | [phase5/RESULTS.md](phase5/RESULTS.md) |
| Our own README on a clean machine, five new documents, one Hindi page | [phase6/RESULTS.md](phase6/RESULTS.md) |
| **Final test on 30 new notices**, the fair test of Patram alone, a correction, missing text, and the last repairs | [phase7/RESULTS.md](phase7/RESULTS.md) |
| The latest version: new warnings, listening time, changed and crossed-out words, JSON fields on 17 new notices, painted-over values, worse pictures, half precision | [phase8/RESULTS.md](phase8/RESULTS.md) |
| How it was built | [phase1](phase1/RESULTS.md), [engine](engine/RESULTS.md), [app](app/RESULTS.md) |
| How many notices are only pictures | [evidence/](evidence/notice_survey.csv) |

**In short.**
- **Final test (30 notices, none from CBSE):** the table at the top. 21 of 30 pages had nothing missed, the same number as Patram alone; PaddleOCR had 11.

<a id="by-kind-of-fact"></a>

| Final test, right by kind of fact | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Reference and other numbers (106) | Names, other text (151) |
|---|---|---|---|---|---|
| Notice Reader | 64 | 9 | 43 | 99 | 142 |
| Patram 1.5 alone | 64 | 13 | 43 | 100 | 141 |
| PaddleOCR, plain text | 55 | 12 | 45 | 100 | 140 |
| Tesseract | 57 | 12 | 41 | 92 | 130 |
| PP-StructureV3 | 46 | 9 | 23 | 69 | 106 |

  Our four missed amounts are all on the page that crashed (x22). The kinds were sorted after the test. Phase 4 by kind: `python phase7/by_field.py`.
- **Main test in Phase 4 (40 notices, 34 from CBSE), with an earlier version of the app:**

| | Facts (315) | Table rows (88) | Titles as headings (22) | Seconds a page |
|---|---|---|---|---|
| Notice Reader, earlier version | 307 | 85 | 21 | 94.6 |
| Patram 1.5 alone | 308 | 84 | 2 | 118.6 |
| PaddleOCR, plain text | 303 | 73 | 0 | 1.4 |
| Tesseract, best of two modes | 302 | 20 | 0 | 2.5 |
| PP-StructureV3 | 262 | 46 | 7 | 2.3 |
| Docling + EasyOCR | 231 | 29 | 5 | 4.7 |

  An earlier version of this table gave Patram alone 292 facts. That run was held back by a shortcut of ours, which the app no longer uses ([correction](phase7/RESULTS.md)).
- **How soon does a listener hear the answer?** A calculation at 180 words a minute, not a test with people. For the 24 questions about a date, time or fee, by the shortest way through each page, the median is 33 s with our page, 49 s with Patram alone, 47 s with PaddleOCR text and 31 s with PP-StructureV3, which however lacks 14 of all 75 answers (ours lacks one). For contacts and places there is little or no gain over Patram alone, and hearing our whole page takes longer (172 s against 113 s). The layout was improved because of this measurement, so these pages were not new to it ([details](phase8/RESULTS.md)).
- **Smaller tests of earlier versions:** 12 fresh CBSE notices, 73 of 73 facts and 19 of 19 rows, a small and easy set. Five new documents from other bodies, 41 of 46 facts.
- **Public benchmark, 100 PubTabNet tables, also with an earlier version:** TEDS 0.942, against 0.944 for Patram alone and 0.867 for PP-StructureV3. "Patram alone" here still used our old shortcut; without it, it may do better.
- **Speed and memory** (final test, one Tesla T4 for each copy of the app, 4-bit): mean 92.8 s a page, median 84.5 s, about 0.65 pages a minute. Patram used up to 8.6 GB and PaddleOCR up to 5.6 GB.
- **What quantisation does** (Patram alone on the 40 notices of Phase 4, with our old shortcut):

| | Half precision, two T4 | 4-bit (nf4), one T4 |
|---|---|---|
| GPU memory | 17.5 GB | 8.6 GB |
| Got stuck repeating itself | 2 of 40 pages | 11 of 40 pages |
| Facts right, all 40 pages (of 315) | 292 | 229 |
| Facts right, the 29 pages where neither got stuck (of 238) | 230 | 229 |
| Table rows right, the same 29 pages (of 82) | 77 | 77 |
| Seconds a page, the same 29 pages | 57 | 47 |

  So 4-bit reads as accurately and a little faster, but got stuck far more often. The app has since dropped that shortcut and runs in 4-bit; on the 30 final-test pages it got stuck on one (x22), and the second try then read it. 
- **Today's app in 4-bit, and a slightly earlier version in half precision**, on the same 30 pages of the final test (seen before, so not a test score):

| | Half precision, two T4 | 4-bit, one T4 |
|---|---|---|
| Facts right (of 382) | 373 | 371 |
| Table rows right (of 38) | 35 | 35 |
| Titles as headings (of 30) | 21 | 24 |
| Seconds a page, mean / median | 112.2 / 77.8 | 104.7 / 68.4 |

  The accuracy is level, and 4-bit needs one GPU instead of two. Before its last repair, 4-bit had 353 facts: the 18 others are all on one dense poster, which half precision read at once ([details](phase8/RESULTS.md)).
- **Cost:** about $9 per 1,000 pages, counting only the GPU at [Google's list price](https://cloud.google.com/products/compute/gpus-pricing) of $0.35 an hour per T4 (read on 24 December 2026).
- **Automatic accessibility check** (axe-core, WCAG 2.1 A and AA): no violations on the pages of the 40-notice test or the app. That does not prove the pages are usable.
- **Does Patram say so when a value is not on the page?** We painted over 30 dates, times and fees and asked for them. In 25 cases it answered "Not stated", in 3 it gave another value from the page, and in 2 it still gave the printed one.
- **Tried and left out: JSON fields** (issue date, last date, time, fee, phone, website). On 17 new CBSE notices all 54 values shown were right, but on the 30 varied notices of the final test 7 of 15 last dates were wrong. A wrong deadline is too harmful ([details](phase8/RESULTS.md)).
- **Tried and removed:** a list of key facts (last date, fee, contact and so on) at the top of each page. In the final test 19 of the 157 answers shown as certain were wrong, so we took it out.

## Limits
- **Mistakes can go unnoticed.** In the final test, 12 facts were missed on pages that were read and had no fault of ours. A warning named only one of them; a check added later marks two more. Most are a misread letter or a missing line; none is a wrong date or amount. In the 40-page test, 5 of 11 misses had no warning. On the small, blurry PubTabNet pictures it was worse: of 84 number cells with changed digits, 52 had no warning, and none of the 95 with a missing or misplaced number had one. No warning does not mean no mistake. Check important dates with whoever sent the notice.
- **A changed word is not always noticed.** When we changed single words ourselves ("may" for "must", another weekday), 75% were marked on the final-test pages, but only 4 of 44 Roman numerals ([details](phase8/RESULTS.md)).
- **Crossed-out words** are announced only if Patram marks them while reading, and mostly it does not: it marked 1 of 19 lines that we drew through words. An earlier version showed a crossed-out exam centre as valid.
- **Text can still be left out.** When we removed pieces of text ourselves, the app noticed 96% or more of those with 20 words or more, but only 22% of lines with up to 3 words and 14% of single table cells. Those pages had been seen before. In the final test the check won back 5 facts, but missed most of a lost table column and part of a letterhead.
- **Dense posters are the hardest.** On one conference poster (x02) a tiny change in the picture made Patram read only the headings, and 18 of 27 facts were lost, with a warning. The app now reads such a page again in two halves and got all 27, but it takes almost 7 minutes, and we have seen this repair work on one poster only ([details](phase8/RESULTS.md)).
- **Some pages are very slow.** One dense fee table takes about 7 minutes, because Patram gets stuck on it before the second try succeeds.
- English and mixed-English pages. Hindi words are not double-checked. On the one Hindi page we scored, all 11 facts were right, but one ordinary word was misread twice. Handwriting is not read reliably.
- The final test has only 38 table rows, so a few rows change the result a lot. The answer keys were written by one person and checked by nobody else.
- Slow, and needs a GPU with 16 GB.
- Do not upload identity cards, bank papers or medical records. Uploaded files stay in the memory of the computer that runs the app and are deleted about an hour after they are read. The app has no login; do not put it on the open internet as it is.

## Data and licences
- Our code: Apache 2.0 ([LICENSE](LICENSE)).
- Patram 1.5: Apache 2.0, by BharatGen; downloaded from its own page, not included here.
- The notices are public documents of the bodies that issued them. We found no reuse licence, so the scans are not included. `sources.json` files hold the links and `fetch_pages.py` downloads them. The saved outputs do contain their text.
- [PubTabNet](https://github.com/ibm-aur-nlp/PubTabNet) annotations: CDLA-Permissive-1.0. 100 of its answers are inside `phase5/phase5_results.json`.
- Only public documents were used, and no benchmark data was used for training or tuning.
