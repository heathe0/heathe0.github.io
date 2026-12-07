#!/usr/bin/env python3
"""기관·학회 공식명 레지스트리 적용.
- cv.yml(경력·수상·강의·과제)의 영/일/중 문구에서 초안 기관명을 공식 표기로 바꾼다.
- 공식 한자가 있으면 한자, 없으면 '한국어 (영문)'. 영문 페이지는 공식 영문명.
- _data/orgs.yml 에 링크 대상(일치 문자열·URL)을 쓴다. 템플릿 _includes/org.html 이 링크를 만든다.
다시 실행해도 같은 결과(이미 바뀐 문구는 건드리지 않는다)."""
import yaml, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]
P = R / "_data" / "cv.yml"
c = yaml.safe_load(P.read_text(encoding="utf-8"))

# key: (url, [ko 표기], en초안|None, en최종, ja초안, zh초안, 한자|None)
# 한자 None 이면 ja/zh 최종 = "한국어 (English)"
O = [
 ("kwangwoon","https://www.kw.ac.kr",["광운대학교"],"Kwangwoon University","Kwangwoon University","光云大学校","光云大学","光雲大學校"),
 ("sunmoon","https://www.sunmoon.ac.kr",["선문대학교"],"Sun Moon University","Sun Moon University","鮮文大学校","鲜文大学","鮮文大學校"),
 ("snu","https://www.snu.ac.kr",["서울대학교"],"Seoul National University","Seoul National University","ソウル大学校","首尔大学","서울大學校"),
 ("hanyang","https://www.hanyang.ac.kr",["한양대학교"],"Hanyang University","Hanyang University","漢陽大学校","汉阳大学","漢陽大學校"),
 ("kookmin","https://www.kookmin.ac.kr",["국민대학교"],"Kookmin University","Kookmin University","国民大学校","国民大学","國民大學校"),
 ("knou","https://www.knou.ac.kr",["방송통신대학교"],"Korea National Open University","Korea National Open University","放送通信大学校","韩国放送通信大学","韓國放送通信大學校"),
 ("hkbu","https://www.hkbu.edu.hk",["홍콩침례대학교"],"Hong Kong Baptist University","Hong Kong Baptist University","香港バプテスト大学","香港浸会大学","香港浸會大學"),
 ("yale","https://www.yale.edu",["Yale University"],"Yale University","Yale University","イェール大学","耶鲁大学","耶魯大學","예일대학교"),
 ("kpf","https://www.kpf.or.kr",["한국언론진흥재단","한국언론 진흥재단"],"Korea Press Foundation","Korea Press Foundation","韓国言論振興財団","韩国言论振兴财团","韓國言論振興財團","한국언론진흥재단"),
 ("nrf","https://www.nrf.re.kr",["한국연구재단"],"National Research Foundation of Korea","National Research Foundation of Korea","韓国研究財団","韩国研究财团","韓國研究財團","한국연구재단"),
 ("mcst","https://www.mcst.go.kr",["문화체육관광부"],"Ministry of Culture, Sports and Tourism","Ministry of Culture, Sports and Tourism","文化体育観光部","文化体育观光部","文化體育觀光部"),
 ("kcc","https://www.kcc.go.kr",["방송통신위원회"],"Korea Communications Commission","Korea Communications Commission","放送通信委員会","广播通信委员会","放送通信委員會","방송통신위원회"),
 ("moest",None,["교육과학기술부"],"Ministry of Education, Science and Technology","Ministry of Education, Science and Technology","教育科学技術部","教育科学技术部",None,"교육과학기술부"),
 ("nia_old","https://www.nia.or.kr",["한국정보화진흥원","한국정보화 진흥원"],"National Information Society Agency","National Information Society Agency","韓国情報化振興院","韩国信息化振兴院","韓國情報化振興院","한국정보화진흥원"),
 ("nia_new","https://www.nia.or.kr",["한국지능정보사회진흥원","한국지능정보 사회진흥원"],"National Information Society Agency","National Information Society Agency","韓国知能情報社会振興院","韩国智能信息社会振兴院","韓國知能情報社會振興院","한국지능정보사회진흥원"),
 ("kofac","https://www.kofac.re.kr",["한국과학창의재단","한국 과학창의재단"],"Korea Foundation for the Advancement of Science and Creativity","Korea Foundation for the Advancement of Science and Creativity","韓国科学創意財団","韩国科学创意财团","韓國科學創意財團","한국과학창의재단"),
 ("konac","https://konac.or.kr",["뉴스통신진흥회"],"Korea News Agency Commission","News Agency Promotion Association","ニュース通信振興会","新闻通讯振兴会","뉴스通信振興會","뉴스통신진흥회"),
 ("fbc","https://www.fbc.or.kr",["방송문화진흥회"],"Foundation for Broadcast Culture","Foundation for Broadcast Culture","放送文化振興会","广播文化振兴会","放送文化振興會","방송문화진흥회"),
 ("kca","https://www.kca.kr",["한국방송통신전파진흥원","한국방송통신 전파진흥원"],"Korea Radio Promotion Association","Korea Radio Promotion Association","韓国放送通信電波振興院","韩国广播通信电波振兴院","韓國放送通信電波振興院","한국방송통신전파진흥원"),
 ("kocca","https://www.kocca.kr",["한국콘텐츠진흥원","한국콘텐츠 진흥원"],"Korea Creative Content Agency","Korea Creative Content Agency","韓国コンテンツ振興院","韩国内容振兴院","韓國콘텐츠振興院","한국콘텐츠진흥원"),
 ("kbs","https://www.kbs.co.kr",["한국방송공사","한국 방송공사"],"Korean Broadcasting System","Korean Broadcasting System","韓国放送公社","韩国广播公社","韓國放送公社","한국방송공사"),
 ("seoul","https://www.seoul.go.kr",["서울특별시"],"Seoul Metropolitan Government","Seoul Metropolitan Government","ソウル特別市","首尔特别市","서울特別市","서울특별시"),
 ("mss","https://www.mss.go.kr",["중소벤처기업부","중소기업벤처기업부"],"Ministry of SMEs and Startups","Ministry of SMEs and Startups","中小ベンチャー企業部","中小风险企业部","中小벤처企業部","중소기업벤처기업부"),
 ("kjcs","https://www.comm.or.kr",["한국언론학회"],"Korean Society for Journalism and Communication Studies","Korean Society for Journalism and Communication Studies","韓国言論学会","韩国言论学会","韓國言論學會","한국언론학회"),
 ("kacis","http://www.kacis.or.kr",["한국언론정보학회"],"Korean Association for Communication and Information Studies","Korean Association for Communication and Information Studies","韓国言論情報学会","韩国言论信息学会","韓國言論情報學會","한국언론정보학회"),
 ("kabs","https://www.kabs.or.kr",["한국방송학회"],"Korean Association for Broadcasting & Telecommunication Studies","Korean Association for Broadcasting and Telecommunication Studies","韓国放送学会","韩国广播学会","韓國放送學會","한국방송학회"),
 ("ksmca","https://ksmca.or.kr",["한국소통학회"],"Korea Speech, Media & Communication Association","Korean Society for Communication(?! Studies)","韓国疎通学会","韩国沟通学会","韓國疏通學會","한국소통학회"),
 ("krcra","http://krcra.org",["한국지역언론학회"],"Korean Regional Communication Research Association","Korean Society for Regional Journalism","韓国地域言論学会","韩国地区言论学会","韓國地域言論學會","한국지역언론학회"),
 ("cas","https://www.cybercom.or.kr/cas",["사이버커뮤니케이션학회"],"Cybercommunication Academic Society","Korean Association for Cyber Communication","サイバーコミュニケーション学会","网络传播学会","사이버커뮤니케이션學會","사이버커뮤니케이션학회"),
 ("kiit","http://ki-it.com",["한국정보기술학회"],"Korean Institute of Information Technology","Korea Institute of Information Technology","韓国情報技術学会","韩国信息技术学会","韓國情報技術學會","한국정보기술학회"),
 ("inec","https://inec.or.kr",["인터넷신문윤리위원회"],"Internet Newspaper Ethics Committee","Korea Internet Newspaper Ethics Commission","インターネット新聞倫理委員会","韩国网络报纸伦理委员会","인터넷新聞倫理委員會","인터넷신문윤리위원회"),
 ("kapapr","http://www.kapapr.or.kr",["광고PR실학회"],"Korea Academy of Practical Advertising and Public Relations","Korean Society for Advertising and PR Practices","広告PR実学会","广告PR实学会","廣告PR實學會","광고PR실학회"),
 ("kca21","http://www.kca21.or.kr",["한국커뮤니케이션학회"],"Korean Communication Association","Korean Society for Communication Studies","韓国コミュニケーション学会","韩国传播学会","韓國커뮤니케이션學會","한국커뮤니케이션학회"),
 ("hcik","https://www.hcikorea.org",["한국HCI학회"],"The HCI Society of Korea","Human-Computer Interaction Korea (HCI Korea)","韓国HCI学会","韩国HCI学会","韓國HCI學會","한국HCI학회"),
 ("kpda","http://www.kpda.co",["한국PD연합회"],"Korean Producers & Directors Association","Korea Producers' Association (한국PD연합회)","韓国PD連合会","韩国PD联合会","韓國PD聯合會","한국PD연합회"),
 ("khca","https://healthcom.or.kr/",["한국헬스커뮤니케이션학회"],"Korea Health Communication Association","Korea Health Communication Association","韓国ヘルスコミュニケーション学会","韩国健康传播学会",None,"한국헬스커뮤니케이션학회"),
 ("smck","https://www.smck.or.kr",["한국과학기술미디어센터","사이언스미디어센터"],"Science Media Center Korea","Science Media Centre (Korea)","サイエンスメディアセンター","科学媒体中心","韓國科學技術미디어센터","한국과학기술미디어센터"),
]

def final(o, lang):
    key,url,ko,en_f,en_d,ja_d,zh_d,hanja = o[:8]
    kr = o[8] if len(o)>8 else None
    if lang=="en": return en_f
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import localize
    for name in [h for h in (hanja, kr) if h] + list(ko):
        t = localize.loc(name, lang)
        if t != name: return t
    if hanja: return hanja
    return f"{kr} ({en_f})"

SECT=("positions","awards","teaching","projects")
def walk(v, fn):
    if isinstance(v,dict):
        for k in list(v):
            if isinstance(v[k],str) and re.search(r"_(en|ja|zh)$",k): v[k]=fn(k[-2:],v[k])
            else: walk(v[k],fn)
    elif isinstance(v,list):
        for x in v: walk(x,fn)

def sub(lang,s):
    for o in O:
        d={"en":o[4],"ja":o[5],"zh":o[6]}[lang]
        if d in final(o,lang) and final(o,lang) in s: continue   # 초안이 최종형의 일부일 때 반복 치환 방지
        s=re.sub(re.escape(d).replace(r"\(\?!\ Studies\)","(?! Studies)") if "(?!" not in d else re.escape("Korean Society for Communication")+"(?! Studies)", final(o,lang), s)
    return s
# 중소벤처기업부: 공식 명칭으로 한국어 원문 교정
for k in SECT:
    for x in c[k]:
        for f,v in list(x.items()):
            if isinstance(v,str) and "중소기업벤처기업부" in v: x[f]=v.replace("중소기업벤처기업부","중소벤처기업부")
for k in SECT: walk(c[k], sub)
P.write_text(yaml.safe_dump(c,allow_unicode=True,sort_keys=False,width=1000),encoding="utf-8")

reg=[]; seen=set()   # 같은 최종 문구는 한 번만 링크(중복 앵커 방지)
for o in O:
    if not o[1]: continue
    e={"key":o[0],"url":o[1],"ko_m":o[2]}
    for L in ("en","ja","zh"):
        t=final(o,L)
        e[L+"_m"]=[] if (L,t) in seen else [t]; seen.add((L,t))
    reg.append(e)
# 학부 홈페이지(교원 소개) 링크. 대학 링크보다 앞에 두어야 하며, org.html 이 중복 링크를 막는다.
reg.insert(0,{"key":"kwmedia","url":"https://www.kwmedia.info/%EB%B0%95%EB%8C%80%EB%AF%BC",
 "ko_m":["광운대학교 미디어커뮤니케이션학부"],
 "en_m":["Division of Media and Communication, Kwangwoon University","Kwangwoon University, Division of Media and Communication"],
 "ja_m":["光雲大学校 メディアコミュニケーション学部"],
 "zh_m":["光云大学 媒体传播学部"]})
(R/"_data"/"orgs.yml").write_text("# 기관·학회 링크 레지스트리 (scripts/seed/apply_orgs.py 가 생성)\n"+yaml.safe_dump(reg,allow_unicode=True,sort_keys=False,width=1000),encoding="utf-8")
print(len(reg),"orgs linked")

import localize as _l2
_l2.run("_data/cv.yml")
