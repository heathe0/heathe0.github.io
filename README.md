# 박대민 (Daemin Park) 학술 홈페이지

[Academic Pages](https://github.com/academicpages/academicpages.github.io) 템플릿(commit c433dbd) 기반 GitHub Pages 사이트다. 현재 버전은 `VERSION`, 변경 이력은 `CHANGELOG.md`에 있다.

## 언어 (한국어·English·日本語·中文)

- 한국어는 기존 주소 그대로이고, 나머지는 `/en/`, `/ja/`, `/zh/` 아래에 있다. 머리글 오른쪽의 KO·EN·JA·ZH로 바꾼다.
- 쪽의 본문은 `_includes/pages/*.html` 한 벌이고, `_pages/` 의 `en-*.html`, `ja-*.html`, `zh-*.html` 은 언어와 주소만 지정하는 얇은 파일이다.
- 화면 문자열은 `_data/i18n.yml`, 머리글 메뉴는 `_data/navigation.yml` 에서 고친다.
- 경력·수상·강의·과제·프로그램의 번역은 `_data/cv.yml` 의 `title_en`, `title_ja`, `title_zh` 같은 필드에 있다. 원본은 `scripts/seed/tr_cv.py` 이고, `python scripts/seed/apply_cv_translations.py` 로 다시 넣을 수 있다.
- 단행본·보고서·북챕터·학술대회 발표·초청 강연·매체 기고·언론 보도의 제목은 원문(주로 한국어) 그대로 둔다.

## 구성

| 쪽 | 데이터 | 내용 |
|---|---|---|
| 논문 / 저서·보고서 | `_data/publications.yml`, `_data/scholar_profile.yml` | 학술지 논문 43편, 단행본, 보고서. 영문 제목·DOI·KCI 링크·피인용 병기 |
| 학술발표·강연 | `_data/publications.yml`(conferences), `_data/talks.yml` | 학술대회 발표, 초청 강연 |
| 강의 | `_data/cv.yml` | 강의 목록 |
| 활동 | `_data/cv.yml` | 경력, 학회·편집 활동, 연구 과제, 프로그램 기획, 매체 기고, 언론 보도 |
| CV | `_data/cv.yml` | 학력, 경력, 수상 |

## 처음 한 번만 할 일
1. 저장소 이름을 `heathe0.github.io`로 만든다. 다른 이름이면 `_config.yml`의 `url`과 `repository`를 고친다.
2. Settings → Pages → Source를 **GitHub Actions**로 바꾼다.
3. (선택, 권장) Settings → Secrets and variables → Actions에 `SERPAPI_KEY`를 넣는다. Google Scholar는 GitHub 서버의 접속을 자주 막기 때문에, 키가 없으면 Scholar 갱신이 실패할 수 있다. 실패해도 이전 값을 유지하고 KCI 갱신만 진행한다.
4. `images/profile.png`를 본인 사진으로 바꾼다. 지금은 템플릿 기본 이미지다.

## 자동 갱신
`.github/workflows/update-publications.yml`이 매주 월요일 06:17(KST)에 `scripts/update_publications.py`를 실행한다. Actions 탭에서 수동으로도 실행할 수 있다.

- **KCI**: `박대민`으로 검색해 KCI ID, 피인용, 영문 제목, DOI를 가져온다. 영문 제목은 KCI 논문 상세 쪽의 영문 표기를 따른다.
- **Google Scholar**: 프로필 `GBD8cQUAAAAJ`의 피인용, h-index, i10-index와 논문별 피인용을 가져온다. 같은 논문이 Scholar에 여러 건이면 합산한다.
- **표시 피인용:** 논문별로 Scholar와 KCI 중 큰 값을 `cites`에 넣어 보여 준다(KCI는 연 단위 갱신).
- 데이터가 바뀌면 `VERSION`을 0.01 올리고 `CHANGELOG.md`에 기록한 뒤 `v버전` 태그를 달고 사이트를 다시 배포한다.

갱신하지 않는 값: 저자, 역할, 수상, 학술지명 등 CV에서 온 값. 영문 제목을 직접 고정하려면 해당 항목에 `title_en_manual: true`를 넣는다.

### 확인이 필요한 파일
- `_data/pending_kci.yml`: KCI에는 있으나 CV 항목과 연결되지 않은 논문. 동명이인이 섞일 수 있어 자동으로 게시하지 않는다. 본인 논문이면 `publications.yml`의 `articles`로 옮긴다. `likely_mine: true`는 소속과 영문 이름이 맞는다는 뜻이다.
- `_data/update_report.yml`: CV와 KCI의 쪽수 불일치, Scholar에만 있는 항목.

## 직접 고치기
`_data/*.yml`을 GitHub 웹에서 편집하면 된다. 편집 후 `VERSION`과 `CHANGELOG.md`를 같이 올린다(`python scripts/bump_version.py "변경 내용"`).
버전 체계는 첫 업로드 0.8, 이후 0.01 단위, "정식 배포" 때 `--set 1.0`이다.

## 초기 데이터를 다시 만들 때
```
sh scripts/seed/make_seed.sh CV파일.docx
```
CV에서 `_data`를 새로 만들고 Scholar 스냅샷(`scripts/seed/scholar_seed.txt`)을 반영한다. 저장된 KCI 영문 제목은 `scripts/seed/kci_seed.json`에 있다.

## 알려진 한계
- KCI 갱신은 KCI 웹 화면의 검색·상세 쪽을 읽는다. 화면 구조가 바뀌면 `scripts/update_publications.py`의 `kci_search`, `kci_detail`을 고쳐야 한다. 대안은 KCI Open API(인증키 필요)다.
- KCI 검색 결과가 50건을 넘을 때의 쪽 넘김 확인 필요 (현재 43건).
