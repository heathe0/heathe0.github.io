#!/usr/bin/env python3
"""VERSION을 올리고 CHANGELOG.md 맨 위에 변경 이력을 추가한다.

사용: python scripts/bump_version.py "변경 내용" [--minor | --set 1.0]
  - 기본: minor +1 (0.99.2 -> 0.100, patch 초기화)
  - --minor: 오탈자·URL·라벨 등 마이너한 수정, patch +1 (0.99.1 -> 0.99.2)
  - --set: 버전을 직접 지정한다 ("정식 배포" 때 1.0)
"""
import argparse, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("message"); ap.add_argument("--set")
ap.add_argument("--minor", action="store_true", help="오탈자·URL·라벨 등 마이너한 수정: 세 번째 자리(patch)를 올린다 (0.99.1 -> 0.99.2)")
a = ap.parse_args()
vf, cf = ROOT / "VERSION", ROOT / "CHANGELOG.md"
if a.set:
    ver = a.set   # --set 값은 입력한 그대로(예: 1.0) 기록
else:
    # major.minor[.patch]. 기본은 minor +1(0.99.2 -> 0.100, patch 초기화), --minor는 patch +1.
    # 옛 번호(0.8, 0.9)는 두 자리로 본다(0.8 = 0.80). 1.0은 "정식 배포" 때만 --set으로 지정.
    parts = vf.read_text().strip().split(".")
    major, mn = parts[0], int(parts[1].ljust(2, "0"))
    pt = int(parts[2]) if len(parts) > 2 else 0
    ver = f"{major}.{mn:02d}.{pt + 1}" if a.minor else f"{major}.{mn + 1:02d}"
vf.write_text(ver + "\n")
entry = f"## {ver} ({datetime.date.today().isoformat()})\n- {a.message}\n\n"
head = "# 변경 이력\n\n"
body = cf.read_text(encoding="utf-8") if cf.exists() else head
body = body[len(head):] if body.startswith(head) else body
cf.write_text(head + entry + body, encoding="utf-8")
print(ver)
