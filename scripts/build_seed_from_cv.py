#!/usr/bin/env python3
"""CV(docx)에서 _data/publications.yml, talks.yml, cv.yml 초기 데이터를 만든다. (1회성)

사용: python3 scripts/build_seed_from_cv.py CV.docx
- pandoc으로 본문을 텍스트로 바꾸고, 표(경력·강의·수상·과제)는 python-docx로 읽는다.
- 전화번호·추천인 연락처 등 개인 연락 정보는 가져오지 않는다.
"""
import difflib, json, re, subprocess, sys, datetime
from pathlib import Path
import docx, yaml

ROOT = Path(__file__).resolve().parent.parent
SEED = Path(__file__).resolve().parent / "seed"
cv_path = sys.argv[1]
TXT = subprocess.run(["pandoc", cv_path, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
LINES = [l.rstrip() for l in TXT.splitlines()]
Z = re.compile("[​﻿]")
clean = lambda s: re.sub(r"\s+", " ", Z.sub("", s)).strip()

def section(start_pat, end_pat):
    """start_pat 줄 다음부터 end_pat 줄 전까지."""
    s = next(i for i, l in enumerate(LINES) if re.match(start_pat, l.strip()))
    e = next((i for i in range(s + 1, len(LINES)) if re.match(end_pat, LINES[i].strip())), len(LINES))
    return LINES[s + 1:e]

HEAD = re.compile(r"^(그 외 |비등재지|3년 ?내)")
def numbered(lines):
    items, cur = [], None
    for l in lines:
        if HEAD.match(l.strip()):
            cur = None; continue
        m = re.match(r"^\s*(\d+)\.\s+(.*)", l)
        if m:
            cur = [m.group(2)]; items.append(cur)
        elif cur is not None and l.strip() and not l.startswith("+") and not l.startswith("|"):
            cur.append(l.strip())
    return [clean(" ".join(i)) for i in items]

ROLE_PAT = r"(1저자 겸 교신 저자|공동교신저자|공동교신|교신 저자|교신저자|교신|단독 저자|단독|1저자|2저자)"
def parse_tail(s):
    """끝의 괄호 묶음에서 역할·KCI-IF·피인용·수상 메모를 뽑는다."""
    m = re.search(r"\(((?:[^()]|\([^()]*\))*(?:KCI-IF|JCR-IF|피인용|등재|SSCI|SCIE|SCI|A&HCI)(?:[^()]|\([^()]*\))*)\)\s*(?:https?://\S+)?\.?\s*$", s)
    out = {}
    if not m:
        return s, out
    inner = m.group(1)
    body = s[:m.start()].rstrip()
    r = re.search(ROLE_PAT, inner)
    if r: out["role"] = r.group(1).replace(" ", "")
    c = re.search(r"피인용:\s*(\d+)", inner)
    if c: out["cv_cites"] = int(c.group(1))
    f = re.search(r"((?:KCI|JCR)-IF.*?:\s*[\d.]+)", inner)
    if f: out["impact"] = clean(f.group(1))
    idx = re.findall(r"(SSCI|SCIE|SCI Q1|SCI|A&HCI/SCOPUS|A&HCI|SCOPUS|Q1)", inner)
    if idx: out["indexing"] = "/".join(dict.fromkeys(idx))
    aw = re.search(r"피인용:\s*\d+,\s*(.+)$", inner)
    if aw: out["award"] = clean(aw.group(1))
    return body, out

DOI = re.compile(r"(10\.\d{4,9}/[^\s)]+)")
def article(txt, num, group):
    rec = {"id": f"a{num:03d}", "cv_no": num, "group": group, "raw": txt}
    body, extra = parse_tail(txt)
    rec.update(extra)
    d = DOI.search(Z.sub("", txt))
    if d: rec["doi"] = d.group(1).rstrip(".,")
    m = re.match(r"^(?P<au>.+?)\s*\((?P<yr>\d{4})\)\.?\s*(?P<rest>.*)$", body)
    if not m:
        rec["title_ko"] = body; return rec
    rec["authors"] = clean(m["au"]); rec["year"] = int(m["yr"])
    rest = m["rest"]
    if re.search(r"[가-힣]", rest.split(". ")[0]) or "<" in rest:
        mm = re.match(r"^(?P<t>.+)\.\s*<(?P<j>[^<>]+)>[.,]\s*(?P<v>.*)$", rest)
        if mm:
            rec["title_ko"] = clean(mm["t"]); rec["journal"] = clean(mm["j"]); rec["vol"] = clean(re.sub(r"https?://\S+", "", mm["v"])).rstrip(" .")
        else:
            rec["title_ko"] = clean(rest)
        rec["lang"] = "ko"
    else:
        mm = re.match(r"^(?P<t>.+?[.?])\s+(?P<j>[A-Z][^.]*?)[.,]\s*(?P<v>.*)$", rest)
        rec["lang"] = "en"
        if mm:
            rec["title_en"] = clean(mm["t"]).rstrip("."); rec["journal"] = clean(mm["j"]); rec["vol"] = clean(re.sub(r"DOI:?\s*10\S+|https?://\S+", "", mm["v"])).strip(" .,")
        else:
            rec["title_en"] = clean(rest)
    return rec

def items_with_heading(lines, headings):
    group, out = headings[0][1], []
    return out

# ---------- 1. 논문 ----------
sec = section(r"^논문 \(총", r"^단행본")
group, arts, n = "kci", [], 0
for l in sec:
    t = l.strip()
    if t.startswith("3년 내 연구 실적"): group = "kci"
    elif t.startswith("그 외 학진등재후보지"): group = "kci"
    elif t.startswith("비등재지"): group = "other"
numbered_arts = numbered(sec)
cur_group = []
# 번호는 연속(1-43)이므로 그룹은 번호 구간으로 결정: 40번부터 비등재
for i, txt in enumerate(numbered_arts, 1):
    g = "other" if i >= 40 else "kci"
    arts.append(article(txt, i, g))
assert len(arts) == 43, len(arts)

kci_seed = json.load(open(SEED / "kci_seed.json"))
for a in arts:
    k = kci_seed.get(str(a["cv_no"]))
    if k:
        a["kci_id"] = k["kci_id"]; a["kci_cites"] = k["kci_cites"]
        if k["doi"] and not a.get("doi"): a["doi"] = k["doi"]
        if k["title_en"] and a.get("lang") == "ko":
            a["title_en"] = k["title_en"]; a["title_en_source"] = "KCI"
        if a.get("lang") == "en":
            a.setdefault("title_en", k["title_en"])
ROLE_LABEL = {"단독": "단독저자", "단독저자": "단독저자", "1저자": "제1저자", "2저자": "제2저자", "1저자겸교신저자": "제1저자 겸 교신저자",
              "교신": "교신저자", "교신저자": "교신저자", "공동교신": "공동교신저자", "공동교신저자": "공동교신저자"}
for a in arts:
    if a.get("role") in ROLE_LABEL: a["role_label"] = ROLE_LABEL[a["role"]]
KCI_PAGES = {12: "137-179", 13: "31-100", 14: "41-84", 20: "55-94", 22: "179-209", 23: "145-201", 38: "234-262"}  # CV와 KCI 쪽수가 달라 KCI 값을 쓴다
for a in arts:
    if a["cv_no"] in KCI_PAGES:
        a["vol"] = re.sub(r"\d+\s*-\s*\d+$", KCI_PAGES[a["cv_no"]], a["vol"]); a["pages_source"] = "KCI"
arts[1]["note"] = "정오표: 언론정보연구 63권 3호, 199-200 (KCI ART003367851)"
for a in arts:
    if "arXiv:" in a["raw"] and not a.get("journal"):
        a["journal"] = "arXiv"; a["vol"] = re.search(r"arXiv:\d+\.\d+", a["raw"]).group(0)
# KCI에 영문 제목이 비어 있는 한국어 논문은 title_en 없음(자동 갱신이 채움)

# ---------- 2. 단행본 ----------
books = []
for i, txt in enumerate(numbered(section(r"^단행본, 연구서", r"^보고서, 편서")), 1):
    m = re.match(r"^(?P<au>.+?)\s*\((?P<d>[\d.]+)\)\.?\s*<(?P<t>.+?)>\.\s*(?P<pub>[^()]*?)\.?\s*(?:\((?P<note>.*)\))?\s*$", txt)
    b = {"id": f"b{i:03d}", "raw": txt}
    if m:
        b.update(authors=clean(m["au"]), date=m["d"].strip("."), year=int(m["d"][:4]), title_ko=clean(m["t"]), publisher=clean(m["pub"]).rstrip("."))
        note = m["note"] or ""
        isbn = re.search(r"ISBN:\s*(\d+)", note); 
        if isbn: b["isbn"] = isbn.group(1)
        c = re.search(r"피인용:\s*(\d+)", txt)
        if c: b["cv_cites"] = int(c.group(1))
        aw = re.search(r"(\d{4}년 세종도서[^)]*)", note)
        if aw: b["award"] = clean(aw.group(1))
    books.append(b)

# ---------- 3. 보고서·편서·북챕터·번역 ----------
def generic(items, prefix):
    out = []
    for i, txt in enumerate(items, 1):
        m = re.match(r"^(?P<au>.+?)\s*\((?P<d>[^)]*)\)\.?\s*(?P<rest>.*)$", txt)
        r = {"id": f"{prefix}{i:03d}", "raw": txt}
        if m:
            r["authors"] = clean(m["au"]); r["date"] = clean(m["d"])
            y = re.search(r"\d{4}", m["d"]); r["year"] = int(y.group()) if y else None
            r["text"] = clean(m["rest"])
        out.append(r)
    return out
_rep = []
for _t in numbered(section(r"^보고서, 편서", r"^학술대회 발표")):
    if _t not in _rep: _rep.append(_t)   # CV에 같은 항목이 두 번 적혀 있어 중복 제거
reports = generic(_rep, "r")
confs_all = numbered(section(r"^학술대회 발표 논문", r"^수상 및 장학"))
confs = generic(confs_all, "c")
for i, c in enumerate(confs): c["recent"] = i < 26
invited = generic(numbered(section(r"^초청 세미나 및 강연", r"^REFERENCE")), "t")

# ---------- 4. 매체 기고·프로그램 ----------
cols = generic(numbered(section(r"^매체 기고", r"^언론 보도, 인터뷰")), "m")
programs = [re.sub(r"\s*\[(link|closed)\]", "", p) for p in numbered(section(r"^프로그램/서비스 기획", r"^다큐멘터리"))]
media = []
for txt in numbered(section(r"^언론 보도, 인터뷰", r"^초청 세미나")):
    m = re.match(r"^(?P<who>.+?)\((?P<d>[\d.]+)\)\.\s*(?P<title>.*?)\.?\s*<(?P<press>[^>]+)>", txt)
    if m and m["title"].strip(" ."):
        media.append({"date": m["d"].strip("."), "title": clean(m["title"]).strip(". "), "press": m["press"], "who": clean(m["who"])})

# ---------- 5. 표 ----------
D = docx.Document(cv_path)
T = D.tables
def rows(t): return [[clean(c.text) for c in r.cells] for r in t.rows]

positions = [{"period": r[0], "title": r[1]} for r in rows(T[2]) if r[0] and r[1]]
teaching, last = [], ["", ""]
for r in rows(T[3])[1:]:
    yr, name, dept, note = r
    if dept: last[0] = dept
    teaching.append({"year": yr, "course": name, "dept": dept or last[0], "note": note})
awards, field = [], ""
for r in rows(T[4])[1:]:
    f, yr, txt = r
    if f: field = f
    awards.append({"field": field.split()[0] if field else "", "year": yr, "text": txt})
projects = []
hdr = rows(T[5])[0]
for r in rows(T[5])[1:]:
    projects.append(dict(zip(["no", "title", "funder", "period", "budget_kwon", "role", "co", "pi"], r)))
education = [clean(c) for c in [r[0] for r in rows(T[1])]]

kci_updated = datetime.date.today().isoformat()
pub = {"updated": kci_updated, "articles": arts, "books": books, "reports": reports, "conferences": confs}
(ROOT / "_data").mkdir(exist_ok=True)
def dump(name, obj):
    with open(ROOT / "_data" / name, "w", encoding="utf-8") as f:
        yaml.safe_dump(obj, f, allow_unicode=True, sort_keys=False, width=1000)
dump("publications.yml", pub)
dump("talks.yml", {"invited": invited})
dump("cv.yml", {"education": education, "positions": positions, "teaching": teaching, "awards": awards,
                "projects": projects, "columns": cols, "programs": programs, "media": media})
print({k: len(v) for k, v in pub.items() if isinstance(v, list)}, "invited", len(invited), "pos", len(positions), "teach", len(teaching), "awards", len(awards), "proj", len(projects), "cols", len(cols), "media", len(media), "prog", len(programs))
