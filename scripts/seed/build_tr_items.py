#!/usr/bin/env python3
"""발표·강연·보고서·기고 번역을 _data/tr_items.yml 로 만든다.
원문(publications.yml 등)을 건드리지 않으므로 주간 갱신이 번역을 덮어쓰지 않는다.
번역 사전: scripts/seed/tr_seg_*.txt  ('원문 ||| en ||| ja ||| zh' 한 줄 한 문장)."""
import yaml, re, glob, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import tr_misc as M
from pathlib import Path
R = Path(__file__).resolve().parents[2]
D = R / "_data"
seg = {}
for f in sorted(glob.glob(str(R / "scripts/seed/tr_seg_*.txt"))):
    for ln in Path(f).read_text(encoding="utf-8").splitlines():
        if not ln.strip(): continue
        p = [x.strip() for x in ln.split("|||")]
        assert len(p) == 4, ln[:60]
        seg[p[0]] = p[1:]
def split(s):
    return [x.strip() for x in re.split(r'(?<=[^\d])\.\s+|\.$', s.strip()) if x and x.strip()]
pub = yaml.safe_load((D / "publications.yml").read_text(encoding="utf-8"))
tal = yaml.safe_load((D / "talks.yml").read_text(encoding="utf-8"))
cv = yaml.safe_load((D / "cv.yml").read_text(encoding="utf-8"))
hang = lambda s: bool(re.search("[가-힣]", s or ""))
items = [(x["id"], x["text"]) for x in pub["conferences"] if hang(x["text"])]
items += [(x["id"], x["text"]) for x in tal["invited"]]
items += [(x["id"], x["text"]) for x in pub["reports"]]
items += [(x["id"], x["text"]) for x in cv["columns"]]
out, miss = {}, set()
for i, t in items:
    ss = split(t)
    e = {}
    for k, L in enumerate(("en", "ja", "zh")):
        parts = []
        for s in ss:
            if s in seg: parts.append(seg[s][k])
            else: miss.add(s); parts.append(s)
        sep = ". " if L == "en" else "。" if False else ". "
        e[L] = ". ".join(parts) + "."
    out[i] = e
if miss:
    print("MISSING", len(miss)); [print(" ", m) for m in sorted(miss)]
    sys.exit(1)
for bid,(t,pb) in M.BOOKS.items():
    pb = pb or M.KPF
    out[bid] = {"en":t[0],"ja":t[1],"zh":t[2],"pub_en":pb[0],"pub_ja":pb[1],"pub_zh":pb[2]}
for (d,pr),t,pp in M.MEDIA:
    out[d+"|"+pr] = {"en":t[0],"ja":t[1],"zh":t[2],"press_en":pp[0],"press_ja":pp[1],"press_zh":pp[2]}
(D / "names.yml").write_text("# 공저자 로마자 표기와 학술지 영문명 (scripts/seed/tr_misc.py 가 생성)\n"+yaml.safe_dump({"people":[{"ko":k,"en":v} for k,v in M.NAMES.items()],"journals":M.JOURNALS},allow_unicode=True,sort_keys=False,width=1000),encoding="utf-8")
(D / "tr_items.yml").write_text("# 발표·강연·보고서·기고 번역 (scripts/seed/build_tr_items.py 가 생성)\n" + yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
print(len(out), "items")

# 일·중 표기 현지화(기관·학회·장소 이름)
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import localize as _l
_l.run("_data/tr_items.yml")
