"""python live.py [--set new|phase4] [--limit N]: reads the pages again on this computer's GPU with the code in app/ and engine/, then scores them.
Needs what the README lists under "Read a new notice". The answers may differ a little from ours on another GPU or library version."""
import argparse, json, pathlib, statistics as st, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "app"), str(R / "engine"), str(R / "phase4")]
def run(pages, model, out):
    import reader
    D = {}
    for f in pages:
        t = time.time(); r = reader.read_document([reader.open_pages(f.read_bytes())[0]], model); D[f.stem] = {"html": r["html"], "seconds": round(time.time() - t, 1)}
        out.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); print(f.stem, D[f.stem]["seconds"], "s", flush=True)
    return D
def show(D, key):
    if key == "new": import key_new; sys.modules["key"] = key_new
    import score as S
    T, L = S.total({n: d["html"] for n, d in D.items()}, "html", [n for n in S.K if n in D]); s = [d["seconds"] for d in D.values()]
    print(f"pages {len(D)}  facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T.get('title_right', 0)}/{T.get('title', 0)}  s/page mean {st.mean(s):.1f} median {st.median(s):.1f}")
    for n, d in L.items():
        for x in d["lost"] + d["bad"]: print("  missed", n, x)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--set", default="new", choices=["new", "phase4"]); a.add_argument("--limit", type=int); a = a.parse_args(); sys.path.insert(0, str(H))
    F = sorted((H / "pages" if a.set == "new" else R / "phase4/pages").glob("*.jpg"))[:a.limit]
    if not F: sys.exit("No page pictures. Run: python fetch_pages.py " + ("phase5" if a.set == "new" else "phase4"))
    import reader
    try: M = reader.Patram()
    except (RuntimeError, ImportError) as e: sys.exit(f"Error: {e}. See the README, \"Read a new notice\".")
    show(run(F, M, H / f"live_{a.set}.json"), a.set)
