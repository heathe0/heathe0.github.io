#!/bin/sh
# 초기 데이터 생성: CV(docx) -> _data/*.yml, 그리고 Scholar 스냅샷 반영. (1회성, 이후에는 update_publications.py가 갱신)
set -e
cd "$(dirname "$0")/../.."
python3 -I scripts/build_seed_from_cv.py "$1"
python3 -I scripts/update_publications.py --skip-kci --scholar-seed scripts/seed/scholar_seed.txt
