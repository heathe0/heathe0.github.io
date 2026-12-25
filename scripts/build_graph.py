# -*- coding: utf-8 -*-
"""_data/*.yml → assets/data/research-map-{ko,en,ja,zh}.json (연구지도). 배포할 때마다 다시 만든다.
키워드가 하나도 안 잡힌 항목은 화면에 출력하므로 _data/graph.yml 의 keywords 나 overrides 에 추가한다."""
import json, os, re, sys, yaml
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
load = lambda n: yaml.safe_load(open(os.path.join(R, "_data", n), encoding="utf-8"))
G, P, C, T = load("graph.yml"), load("publications.yml"), load("cv.yml"), load("talks.yml")
KW = [(n, f, re.compile(p, re.I)) for n, f, p in G["keywords"]]
FIELD = {n: f for n, f, _ in KW}
PROJ = {str(p["no"]): p for p in C["projects"]}

def title_of(r):
    t = r.get("title_ko") or r.get("title_en")
    if t: return t.strip(), None
    t = re.sub(r"^\[[^\]]*\]\.?\s*", "", r["text"]).strip()
    m = re.search(r"(?<![0-9A-Z])\.\s+(?=\S)|\. (?=<)|(?<=\?) (?=한국[가-힣]+학회)", t)
    m2 = re.search(r", (?=20\d\d Inter)|\. (?=20\d\d Inter)", t)
    if m2: m = m2
    a, b = (t[:m.start()], t[m.end():]) if m else (t, "")
    return a.strip().rstrip("."), b.strip()

def authors_of(r):
    if r["id"] in G["author_override"]: return G["author_override"][r["id"]]
    s = (r.get("authors") or "").replace(" 편", "")
    west = re.findall(r"[A-Z][A-Za-z]+, [A-Z]\.(?:-[A-Z]\.)*", s)
    names = west or [x.strip().strip(".") for x in s.split(",") if x.strip()]
    al = {**G["authors"]["all"], **(G["authors"].get(r["id"]) or {})}
    return [al.get(n, n) for n in names]

def keywords_of(r, title):
    if r["id"] in G["overrides"]: return G["overrides"][r["id"]]
    return [n for n, f, p in KW if p.search(title)]

items, none = [], []
def add(r, typ):
    title, rest = title_of(r)
    kw = keywords_of(r, title)
    if not kw: none.append((r["id"], title))
    kci, gs = r.get("kci_cites"), r.get("gs_cites")
    kci = G["kci_books"].get(r["id"], kci); gs = G["scholar_fix"].get(r["id"], gs)
    venue = ", ".join(x for x in (r.get("journal"), r.get("vol")) if x) or r.get("publisher") or rest or ""
    raw = r.get("raw", "")
    doi = r.get("doi") or (re.search(r"10\.\d{4,}/[^\s,)]+", re.sub("[\u200b\ufeff]", "", raw)) or [None])[0]
    it = {"id": r["id"], "t": typ, "title": title, "en": r.get("title_en") if r.get("title_ko") else None, "year": r.get("year") or None,
          "date": str(r.get("date") or r.get("year") or ""), "au": authors_of(r), "venue": re.sub(r"\s+", " ", venue).strip(" ."), "role": r.get("role_label"),
          "impact": r.get("impact"), "kci": kci, "gs": gs, "kw": kw, "f": FIELD.get(kw[0]) if kw else None,
          "aw": G["awards"].get(r["id"]), "kciUrl": ("https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=" + r["kci_id"]) if r.get("kci_id") else None,
          "doi": doi}
    pj = [f'{PROJ[n]["title"]} ({PROJ[n]["funder"]}, {PROJ[n]["period"]})' for n in G["projects"].get(r["id"], [])]
    if pj: it["pj"] = pj
    if it["year"] is None: it["year"], it["forth"] = max(x["year"] or 0 for x in P["articles"]), True
    items.append({k: v for k, v in it.items() if v not in (None, "", [])})

for r in P["articles"]: add(r, "국문 논문" if re.search("[가-힣]", title_of(r)[0]) else "영어 논문")
for r in P["books"]: add(r, "저서·연구서")
for r in P["reports"]: add(r, "보고서·북챕터")
for r in P["conferences"]: add(r, "학술대회 발표")
for r in C["columns"]: add(r, "매체 기고")
for r in T["invited"]: add(r, "초청 강연")
for d in G["theses"]:
    items.append({"id": d["id"], "t": "학위논문", "title": d["title"], "year": d["year"], "date": str(d["year"]), "au": ["박대민"], "venue": d["venue"], "gs": d["gs"], "kw": d["kw"], "f": FIELD[d["kw"][0]], **({"aw": G["awards"][d["id"]]} if d["id"] in G["awards"] else {})})
ky = dict(G["kci_by_year"]); ky.pop("basis")
I, S18 = load("graph_i18n.yml"), load("i18n.yml")
TRI, TRP, NM = load("tr_items.yml"), load("tr_papers.yml")["titles"], load("names.yml")
ROM = {**{x["ko"]: x["en"] for x in NM["people"]}, **I["names"]}
LANGS = ("ko", "en", "ja", "zh")
REC = {r["id"]: r for g in ("articles", "books", "reports", "conferences") for r in P[g]}
hangul = lambda s: bool(re.search("[가-힣]", s or ""))
missing = set()

def localize(it, L):
    """항목 하나를 L 언어로 바꾼다. title=그 언어 제목, en=원제(둘째 줄)."""
    d = dict(it); d["rc"] = it.get("role"); k = LANGS.index(L) - 1
    if L == "ko": return d
    r, tr, orig = REC.get(it["id"], {}), TRI.get(it["id"], {}), it["title"]
    if it["id"] in I["items"]: title, venue = I["items"][it["id"]][k]
    elif it["id"][0] == "a":
        title = (r.get("title_en") or I["en_titles"].get(it["id"])) if L == "en" else TRP.get(it["id"], {}).get(L)
        jn, vol = r.get("journal") or "", r.get("vol") or ""
        venue = ", ".join(x for x in (NM["journals"].get(jn, jn) if L == "en" else jn, vol.replace("권 ", "(").replace("호", ")").replace("권", "")) if x)
    elif "pub_" + L in tr: title, venue = tr[L], tr["pub_" + L]
    elif L in tr:
        p = re.sub(r"^\[[^\]]*\]\.?\s*", "", tr[L]); p = re.split(r"\. |(?<=[?？])\s*(?=20\d\d |韩国|韓国)", p, maxsplit=1)
        title, venue = p[0].rstrip("."), (p[1] if len(p) > 1 else "").strip(" .")
    else: title, venue = orig, it.get("venue", "")
    if not title or (hangul(title) and L != "ko"): missing.add((it["id"], L, title)); title = title or orig
    d["title"], d["venue"] = title, venue
    d["en"] = orig if orig != title else None
    if it.get("role"): d["role"] = S18["roles"].get(it["role"], {}).get(L, it["role"])
    if it.get("impact"): d["impact"] = it["impact"].replace("(2년)", "(2-yr)")
    if it.get("aw"): d["aw"] = [I["awards"][a][k] for a in it["aw"]]
    if it.get("pj"): d["pj"] = [f'{PROJ[n]["title_" + L]} ({PROJ[n]["funder_" + L]}, {PROJ[n]["period"]})' for n in G["projects"][it["id"]]]
    return d

OUT = os.path.join(R, "assets", "data"); os.makedirs(OUT, exist_ok=True)
for n, L in enumerate(LANGS):
    loc = [{k: v for k, v in localize(it, L).items() if v not in (None, "", [])} for it in items]
    au = sorted({a for it in items for a in it["au"]})
    out = {"updated": str(P["updated"]), "fields": {k: v[n] for k, v in I["fields"].items()}, "kwField": FIELD,
           "types": {k: v[n] for k, v in I["types"].items()}, "ui": {k: v[n] for k, v in I["ui"].items()},
           "names": {**{a: ROM[a] for a in au if L == "en" and a in ROM}, **({k: v[n - 1] for k, v in I["keywords"].items()} if n else {})},
           "items": loc, "kciYear": {str(k): v for k, v in ky.items()}}
    json.dump(out, open(os.path.join(OUT, f"research-map-{L}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    if n: missing |= {(k, L, "키워드 번역 없음") for k in FIELD if k not in I["keywords"]}
print(len(items), "항목 |", "키워드 없음", len(none), "| 번역 확인 필요", len(missing))
for i, t in none: print("  ", i, t[:80])
for m in sorted(missing, key=str): print("   번역", *m)
if "-v" in sys.argv:
    for x in items: print(x["id"], x["year"], x["title"][:48], "|", x["kw"] if "kw" in x else "-", "|", ",".join(x["au"])[:40], "|", x["venue"][:30] if "venue" in x else "")
