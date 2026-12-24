A = " ".join(F)
for k, py in (("docling", "docl"), ("paddle", "padd")):
    if READY.get(k):
        sh(f"/tmp/{py}/bin/python run_{k}.py /tmp/{k}.json {A}", 7200)
        try: L[k] = json.load(open(f"/tmp/{k}.json"))
        except Exception as e: L[k] = {"failed": repr(e)}
    sh(f"uv pip freeze --python /tmp/{py}/bin/python > /tmp/{py}.txt"); L[k + "_versions"] = [x for x in open(f"/tmp/{py}.txt").read().split() if x.split("==")[0].lower() in ("docling", "easyocr", "torch", "paddleocr", "paddlex", "paddlepaddle", "paddlepaddle-gpu", "docling-ibm-models")]; save()
print("TOOLS DONE", {k: len(L.get(k, {}).get("pages", {})) for k in ("docling", "paddle")})
