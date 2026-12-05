---
layout: archive
title: "CV"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

{% include base_path %}

학력
======
<ul>{% for e in site.data.cv.education %}<li>{{ e | escape }}</li>{% endfor %}</ul>

경력
======
<table class="cv-table"><tbody>
{% for p in site.data.cv.positions %}<tr><td style="white-space:nowrap">{{ p.period | escape }}</td><td>{{ p.title | escape }}</td></tr>{% endfor %}
</tbody></table>

수상 및 장학
======
<table class="cv-table"><tbody>
{% for a in site.data.cv.awards %}<tr><td>{{ a.field | escape }}</td><td>{{ a.year | escape }}</td><td>{{ a.text | escape }}</td></tr>{% endfor %}
</tbody></table>

연구 업적
======
논문, 저서, 보고서, 학술대회 발표 전체 목록은 [논문]({{ base_path }}/publications/), [저서·보고서]({{ base_path }}/books/), [학술발표·강연]({{ base_path }}/talks/) 쪽에, 연구 과제와 대외 활동은 [활동]({{ base_path }}/activities/) 쪽에 있다.
