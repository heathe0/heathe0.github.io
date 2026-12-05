# -*- coding: utf-8 -*-
"""scripts/seed/tr_cv.py 의 번역을 _data/cv.yml 에 *_en, *_ja, *_zh 필드로 넣는다. 여러 번 실행해도 결과가 같다."""
import sys, yaml, os
sys.path.insert(0, os.path.dirname(__file__))
import tr_cv as T
L = ("en", "ja", "zh")
P = os.path.join(os.path.dirname(__file__), "..", "..", "_data", "cv.yml")
c = yaml.safe_load(open(P, encoding="utf-8"))
def put(rec, key, tr):
    for l, v in zip(L, tr): rec[f"{key}_{l}"] = v
assert len(c["positions"]) == len(T.POSITIONS)
for r, tr in zip(c["positions"], T.POSITIONS): put(r, "title", tr)
assert len(c["awards"]) == len(T.AWARDS)
for r, (f, t) in zip(c["awards"], T.AWARDS):
    put(r, "field", f); put(r, "text", t)
    if r["year"] in T.AWARD_YEARS: put(r, "year", T.AWARD_YEARS[r["year"]])
for r in c["teaching"]:
    put(r, "course", T.TEACHING_COURSE[r["course"]]) if r["course"] in T.TEACHING_COURSE else (_ for _ in ()).throw(KeyError(r["course"]))
    put(r, "dept", T.TEACHING_DEPT[r["dept"]])
    if r["note"]:
        n = T.TEACHING_NOTE.get(r["note"], (r["note"],) * 3)
        put(r, "note", n)
assert len(c["projects"]) == len(T.PROJECTS)
for r, tr in zip(c["projects"], T.PROJECTS):
    put(r, "title", tr); put(r, "funder", T.FUNDER[r["funder"]]); put(r, "role", T.ROLE[r["role"]])
assert len(c["education"]) == len(T.EDUCATION)
c["education_tr"] = [dict(zip(L, tr)) for tr in T.EDUCATION]
assert len(c["programs"]) == len(T.PROGRAMS)
c["programs_tr"] = [dict(zip(L, tr)) for tr in T.PROGRAMS]
yaml.safe_dump(c, open(P, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False, width=1000)
print("ok")
