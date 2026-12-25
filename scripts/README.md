# scripts/

Utility scripts for the Academic Pages template.

## `make-og-image.py`

Generates the default Open Graph / social preview image at
`images/og-image.png` (1200x630 PNG) used by `_includes/seo.html` when a page
does not define its own header image.

```
python3 scripts/make-og-image.py
```

Requirements:

- Python 3 with [Pillow](https://python-pillow.org) (`pip install Pillow`)
- A TrueType font; defaults to DejaVu Sans (`/usr/share/fonts/truetype/dejavu`),
  override with the `FONT_DIR` environment variable
- The site favicon at `images/favicon-512x512.png` (already in the template);
  it is composited as the card logo

The output is byte-reproducible for a given Pillow/font version and is committed
to the repo, so the build itself does not need Pillow.

## 연구지도 (/map/)

- 데이터: `scripts/build_graph.py` 가 `_data` 를 읽어 `assets/data/research-map-{ko,en,ja,zh}.json` 을 만든다. 배포할 때마다 자동으로 실행된다.
- 키워드 분류, 저자 이름 통일, 수상·과제 연결: `_data/graph.yml`
- 화면 문자열과 번역: `_data/graph_i18n.yml`
- 새 항목에 키워드가 붙지 않으면 실행 결과에 표시된다. `_data/graph.yml` 의 `keywords`(제목 정규식)나 `overrides`(항목별 지정)에 추가한다.
- 인용된 연도별 KCI 피인용(`kci_by_year`)과 단행본 KCI 피인용(`kci_books`)은 자동으로 갱신되지 않으므로 직접 고친다.
