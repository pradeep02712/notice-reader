import json, sys, time, glob, os
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, EasyOcrOptions
from docling.document_converter import DocumentConverter, ImageFormatOption
o = PdfPipelineOptions(); o.do_ocr = True; o.do_table_structure = True; o.ocr_options = EasyOcrOptions(lang=["en"])
t = time.time(); C = DocumentConverter(format_options={InputFormat.IMAGE: ImageFormatOption(pipeline_options=o)}); D = {"pages": {}, "seconds": {}}
F = sys.argv[2:]; C.convert(F[0]); D["load_s"] = round(time.time() - t, 1)
for f in F:
    n = os.path.basename(f)[:3]; t = time.time()
    try: D["pages"][n] = C.convert(f).document.export_to_html()
    except Exception as e: D["pages"][n] = ""; D.setdefault("errors", {})[n] = repr(e)[:300]
    D["seconds"][n] = round(time.time() - t, 2); json.dump(D, open(sys.argv[1], "w"), ensure_ascii=False)
print("docling", len(F), "pages", sum(D["seconds"].values()), "s", D.get("errors"))
