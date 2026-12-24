import json, os
from key import Q, ROWS
from scoring import grade, present, rows_ok, rows_struct
F = "/kaggle/working/phase1_results.json" if os.path.exists("/kaggle/working") else "phase1_results.json"
R = json.load(open(F)); g = {}
for n in Q:
    for i, (q, e, k) in enumerate(Q[n]): g[f"{n}.{i}"] = grade(R["qa"][f"{n}.{i}"]["text"], e, k)
gate = [g[f"{n}.0"] for n in Q]; facts = [g[f"{n}.{i}"] for n in Q for i in range(3)]; trap = [g[f"{n}.3"] for n in Q]
best = lambda n, f: max((f(R["ocr"][n][m]) for m in ("psm3", "psm6")), key=sum)
pt = {n: rows_ok(R["parse"][n]["text"], ROWS[n]) for n in ROWS}; ps = {n: rows_struct(R["parse"][n]["text"], ROWS[n]) for n in ROWS}
oc = {n: best(n, lambda t: rows_ok(t, ROWS[n])) for n in ROWS}
fl = [(n, e, k) for n in Q for _, e, k in Q[n] if e]
tot = sum(map(len, ROWS.values())); s = lambda d: sum(map(sum, d.values()))
S = {"gate_correct_of_10": gate.count("correct"), "facts_correct_of_30": facts.count("correct"), "facts_wrong": facts.count("wrong"), "facts_need_review": facts.count("review"),
     "facts_abstained": facts.count("abstained"), "traps_correct_of_10": trap.count("correct"),
     "table_rows": tot, "rows_patram": s(pt), "rows_ocr_best_mode": s(oc), "rows_patram_in_real_table_row": s(ps),
     "fact_text_present_patram": sum(present(R["parse"][n]["text"], e, k) for n, e, k in fl), "fact_text_present_ocr": sum(any(present(R["ocr"][n][m], e, k) for m in ("psm3", "psm6")) for n, e, k in fl),
     "cut_off_pages": [n for n in R["parse"] if R["parse"][n]["cut"]], "parse_sec_per_page": round(sum(v["sec"] for v in R["parse"].values()) / 10, 1)}
S["GO"] = S["gate_correct_of_10"] >= 9 and S["rows_patram"] > S["rows_ocr_best_mode"]
R["grades"], R["summary"] = g, S; json.dump(R, open(F, "w"), ensure_ascii=False, indent=1)
print(json.dumps(S, indent=1)); print("\nNot correct:")
for k, v in g.items():
    if v != "correct": n, i = k.split("."); print(k, v, "| expected:", Q[n][int(i)][1], "| got:", R["qa"][k]["text"][:120])
