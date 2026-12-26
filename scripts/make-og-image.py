#!/usr/bin/env python3
"""Generate the 1200x630 social preview images (images/og-image-{ko,en}.png).

Usage:
    python3 scripts/make-og-image.py

Requires Pillow and Noto Sans CJK (override the font directory with FONT_DIR).
"""
import os
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

W, H = 1200, 630
BG = (255, 255, 255)
BLUE = (51, 102, 204)
DARK = (51, 51, 51)
GREY = (110, 110, 110)
LIGHTBLUE = (235, 240, 250)

FONT_DIR = os.environ.get("FONT_DIR", "/usr/share/fonts/opentype/noto")


def font(size, bold=False):
    name = "NotoSansCJK-Bold.ttc" if bold else "NotoSansCJK-Regular.ttc"
    # index 1 = Korean face
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size, index=1)


CARDS = {
    "ko": {
        "name": "박대민",
        "affiliation": "광운대학교 미디어커뮤니케이션학부 부교수",
        "labels": ["미디어 인공지능", "저널리즘 인공지능", "뉴스 빅데이터"],
        "url": "heathe0.github.io",
    },
    "en": {
        "name": "Daemin Park",
        "affiliation": "Associate Professor, Kwangwoon University",
        "labels": ["Media AI", "Journalism AI", "News Big Data"],
        "url": "heathe0.github.io/en",
    },
}


def draw_card(lang, card):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 14], fill=BLUE)
    d.text((70, 100), card["name"], font=font(92, bold=True), fill=DARK)
    d.text((70, 262), card["affiliation"], font=font(40), fill=DARK)
    d.line([70, 364, W - 70, 364], fill=(230, 230, 230), width=2)

    x = 70
    for label in card["labels"]:
        f = font(30, bold=True)
        width = d.textlength(label, font=f) + 52
        d.rounded_rectangle([x, 410, x + width, 474], radius=32, fill=LIGHTBLUE)
        d.text((x + width / 2, 442), label, font=f, fill=BLUE, anchor="mm")
        x += width + 20

    d.text((70, 548), card["url"], font=font(30, bold=True), fill=DARK, anchor="lm")

    out = os.path.join(REPO_ROOT, "images", f"og-image-{lang}.png")
    img.save(out, "PNG")
    print("wrote", os.path.normpath(out), img.size)


def main():
    for lang, card in CARDS.items():
        draw_card(lang, card)


if __name__ == "__main__":
    main()
