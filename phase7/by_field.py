"""Accuracy by kind of fact, for the final test (30 notices) and the 40 notices of Phase 4. Same outputs, key and scoring as before; only the sorting is new,
and it was made after the tests. Run: python by_field.py"""
import json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "engine")]
import engine
KINDS = ["Dates and times", "Amounts", "Phone, e-mail, web", "Reference and other numbers", "Names and other text"]
def kind(f):
    """One fact, one kind: the first that fits, in this order."""
    if re.search(r"@|www\.|https?:|hidden_|HIDDENMO", f) or re.fullmatch(r"[\d\s/,()+-]*\d{6,}[\d\s/,()+-]*", f) and len(re.sub(r"\D", "", f)) in (8, 10, 11, 12, 22): return KINDS[2]
    if re.search(r"₹|\brs\b|\busd\b|/-|\binr\b", f, re.I): return KINDS[1]
    if any(k in ("date", "time") for _, _, k, _ in engine.values(f)): return KINDS[0]
    return KINDS[3] if re.search(r"\d", f) else KINDS[4]
def table(name, K, SYS):
    import score as S
    C = {k: sum(kind(f) == k for p in K.values() for f in p["facts"]) for k in KINDS}; nr = sum(len(p["rows"]) for p in K.values()); nt = sum(bool(p["title"]) for p in K.values())
    print(f"\n{name}\n| | " + " | ".join(f"{k} ({C[k]})" for k in KINDS) + f" | Table rows ({nr}) | Title is a heading ({nt}) |\n|" + "---|" * (len(KINDS) + 3))
    for s, outs, k in SYS:
        T, D = S.total(outs, k); lost = [kind(f) for d in D.values() for f in d["lost"]]; print(f"| {s} | " + " | ".join(str(C[k] - lost.count(k)) for k in KINDS) + f" | {T['rows_right']} | {T['title_right']} |")
if __name__ == "__main__":
    if len(sys.argv) == 1:
        P = [subprocess.Popen([sys.executable, __file__, a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8") for a in ("final", "forty")]; [print(p.communicate()[0]) for p in P]; sys.exit(max(p.returncode for p in P))
    if sys.argv[1] == "final": import score_test as T; table("Final test, 30 notices", T.key7.K, [(s, o, k) for s, o, k, _ in T.SYS])
    else:
        sys.path.insert(0, str(R / "phase4")); import key; rd = lambda p: json.loads((R / p).read_text(encoding="utf-8")); r = rd("phase4/phase4_results.json"); b = rd("phase7/baseline_plain.json")
        table("Phase 4, 40 notices (earlier version of the app)", key.K, [("Our app", {n: d["html"] for n, d in r["ours"].items()}, "html"), ("Patram alone, asked plainly", {n: (v if isinstance(v, str) else v["html"]) for n, v in b["pages"].items()}, "html"), ("PaddleOCR text", rd("phase4/phase4_ppocr.json")["pages"], "text"), ("Tesseract", {n: d["raw"]["ocr"][1] for n, d in r["ours"].items()}, "text")])
