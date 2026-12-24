"""Page pictures for the tests. These tests replay saved readings, so when a site does not give out its scan today, a blank page can take its place."""
import pathlib
from PIL import Image
NOTICES = pathlib.Path(__file__).resolve().parent.parent / "phase1/notices"
def picture(n):
    f = NOTICES / f"{n}.jpg"
    if f.exists(): return Image.open(f).convert("RGB")
    print(f"note: {f.name} was not downloaded, a blank page stands in for it"); return Image.new("RGB", (1600 + int(n[1:]), 2200), (250, 250, 250))
