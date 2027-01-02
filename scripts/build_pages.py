"""Publish only the explicit website runtime; fail on missing local HTML links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import shutil, sys, json
ROOT=Path(__file__).resolve().parents[1]
FILES=json.loads((ROOT/"scripts/pages-files.json").read_text(encoding="utf-8"))
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        self.links.extend(v for k,v in attrs if k in ("href","src","poster") and v and tag!="base")
def main():
    out=Path(sys.argv[1]).resolve()
    if out.exists(): raise SystemExit("Output must be new")
    for f in FILES:
        src=ROOT/f
        if not src.is_file(): raise SystemExit("Missing source: "+f)
        dest=out/f
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dest)
    (out/".nojekyll").touch()
    for f in FILES:
        if not f.endswith(".html"): continue
        p=Links(); p.feed((out/f).read_text(encoding="utf-8"))
        for ref in p.links:
            u=urlsplit(ref)
            if u.scheme or u.netloc or not u.path: continue
            path=unquote(u.path)
            if path.startswith("/"): raise SystemExit(f"Root-absolute link {f}: {ref}")
            d=(out/Path(f).parent/path).resolve()
            if not d.is_relative_to(out) or not d.exists(): raise SystemExit(f"Missing link {f}: {ref}")
    print(f"PAGES BUILD PASS: {len(FILES)} explicit files")
if __name__=="__main__": main()
