"""python live.py [--set new|phase4|phase7] [--limit N] [--alone]: reads the pages again on this computer's GPU with the code in app/ and engine/, then scores them.
phase7 is the final test of 30 notices. --alone asks Patram 1.5 for the same pages without our code, for comparison.
Needs what the README lists under "Read a new notice". The answers may differ a little from ours on another GPU or library version."""
import argparse, json, pathlib, statistics as st, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "app"), str(R / "engine"), str(R / "phase4")]
def run(pages, model, out, alone=False):
    import reader
    D = {}
    for f in pages:
        t = time.time(); im = reader.open_pages(f.read_bytes())[0]; r = {"html": model.read(im, careful=True)[0]} if alone else reader.read_document([im], model); D[f.stem] = {"html": r["html"], "seconds": round(time.time() - t, 1), **({} if alone else {"saved": [{k: v for k, v in s.items() if k != "boxes"} for s in r["saved"].values()]})}
        out.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); print(f.stem, D[f.stem]["seconds"], "s", flush=True)
    return D
def show(D, key):
    if key == "new": import key_new; sys.modules["key"] = key_new
    if key == "phase7":
        sys.path.append(str(R / "phase7/frozen")); import key7_before_run as k7; sys.modules["key"] = k7          # at the end of the path: that folder also holds the old app
        hid = [f for k in k7.K.values() for f in k["facts"] if f.startswith(("HIDDENMO", "hidden_"))]          # private contacts, replaced in the public key; a new reading holds the printed ones
        for k in k7.K.values(): k["facts"] = [f for f in k["facts"] if f not in hid]
        if hid: print(f"{len(hid)} facts are left out: private phone numbers and e-mail addresses that the public key does not show. The full test has 382.")
    import score as S
    T, L = S.total({n: d["html"] for n, d in D.items()}, "html", [n for n in S.K if n in D]); s = [d["seconds"] for d in D.values()]
    print(f"pages {len(D)}  facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T.get('title_right', 0)}/{T.get('title', 0)}  s/page mean {st.mean(s):.1f} median {st.median(s):.1f}")
    if bad := [n for n, d in D.items() if "could not be read" in d["html"]]: print(f"WARNING: {len(bad)} pages could not be read at all ({' '.join(bad)}). See the messages above; if the GPU was full, close other programs that use it.")
    for n, d in L.items():
        for x in d["lost"] + d["bad"]: print("  missed", n, x)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--set", default="new", choices=["new", "phase4", "phase7"]); a.add_argument("--alone", action="store_true"); a.add_argument("--limit", type=int); a = a.parse_args(); sys.path.insert(0, str(H))
    F = [f for f in sorted((H / "pages" if a.set == "new" else R / a.set / "pages").glob("*.jpg")) if f.stem != "x03"][:a.limit]          # x03 is a page from practice, left out of the final test
    if not F: sys.exit("No page pictures. Run: python fetch_pages.py " + ("phase5" if a.set == "new" else a.set))
    import reader
    try: M = reader.Patram()
    except (RuntimeError, ImportError) as e: sys.exit(f"Error: {e}. See the README, \"Read a new notice\".")
    show(run(F, M, H / f"live_{a.set}{'_alone' if a.alone else ''}.json", a.alone), a.set)
