# Notice Reader

**Turns a scanned notice into a page a screen reader can use, and says which dates, times and amounts it is not sure about.** Built on [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B) for the BharatGen Patram Innovision Hackathon 2026, Track 4 (Built for Bharat).

Many Indian education notices are published as pictures of paper. A screen reader finds nothing in them. Plain OCR gives back the words, but not the table or the headings, so a blind student hears a date sheet as a stream of numbers. Notice Reader gives back one web page with real headings, real tables, and a "Reading check" at the top.

**What we measured** (40 new notices; answer key and code frozen before any tool read them):

| | Facts right (of 315) | Table rows right (of 88) | Titles marked as headings (of 22) | Seconds a page |
|---|---|---|---|---|
| **Notice Reader** | **307** | **85** | **21** | 94.6 |
| Patram 1.5 alone | 292 | 83 | 3 | 70.9 |
| PaddleOCR, plain text | 303 | 73 | 0 | 1.4 |
| Tesseract, best of two modes | 302 | 20 | 0 | 2.5 |
| PaddleOCR document mode (PP-StructureV3) | 262 | 46 | 7 | 2.3 |
| Docling + EasyOCR | 231 | 29 | 5 | 4.7 |

On single facts we are level with good plain OCR (307 against 303 is within chance). The gain is in tables, headings and warnings. The price is time. All results, including the public benchmark: [Results](#results).

**No blind or low-vision person has tested it yet.** The plan is in [user_test/](user_test/README.md).

## Try it without a GPU
Needs Python 3.11 or later. Three real CBSE circulars are replayed from saved Patram readings. Fetching them needs the internet.

```
pip install -r requirements.txt
python fetch_pages.py samples
cd app
python web.py --saved samples/readings.json
```
Open http://127.0.0.1:7860 and upload `app/samples/date_sheet.pdf`. In this mode a new document is refused, never guessed. On Windows, set `PYTHONUTF8=1` first.

## Read a new notice
Needs about 18 GB of GPU memory in total (we used 2 x Tesla T4), [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html), and a free Hugging Face account that has accepted Patram's terms on its model page.

```
pip install -r requirements-gpu.txt
hf auth login
cd app
python web.py                                  # the web app, http://127.0.0.1:7860
python reader.py notice.pdf -o notice.html     # or one file
```
The model revision is fixed in the code. Loading took 0.5 to 2.5 minutes for us, after the first download.

**Optional second checker, PaddleOCR.** It removes most false alarms (102 marks became 16 on the 40 test pages, which we had already seen by then). It needs its own environment and a GPU; on a laptop processor it was too slow, and the app then carries on without it. On Linux, in the repository folder:
```
pip install uv
uv venv --python 3.11 app/paddle-env
uv pip install --python app/paddle-env/bin/python -r requirements-paddle.txt
uv pip install --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/
```

**On Kaggle (free GPU):** upload `phase5/phase5_patram.ipynb`, choose *GPU T4 x2*, turn the internet on, add your Hugging Face token as a secret called `HF_TOKEN`, and run all. It sets up everything above and repeats our Phase 5 run.

## Reproduce the results
```
python evaluate.py              # recomputes all our test results from saved outputs: no GPU, no internet, one to two minutes
python evaluate.py --misses     # and every single miss
```
This rescored to the same numbers on Windows (Python 3.13) and Linux (Python 3.14). We also followed this README from `git clone` on a clean Kaggle machine and repaired what broke ([phase6/RESULTS.md](phase6/RESULTS.md)). To make the readings again instead of trusting ours, on a GPU:
```
python fetch_pages.py phase4 phase5      # downloads the original public notices
python phase5/live.py --set new          # 12 pages
python phase5/live.py --set phase4       # 40 pages
```
Another GPU or library version can change a few words. `phase4/frozen/` and `phase5/frozen/` hold the code and keys as they were before each run, with checksums (`sha256sum -c SHA256.txt`). Since then only one sentence of the Reading check has changed in the engine.

Tests: `pip install -r requirements-dev.txt`, `python -m playwright install chromium` (on a new Linux machine add `--with-deps`), `python fetch_pages.py`, `python run_tests.py`. If a site does not send one of the scans (on Kaggle, ugc.gov.in did not), the tests still run.

## How it works
1. **Patram 1.5** reads the page picture (200 dpi) into simple HTML. In our test it kept more table rows together than any other tool.
2. **Tesseract** reads the page twice, on its own. A third reading of a cleaned picture, and PaddleOCR if installed, may confirm a value but never raise an alarm.
3. **The engine** (`engine/engine.py`, plain Python) compares every date, time, amount, number and e-mail address, checks that each table value stands beside the right row, and looks for merged labels that do not fit their row.
4. **Rescue.** If Patram skipped printed lines or got stuck repeating itself, the page is read again in another way.
5. **One accessible page.** The engine never corrects a value silently. A doubtful one is marked, with the other reading beside it when there is one. Readers can also ask Patram a question about the page.

## Results
| What | Where |
|---|---|
| 40 new notices against five other tools; speed, memory, cost, 4-bit | [phase4/RESULTS.md](phase4/RESULTS.md) |
| Fixes after that test, planted mistakes, 12 fresh notices, PubTabNet | [phase5/RESULTS.md](phase5/RESULTS.md) |
| Our own README on a clean machine, five new documents, one Hindi page | [phase6/RESULTS.md](phase6/RESULTS.md) |
| How it was built | [phase1](phase1/RESULTS.md), [engine](engine/RESULTS.md), [app](app/RESULTS.md) |
| How many notices are only pictures | [evidence/](evidence/notice_survey.csv) |

**In short.** On 40 new notices: 307 of 315 facts and 85 of 88 table rows right. The best plain OCR got 303 facts, which is level with ours, and 73 rows. On 12 fresh notices, after two fixes: 73 of 73 facts and 19 of 19 rows, but that is a small and easy set; a second run on a clean machine gave the same scores. On five new documents from other bodies: 41 of 46 facts, and all four silent misses were on one colourful leaflet. On 100 tables of the public PubTabNet benchmark: TEDS 0.942, against 0.944 for Patram alone and 0.867 for PP-StructureV3. So our own code does not help on those tables; what it adds is headings, a second try when Patram gets stuck, and warnings.

- **Speed and memory** (2 x Tesla T4, half precision, 40 pages): mean 94.6 s a page, median 79 s, 0.63 pages a minute; 8.3 + 9.2 GB.
- **Cost:** about $18 per 1,000 pages, counting only the two GPUs at [Google's list price](https://cloud.google.com/products/compute/gpus-pricing) of $0.35 an hour per T4 (read on 24 December 2026).
- **4-bit** (one T4, 8.6 GB): reads as well when it works, but got stuck on 11 of 40 pages instead of 2. We do not use it.
- **Automatic accessibility check** (axe-core, WCAG 2.1 A and AA): no violations on the 40 pages or the app. That does not prove the pages are usable.

## Limits
- **Mistakes can go unnoticed.** In the 40-page test, 5 of our 11 misses carried no warning. Two were Patram quietly "correcting" the printed wording. On the small, blurry PubTabNet pictures it was worse: of 84 number cells with changed digits, 52 had no warning, and none of the 95 with a missing or misplaced number had one. No warning does not mean no mistake. Check important dates with whoever sent the notice.
- **Leaflets and brochures.** On a colourful leaflet the app left out two whole boxes of text without a warning, one of them with an income limit, and still said "5 of 5 matched". The Reading check counts only what is on our page. The page now says so ("This check cannot see text that was left out"), but the app still does not notice such gaps. Use it for plain notices.
- English and mixed-English pages. Hindi words are not double-checked. On the one Hindi page we scored, all 11 facts were right, but one ordinary word was misread twice. Handwriting is not read reliably.
- 34 of the 40 test pages, and all 12 fresh ones, are from CBSE. The answer keys were written by one person and checked by nobody else.
- Slow, and needs a large GPU.
- Do not upload identity cards, bank papers or medical records. Uploaded files stay in the memory of the computer that runs the app and are deleted about an hour after they are read. The app has no login; do not put it on the open internet as it is.

## Data and licences
- Our code: Apache 2.0 ([LICENSE](LICENSE)).
- Patram 1.5: Apache 2.0, by BharatGen; downloaded from its own page, not included here.
- The notices are public documents of the bodies that issued them. We found no reuse licence, so the scans are not included. `sources.json` files hold the links and `fetch_pages.py` downloads them. The saved outputs do contain their text.
- [PubTabNet](https://github.com/ibm-aur-nlp/PubTabNet) annotations: CDLA-Permissive-1.0. 100 of its answers are inside `phase5/phase5_results.json`.
- Only public documents were used, and no benchmark data was used for training or tuning.
