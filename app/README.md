# The app

`web.py` is the web app, `reader.py` reads one file from the command line, `ppocr_worker.py` runs PaddleOCR in its own Python. Set-up is in the [main README](../README.md).

    python web.py                                   # http://127.0.0.1:7860
    python reader.py notice.pdf -o notice.html --save readings.json
    python reader.py notice.pdf --saved readings.json -o notice.html      # replay, no GPU

PaddleOCR is looked for in `app/paddle-env`, or in the Python named by the setting `NOTICE_PADDLE_PYTHON`. If it is missing, fails or is too slow, the app goes on without it. If the GPU is full, it is left out for that page only.

Patram runs in 4-bit on one 16 GB GPU. Set `NOTICE_FULL=1` for half precision, which needs two.

Limits per file: 20 pages, 20 MB. Saved readings are found by the exact pixels of the page, so keep `pypdfium2` at the pinned version. A changed page is refused, never guessed.
