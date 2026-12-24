#!/usr/bin/env python3
"""KCI와 Google Scholar에서 출판 정보를 가져와 _data/publications.yml 등을 갱신한다.

갱신하는 것
  - KCI: kci_id, 피인용(kci_cites), 영문 제목(title_en), DOI(비어 있을 때만), 쪽수(CV와 다르면 KCI 값으로 교체)
  - 표시용 피인용(cites): Scholar(gs_cites)와 KCI(kci_cites) 중 큰 값 (상단 총계는 Scholar 프로필)
  - Scholar: 논문별 피인용(gs_cites), 프로필 요약(_data/scholar_profile.yml)
  - 보고서: _data/update_report.yml (CV에만 있는 논문, 쪽수 불일치), _data/pending_kci.yml (본인 확인이 필요한 KCI 후보)

건드리지 않는 것
  - 저자, 역할, 수상, 학술지명 등 CV에서 온 값. title_en_manual: true 인 항목의 영문 제목.
  - 한쪽 사이트 조회가 실패하면 그 사이트 데이터는 이전 값을 유지하고 종료 코드 0으로 끝난다.

환경 변수(선택)
  SERPAPI_KEY     Scholar 조회를 SerpAPI로 한다 (GitHub Actions에서 가장 안정적).
  SCRAPERAPI_KEY  SerpAPI가 없을 때 scholarly를 ScraperAPI 프록시로 쓴다.
"""
import argparse, datetime, json, os, re, sys, time, difflib
from pathlib import Path
import requests, yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data"
CFG = yaml.safe_load(open(DATA / "sources.yml", encoding="utf-8"))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AcademicPagesUpdater/1.0"}
TODAY = datetime.date.today().isoformat()

def log(*a): print(*a, file=sys.stderr)
def load(name, default):
    p = DATA / name
    return yaml.safe_load(open(p, encoding="utf-8")) if p.exists() else default
def dump(name, obj):
    with open(DATA / name, "w", encoding="utf-8") as f:
        yaml.safe_dump(obj, f, allow_unicode=True, sort_keys=False, width=1000)

def norm(s):
    s = re.sub(r"<[^>]+>|&[a-z]+;", "", s or "")
    return re.sub(r"[\W_]+", "", s.lower())
def sim(a, b, same_year=False):
    a, b = norm(a), norm(b)
    L = min(len(a), len(b), 40)
    if L < (6 if same_year else 8): return 0.0
    return difflib.SequenceMatcher(None, a[:L], b[:L]).ratio()

# ------------------------------------------------------------------ KCI
KCI = "https://www.kci.go.kr"
def kci_search(sess, query):
    """KCI 논문 검색 결과(POST)를 모두 읽어 dict 목록으로 돌려준다."""
    url = KCI + "/kciportal/po/search/poArtiSearList.kci"
    sess.get(url, headers=UA, timeout=30)
    out, seen, total, page = [], set(), None, 1  # 쪽 번호는 1부터
    while page <= 20:
        body = {"poSearchBean.searType": "thesis", "poSearchBean.startPg": str(page), "poSearchBean.docsCount": "50",
                "poSearchBean.isAdvanceSearch": "false", "poSearchBean.queryText": query,
                "poSearchBean.printKeyword": query, "poSearchBean.resultForm": "Y"}
        html = sess.post(url, data=body, headers=UA, timeout=60).text
        soup = BeautifulSoup(html, "html.parser")
        if total is None:
            m = re.search(r"총\s*([\d,]+)\s*건", soup.get_text(" "))
            total = int(m.group(1).replace(",", "")) if m else 0
        page_rows, cur = [], None
        for e in soup.select("#poArtiSearList input[name]"):
            if e.get("name") == "seq":
                cur = {}; page_rows.append(cur)
            elif cur is not None:
                cur[e["name"]] = (e.get("value") or "").strip()
        new = 0
        for r in page_rows:
            if r.get("R_SYST_LOCA_ID1") and r["R_SYST_LOCA_ID1"] not in seen:
                seen.add(r["R_SYST_LOCA_ID1"]); out.append(r); new += 1
        if new == 0 or len(seen) >= total: break
        page += 1; time.sleep(1)
    return out

def kci_detail(sess, art_id):
    url = f"{KCI}/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId={art_id}"
    soup = BeautifulSoup(sess.get(url, headers=UA, timeout=60).text, "html.parser")
    h = soup.select_one("h4.content-h4")
    d = {}
    if h:
        ko = h.find("strong"); en = h.select_one("small.eng")
        d["title_ko"] = re.sub(r"\s+", " ", ko.get_text()).strip() if ko else ""
        d["title_en"] = re.sub(r"\s+", " ", en.get_text()).strip() if en else ""
    text = re.sub(r"\s+", " ", soup.get_text(" "))
    m = re.search(r"DOI\s*:\s*(10\.\S+)", text); d["doi"] = m.group(1) if m else ""
    m = re.search(r"(\d{4}), vol\.?\s*([\w.]+), no\.?\s*([\w.]+), pp\.\s*([\d\-]+)", text)
    if m: d["pages"] = m.group(4)
    m = re.search(r"분야로 논문 검색 > .*? 검색 (.*?) 초록", text)
    d["authors_block"] = m.group(1)[:300] if m else ""
    return d

def update_from_kci(pub, pending, report):
    sess = requests.Session()
    rows = []
    for q in CFG["kci_queries"]:
        rows += kci_search(sess, q)
    if not rows:
        log("KCI: 결과 없음 — 이전 데이터 유지"); return False
    log(f"KCI: {len(rows)}건 조회")
    recs = pub["articles"]
    by_id = {r["kci_id"]: r for r in recs if r.get("kci_id")}
    pend_old = {p["kci_id"]: p for p in pending}
    new_pending = []
    for r in rows:
        kid = r["R_SYST_LOCA_ID1"]
        title = r.get("R_INDE_TITL", "")
        rec = by_id.get(kid)
        if rec is None:  # 제목 유사도로 CV 항목과 연결
            for cand in recs:
                if cand.get("kci_id") or not cand.get("title_ko"): continue
                if sim(cand["title_ko"], title) >= 0.95 and cand.get("journal", "").replace(" ", "") == r.get("R_SERE_NM", "").replace(" ", ""):
                    rec = cand; rec["kci_id"] = kid; break
        cites = int(r.get("R_CITATED_IDX") or 0)
        if rec is not None:
            rec["kci_cites"] = cites
            need = (not rec.get("title_en") or rec.get("title_en_source") == "KCI" and not rec.get("title_en_manual") or not rec.get("doi")) \
                   and rec.get("lang") != "en"
            if need or not rec.get("title_en"):
                time.sleep(1)
                try: det = kci_detail(sess, kid)
                except Exception as e: log("KCI 상세 실패", kid, e); continue
                if det.get("title_en") and not rec.get("title_en_manual"):
                    rec["title_en"] = det["title_en"]; rec["title_en_source"] = "KCI"
                if det.get("doi") and not rec.get("doi"): rec["doi"] = det["doi"]
            # 쪽수 비교 (CV와 KCI가 다르면 보고)
            st, en = r.get("R_ST_PG"), r.get("R_END_PG")
            cvp = re.findall(r"(\d+)\s*[-–]\s*(\d+)", rec.get("vol", ""))
            if st and en and cvp and (cvp[-1][0], cvp[-1][1]) != (st, en):
                report["page_mismatch"].append({"cv_no": rec["cv_no"], "title": rec.get("title_ko") or rec.get("title_en"), "cv": f"{cvp[-1][0]}-{cvp[-1][1]}", "kci": f"{st}-{en}"})
                rec["vol"] = re.sub(r"\d+\s*[-–]\s*\d+(?!.*\d+\s*[-–]\s*\d+)", f"{st}-{en}", rec["vol"]); rec["pages_source"] = "KCI"   # 쪽수는 KCI 값을 따른다
        elif kid in CFG.get("kci_exclude", []):
            continue   # 본인 논문이 아니라고 확인된 ID
        else:
            if kid in pend_old: p = pend_old[kid]
            else:
                time.sleep(1)
                try: det = kci_detail(sess, kid)
                except Exception as e: log("KCI 상세 실패", kid, e); det = {}
                p = {"kci_id": kid, "title_ko": title, "title_en": det.get("title_en", ""), "journal": r.get("R_SERE_NM"),
                     "year": (r.get("R_PUBI_DT") or "")[:4], "vol": r.get("R_VOL"), "issue": r.get("R_ISSE"),
                     "pages": f'{r.get("R_ST_PG","")}-{r.get("R_END_PG","")}', "doi": det.get("doi", ""),
                     "authors_block": det.get("authors_block", ""), "first_seen": TODAY}
                hint = any(h in p["authors_block"] for h in CFG["affiliation_hints"]) and CFG["kci_author_en"].lower() in p["authors_block"].lower()
                p["likely_mine"] = bool(hint)
            p["kci_cites"] = cites
            new_pending.append(p)
    pending[:] = new_pending
    return True

# ------------------------------------------------------------------ Scholar
def scholar_via_serpapi(key):
    arts, stats, start = [], {}, 0
    while True:
        r = requests.get("https://serpapi.com/search.json", params={"engine": "google_scholar_author", "author_id": CFG["scholar_user"],
                         "num": 100, "start": start, "sort": "pubdate", "api_key": key, "hl": "en"}, timeout=60).json()
        if "articles" not in r: break
        for a in r["articles"]:
            arts.append({"title": a["title"], "year": a.get("year"), "cites": (a.get("cited_by") or {}).get("value") or 0})
        if not stats:
            t = {}
            for row in (r.get("cited_by", {}).get("table") or []):
                t.update(row)
            stats = {"citations": t.get("citations", {}).get("all"), "citations_5y": t.get("citations", {}).get("since_2021"),
                     "h_index": t.get("h_index", {}).get("all"), "h_index_5y": t.get("h_index", {}).get("since_2021"),
                     "i10_index": t.get("i10_index", {}).get("all"), "i10_index_5y": t.get("i10_index", {}).get("since_2021")}
        if len(r["articles"]) < 100: break
        start += 100
    return {"stats": stats, "papers": arts} if arts else None

def scholar_via_scholarly():
    from scholarly import scholarly, ProxyGenerator
    if os.getenv("SCRAPERAPI_KEY"):
        pg = ProxyGenerator(); pg.ScraperAPI(os.environ["SCRAPERAPI_KEY"]); scholarly.use_proxy(pg)
    a = scholarly.search_author_id(CFG["scholar_user"])
    a = scholarly.fill(a, sections=["basics", "indices", "publications"])
    papers = [{"title": p["bib"].get("title", ""), "year": p["bib"].get("pub_year"), "cites": p.get("num_citations", 0)} for p in a["publications"]]
    stats = {"citations": a.get("citedby"), "citations_5y": a.get("citedby5y"), "h_index": a.get("hindex"), "h_index_5y": a.get("hindex5y"),
             "i10_index": a.get("i10index"), "i10_index_5y": a.get("i10index5y")}
    return {"stats": stats, "papers": papers} if papers else None

def seed_scholar(path):
    papers = []
    for line in open(path, encoding="utf-8"):
        y, c, t = line.rstrip("\n").split("|", 2)
        papers.append({"title": t, "year": y, "cites": int(c)})
    return {"stats": {"citations": 499, "citations_5y": 311, "h_index": 11, "h_index_5y": 10, "i10_index": 15, "i10_index_5y": 10}, "papers": papers}

def fetch_scholar():
    try:
        if os.getenv("SERPAPI_KEY"): return scholar_via_serpapi(os.environ["SERPAPI_KEY"])
        return scholar_via_scholarly()
    except Exception as e:
        log("Scholar 조회 실패:", repr(e)); return None

def short_title(rec):
    t = rec.get("text", "")
    return t.split(". ")[0] if t else ""

def apply_scholar(pub, gs, report):
    rows = gs["papers"]
    thr = CFG["scholar_match_threshold"]
    used = set()
    def cands(rec):
        c = [rec.get("title_ko"), rec.get("title_en"), short_title(rec)]
        return [x for x in c if x]
    groups = [("articles", pub["articles"]), ("books", pub["books"]), ("reports", pub["reports"]), ("conferences", pub["conferences"])]
    for gname, recs in groups:
        for rec in recs:
            tot, hit = 0, False
            for i, row in enumerate(rows):
                parts = [p for p in re.split(r"\s*/\s*|\s*\[", row["title"]) if p.strip()] or [row["title"]]
                ry = int(row["year"]) if str(row.get("year") or "").isdigit() else None
                same = ry is not None and rec.get("year") == ry
                if ry and rec.get("year") and abs(ry - rec["year"]) > 1: continue
                if any(sim(c, p, same) >= thr for c in cands(rec) for p in parts):
                    tot += int(row["cites"] or 0); hit = True; used.add(i)
            rec["gs_cites"] = tot if hit else None
            rec["in_scholar"] = hit
    report["scholar_unmatched"] = [{"title": r["title"], "year": r["year"], "cites": r["cites"]} for i, r in enumerate(rows) if i not in used]

def finalize_cites(pub):
    """논문별 표시용 피인용 수 = Google Scholar와 KCI 중 큰 값 (KCI는 연 단위로 갱신되어 Scholar가 더 클 때가 많다).
    상단의 총 인용 수만 Google Scholar 프로필 값(_data/scholar_profile.yml)을 그대로 쓴다."""
    for g in ("articles", "books", "reports", "conferences"):
        for rec in pub.get(g, []):
            c = {"Scholar": rec.get("gs_cites"), "KCI": rec.get("kci_cites")}
            c = {k: v for k, v in c.items() if v is not None}
            if c:
                src = max(c, key=lambda k: (c[k], k == "Scholar"))
                rec["cites"], rec["cites_source"] = c[src], src
            else:
                rec.pop("cites", None); rec.pop("cites_source", None)

FEATURED_N = 5

def order_articles(pub):
    """논문 배열: 피인용 상위 FEATURED_N편(featured)을 피인용 내림차순으로 먼저, 나머지는 최신순(연도 내림차순, 동률은 CV 번호순)."""
    arts = pub.get("articles", [])
    for r in arts:
        r.pop("featured", None)
    key_c = lambda r: (-(r.get("cites") or 0), -int(r.get("year") or 0), r.get("cv_no") or 0)
    top = [r for r in sorted(arts, key=key_c) if (r.get("cites") or 0) > 0][:FEATURED_N]
    ids = {id(r) for r in top}
    rest = sorted((r for r in arts if id(r) not in ids), key=lambda r: (-int(r.get("year") or 0), r.get("cv_no") or 0))
    for r in top:
        r["featured"] = True
    pub["articles"] = top + rest

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-kci", action="store_true"); ap.add_argument("--skip-scholar", action="store_true")
    ap.add_argument("--scholar-seed", help="연도|인용|제목 형식의 텍스트로 Scholar 조회를 대신한다(초기 시드용)")
    a = ap.parse_args()
    pub = load("publications.yml", None)
    if pub is None: sys.exit("publications.yml이 없습니다. build_seed_from_cv.py를 먼저 실행하세요.")
    pending = load("pending_kci.yml", []) or []
    report = {"page_mismatch": [], "scholar_unmatched": [], "cv_only": [], "status": {}}
    ok_kci = ok_gs = False
    if not a.skip_kci:
        try: ok_kci = update_from_kci(pub, pending, report)
        except Exception as e: log("KCI 갱신 실패:", repr(e))
    if not a.skip_scholar:
        gs = seed_scholar(a.scholar_seed) if a.scholar_seed else fetch_scholar()
        if gs:
            ok_gs = True
            apply_scholar(pub, gs, report)
            dump("scholar_profile.yml", {"updated": TODAY, "profile": CFG["scholar_user"], **gs["stats"]})
        else:
            log("Scholar: 이전 데이터 유지")
    for rec in pub["articles"]:
        if not rec.get("kci_id") and rec.get("group") == "kci" and not rec.get("in_scholar"):
            report["cv_only"].append(rec.get("title_ko") or rec.get("title_en"))
    report["status"] = {"kci": "ok" if ok_kci else "skipped/failed", "scholar": "ok" if ok_gs else "skipped/failed", "run": TODAY}
    if ok_kci or ok_gs:
        pub["updated"] = TODAY
        pub["sources"] = {"kci": TODAY if ok_kci else pub.get("sources", {}).get("kci"), "scholar": TODAY if ok_gs else pub.get("sources", {}).get("scholar")}
    finalize_cites(pub)
    order_articles(pub)
    dump("publications.yml", pub); dump("pending_kci.yml", pending); dump("update_report.yml", report)
    log("완료:", report["status"], "| 확인 필요 KCI 후보", len(pending), "| 쪽수 불일치", len(report["page_mismatch"]))

if __name__ == "__main__":
    main()
