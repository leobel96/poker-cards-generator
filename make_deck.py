#!/usr/bin/env python3
"""Create individual 300 DPI PNG files for a 52-card poker deck and card back.

Put transparent PNG suit artwork in suits/spades.png, suits/hearts.png,
suits/diamonds.png, and suits/clubs.png.
Put transparent jack, queen, king and joker in suits/jack-art.png, suits/queen-art.png, suits/king-art.png, suits/joker-art.png respectively.
Card faces are 56 x 81.3 mm. The card back is 67.5 x 92.8 mm including 2 mm bleed. Pillow is the only dependency.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SUITS_DIR = ROOT / "suits"
OUT_DIR = ROOT / "deck_cards"
COURT_ART = {
    "J": SUITS_DIR / "jack-art.png",
    "Q": SUITS_DIR / "queen-art.png",
    "K": SUITS_DIR / "king-art.png",
}
JOKER_ART = SUITS_DIR / "joker-art.png"
SUITS = ("spades", "hearts", "diamonds", "clubs")
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
DPI = 300
MM_PER_INCH = 25.4
FONT_PATH = "~/Library/Fonts/ScopeOne-Regular.ttf"  # <== SET A FONT


def px(mm: float) -> int:
    return round(mm * DPI / MM_PER_INCH)


PAGE_W, PAGE_H = px(210), px(297)
CARD_W, CARD_H = px(56), px(81.3)  # face files include their white border
BACK_BLEED_PX = px(2)
BACK_UPLOAD_W, BACK_UPLOAD_H = px(67.5), px(92.8)
BACK_W = BACK_UPLOAD_W - 2 * BACK_BLEED_PX
BACK_H = BACK_UPLOAD_H - 2 * BACK_BLEED_PX
GAP_X = GAP_Y = px(4)
COLS = ROWS = 3
MARGIN_X = (PAGE_W - COLS * CARD_W - (COLS - 1) * GAP_X) // 2
MARGIN_Y = (PAGE_H - ROWS * CARD_H - (ROWS - 1) * GAP_Y) // 2
PIP_LAYOUTS = {
    2: [
        (0.50, 0.2),
        (0.50, 0.8)],
    3: [
        (0.50, 0.2),
        (0.50, 0.50),
        (0.50, 0.8)],
    4: [
        (0.32, 0.2), (0.68, 0.2),
        (0.32, 0.8), (0.68, 0.8)],
    5: [
        (0.32, 0.2), (0.68, 0.2),
        (0.50, 0.50),
        (0.32, 0.8), (0.68, 0.8)],
    6: [
        (0.32, 0.2), (0.68, 0.2),
        (0.32, 0.50), (0.68, 0.50),
        (0.32, 0.8), (0.68, 0.8)],
    7: [
        (0.32, 0.2), (0.68, 0.2),
        (0.50, 0.35),
        (0.32, 0.50), (0.68, 0.50),
        (0.32, 0.8), (0.68, 0.8)],
    8: [
        (0.32, 0.2), (0.68, 0.2),
        (0.50, 0.35),
        (0.32, 0.50), (0.68, 0.50),
        (0.50, 0.65),
        (0.32, 0.8), (0.68, 0.8)],
    9: [
        (0.32, 0.2), (0.68, 0.2),
        (0.32, 0.4), (0.68, 0.4),
        (0.50, 0.5),
        (0.32, 0.6), (0.68, 0.6),
        (0.32, 0.8), (0.68, 0.8)],
    10: [
        (0.32, 0.2), (0.68, 0.2),
        (0.50, 0.3),
        (0.32, 0.4), (0.68, 0.4),
        (0.32, 0.6), (0.68, 0.6),
        (0.50, 0.7),
        (0.32, 0.8), (0.68, 0.8)],
}


def load_symbols() -> dict[str, Image.Image]:
    symbols = {}
    for suit in SUITS:
        path = SUITS_DIR / f"{suit}.png"
        if not path.is_file():
            raise FileNotFoundError(f"Missing suit PNG: {path}")
        with Image.open(path) as im:
            symbols[suit] = im.convert("RGBA")
    return symbols


def add_back_bleed(image: Image.Image, fill: str) -> Image.Image:
    """Add 2 mm bleed to the card back at 300 DPI."""
    canvas = Image.new("RGB", (BACK_UPLOAD_W, BACK_UPLOAD_H), fill)
    canvas.paste(image.convert("RGB"), (BACK_BLEED_PX, BACK_BLEED_PX))
    return canvas


def contain(image: Image.Image, width: int, height: int) -> Image.Image:
    image = image.copy()
    image.thumbnail((width, height), Image.Resampling.LANCZOS)
    return image


def paste_center(canvas: Image.Image, symbol: Image.Image, center: tuple[int, int], size_mm: float) -> None:
    size = px(size_mm)
    resized = contain(symbol, size, size)
    x = center[0] - resized.width // 2
    y = center[1] - resized.height // 2
    canvas.alpha_composite(resized, (x, y))


def make_card(rank: str, suit: str, symbol: Image.Image, rank_font: ImageFont.FreeTypeFont) -> Image.Image:
    card = Image.new("RGBA", (CARD_W, CARD_H), "white")
    draw = ImageDraw.Draw(card)
    ink = (198, 40, 40, 255) if suit in ("hearts", "diamonds") else (23, 23, 23, 255)
    # Four corner indices follow the supplied reference deck.
    corner_w, corner_h = px(11), px(15)
    for left in (True, False):
        corner = Image.new("RGBA", (corner_w, corner_h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(corner)
        index_rank = cd.textbbox((0, 0), rank, font=rank_font)
        index_w = index_rank[2] - index_rank[0]
        cd.text((corner_w // 2 - index_w // 2, px(1.3) - index_rank[1]), rank, font=rank_font, fill=ink)
        paste_center(corner, symbol, (corner_w // 2, px(10.1)), 4.2)
        x = px(1.3) if left else CARD_W - corner_w - px(1.3)
        vertical_inset = px(4.0)
        card.alpha_composite(corner, (x, vertical_inset))
        bottom = corner.rotate(180, resample=Image.Resampling.BICUBIC, expand=False)
        card.alpha_composite(bottom, (x, CARD_H - corner_h - vertical_inset))

    # A uses one prominent pip; 2-10 use the matching conventional pip count.
    if rank == "A":
        paste_center(card, symbol, (CARD_W // 2, CARD_H // 2), 20)
    elif rank.isdigit() and int(rank) in PIP_LAYOUTS:
        for x_frac, y_frac in PIP_LAYOUTS[int(rank)]:
            pip = symbol.rotate(180, resample=Image.Resampling.BICUBIC) if y_frac > 0.5 else symbol
            paste_center(card, pip, (round(CARD_W * x_frac), round(CARD_H * y_frac)), 10)
    elif rank in COURT_ART and COURT_ART[rank].is_file():
        with Image.open(COURT_ART[rank]) as art_file:
            art = art_file.convert("RGBA")
        alpha = art.getchannel("A").point(lambda value: 0 if value < 8 else value)
        art.putalpha(alpha)
        bounds = alpha.getbbox()
        if bounds:
            art = art.crop(bounds)
        art.thumbnail((px(51), px(60)), Image.Resampling.LANCZOS)
        card.alpha_composite(art, ((CARD_W - art.width) // 2, (CARD_H - art.height) // 2))
    else:
        # Other court cards use the custom suit mark until their artwork is added.
        paste_center(card, symbol, (CARD_W // 2, CARD_H // 2), 24)
        face_font = ImageFont.truetype(FONT_PATH, px(10))
        face_box = draw.textbbox((0, 0), rank, font=face_font)
        face_w = face_box[2] - face_box[0]
        face_h = face_box[3] - face_box[1]
        draw.text((CARD_W // 2 - face_w // 2, CARD_H // 2 + px(13) - face_h // 2 - face_box[1]),
                  rank, font=face_font, fill=ink, stroke_width=px(0.5), stroke_fill="white")

    return card


def make_joker_card() -> Image.Image:
    """Build a suitless Joker using the same double-ended court illustration."""
    card = Image.new("RGBA", (CARD_W, CARD_H), "white")
    draw = ImageDraw.Draw(card)
    ink = (25, 57, 51, 255)
    text_vertical_distance = px(5.0)
    scope = FONT_PATH

    if not JOKER_ART.is_file():
        raise FileNotFoundError(f"Missing Joker artwork: {JOKER_ART}")
    with Image.open(JOKER_ART) as art_file:
        art = art_file.convert("RGBA")
    alpha = art.getchannel("A").point(lambda value: 0 if value < 8 else value)
    art.putalpha(alpha)
    bounds = alpha.getbbox()
    if bounds:
        art = art.crop(bounds)
    art.thumbnail((px(51), px(60)), Image.Resampling.LANCZOS)
    card.alpha_composite(art, ((CARD_W - art.width) // 2, (CARD_H - art.height) // 2))

    # Stack the letters upright in the top-left; mirror the label at bottom-right.
    label_font = ImageFont.truetype(scope, px(3.8))
    letter_boxes = [draw.textbbox((0, 0), ch, font=label_font) for ch in "JOKER"]
    label_w = max(box[2] - box[0] for box in letter_boxes) + px(0.6)
    line_h = max(box[3] - box[1] for box in letter_boxes) + px(0.35)
    label = Image.new("RGBA", (label_w, line_h * 5), (0, 0, 0, 0))
    ld = ImageDraw.Draw(label)
    for i, (ch, box) in enumerate(zip("JOKER", letter_boxes)):
        w = box[2] - box[0]
        ld.text(((label_w - w) // 2 - box[0], i * line_h - box[1]),
                ch, font=label_font, fill=ink)
    margin = px(3.0)
    card.alpha_composite(label, (margin, text_vertical_distance))
    bottom_right = label.rotate(180, resample=Image.Resampling.BICUBIC, expand=False)
    card.alpha_composite(bottom_right, (CARD_W - margin - bottom_right.width,
                                        CARD_H - text_vertical_distance - bottom_right.height))
    return card


def main() -> None:
    symbols = load_symbols()
    font = ImageFont.truetype(FONT_PATH, px(5.8))
    cards = [(rank, suit) for suit in SUITS for rank in RANKS]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for rank, suit in cards:
        card = make_card(rank, suit, symbols[suit], font).convert("RGB")
        target = OUT_DIR / f"{rank.lower()}_of_{suit}.png"
        card.save(target, format="PNG", dpi=(DPI, DPI), optimize=True)
        print(target)

    joker = make_joker_card().convert("RGB")
    joker_target = OUT_DIR / "joker.png"
    joker.save(joker_target, format="PNG", dpi=(DPI, DPI), optimize=True)
    print(joker_target)


if __name__ == "__main__":
    main()
