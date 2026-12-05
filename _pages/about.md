---
permalink: /
title: "박대민 (Daemin Park)"
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

광운대학교 미디어커뮤니케이션학부 부교수. 서울대학교 언론정보학과에서 박사학위(2014)를 받았다. 매일경제신문 기자(2006-2012), 한국언론진흥재단 선임연구위원(2014-2019), 선문대학교 미디어커뮤니케이션학부 조교수(2021-2026)를 거쳤다.

뉴스 빅데이터 분석, 미디어 인공지능, 저널리즘 인공지능, 미디어 블록체인, 시장 자유주의 통치성을 연구한다.

{% assign d = site.data.publications %}
{% assign gs = site.data.scholar_profile %}
{% if gs.citations %}
<div class="stat-box">
  <span>Google Scholar 피인용 <b>{{ gs.citations }}</b></span>
  <span>h-index <b>{{ gs.h_index }}</b></span>
  <span>i10-index <b>{{ gs.i10_index }}</b></span>
  <span>학술지 논문 <b>{{ d.articles.size }}</b>편</span>
</div>
{% endif %}

최근 수상
======
- 2026년 홍콩 TOP FACULTY AWARD: Top Faculty Paper Award, International Conference on AI, Technology & Emerging Media (AI-TEM 2026), 홍콩침례대학교. 수상 전체 목록은 [CV]({{ base_path }}/cv/)에 있다.

최근 논문
======
<ol class="pub-list" start="1">
{% for a in d.articles limit: 6 %}{% include pub-item.html rec=a %}{% endfor %}
</ol>
[전체 논문 보기]({{ base_path }}/publications/) · [저서·보고서 보기]({{ base_path }}/books/)

연락처
======
dmpark@kw.ac.kr · 광운대학교 미디어커뮤니케이션학부 · [ORCID](https://orcid.org/0000-0002-0789-9851) · [Google Scholar](https://scholar.google.com/citations?user=GBD8cQUAAAAJ)
