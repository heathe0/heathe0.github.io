#!/usr/bin/env python3
"""VERSION을 0.01씩 올리고 CHANGELOG.md 맨 위에 변경 이력을 추가한다.

사용: python scripts/bump_version.py "변경 내용" [--set 1.0]
  - 기본: 0.01 단위로 올린다 (0.8 -> 0.81 -> 0.82 ...)
  - --set: 버전을 직접 지정한다 ("정식 배포" 때 1.0)
"""
import argparse, datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("message"); ap.add_argument("--set")
a = ap.parse_args()
vf, cf = ROOT / "VERSION", ROOT / "CHANGELOG.md"
cur = Decimal(vf.read_text().strip())
new = Decimal(a.set) if a.set else cur + Decimal("0.01")
label = a.set if a.set else None   # --set 값은 입력한 그대로(예: 1.0) 기록
fmt = lambda d: f"{d:.2f}"   # 0.01 단위이므로 항상 두 자리 (0.81, 0.90)
ver = label or fmt(new)
vf.write_text(ver + "\n")
entry = f"## {ver} ({datetime.date.today().isoformat()})\n- {a.message}\n\n"
head = "# 변경 이력\n\n"
body = cf.read_text(encoding="utf-8") if cf.exists() else head
body = body[len(head):] if body.startswith(head) else body
cf.write_text(head + entry + body, encoding="utf-8")
print(ver)
