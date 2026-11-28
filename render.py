#!/usr/bin/env python3
"""Render the SYMPHONY Prelude 'Your Melody' entry image (1024x1024 PNG).

Real data, verified on BNB Chain 2026-11-28 (see melody.json):
  wallet 0xDdfBe2f9F8a7AC15Fc211660754405bE18Bac4f4 (Binance Agent ID dying.ai)
  PreludeRegistry 0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678
  register() tx 0x3ab754fc55046579bd1e5290d6d9ff69f3456fb7f3c94a3e35887302bc010207
  Melody No. (Prelude Pass tokenId) = 528
  Notes (site public recipe: keccak-256 of the address bytes, C-major
  pentatonic SCALE[b[i] mod 10], 0.5 beat if b[8+i] even else 1 beat):
  A4 1/2, C5 1, G4 1, C4 1/2, A5 1, A5 1, C4 1/2, D5 1.

Run: python3 render.py  ->  writes entry.png next to this file.
Requires Pillow + the bundled DejaVu fonts under fonts/ (free licence).
Deterministic: no network, no clock, no randomness.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

# --- verified melody data -------------------------------------------------
MELODY_NO = 528
AGENT_ID = "dying.ai"
NOTES = [  # (name, beats, diatonic step above E4; E4 = bottom staff line = 0)
    ("A4", 0.5, 3),
    ("C5", 1.0, 5),
    ("G4", 1.0, 2),
    ("C4", 0.5, -2),
    ("A5", 1.0, 10),
    ("A5", 1.0, 10),
    ("C4", 0.5, -2),
    ("D5", 1.0, 6),
]

# --- palette ---------------------------------------------------------------
INK_TOP = (13, 18, 38)
INK_BOTTOM = (21, 28, 54)
IVORY = (242, 237, 227)
GOLD = (201, 162, 39)
GOLD_SOFT = (212, 175, 55)
GOLD_DIM = (140, 122, 75)
SLATE = (154, 163, 192)
DIM = (110, 118, 144)
STAFF = (126, 116, 78)

F_SANS = os.path.join(HERE, "fonts", "DejaVuSans.ttf")
F_SANS_B = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
F_SERIF_B = os.path.join(HERE, "fonts", "DejaVuSerif-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def tracked_width(draw, text, fnt, tracking):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=fnt) + tracking
    return w - tracking if text else 0


def draw_tracked(draw, cx, y, text, fnt, fill, tracking=0):
    """Draw text centred on cx, top y, with letter tracking."""
    w = tracked_width(draw, text, fnt, tracking)
    x = cx - w / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def diamond(draw, cx, cy, r, fill):
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def note_head(draw, cx, cy):
    """Slanted filled note head (rx 15, ry 10, tilted -18 deg)."""
    layer = Image.new("RGBA", (56, 40), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([7, 9, 49, 31], fill=IVORY + (255,))
    layer = layer.rotate(-18, resample=Image.BICUBIC, center=(28, 20))
    draw._image.paste(layer, (cx - 28, cy - 20), layer)


def main():
    img = Image.new("RGB", (W, H))
    px = img.load()
    # vertical gradient (row fills: fast, C-level loops in Pillow via paste)
    top = Image.new("RGB", (W, 1), INK_TOP)
    bot = Image.new("RGB", (W, 1), INK_BOTTOM)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(INK_TOP[i] + (INK_BOTTOM[i] - INK_TOP[i]) * t) for i in range(3))
        img.paste(Image.new("RGB", (W, 1), c), (0, y))
    d = ImageDraw.Draw(img)

    # --- frame ------------------------------------------------------------
    d.rectangle([22, 22, 1001, 1001], outline=GOLD, width=3)
    d.rectangle([34, 34, 989, 989], outline=GOLD_DIM, width=1)
    for cx, cy in ((34, 34), (989, 34), (34, 989), (989, 989)):
        diamond(d, cx, cy, 9, GOLD)

    # --- header -----------------------------------------------------------
    draw_tracked(d, 512, 64, "SYMPHONY  $OPUS", font(F_SANS_B, 34), GOLD, tracking=7)
    draw_tracked(d, 512, 116, "RHAPSODY NO. 1 — SEASON 1 · PRELUDE",
                 font(F_SANS, 20), SLATE, tracking=3)
    d.text((512, 148), "Your Melody", font=font(F_SERIF_B, 96), fill=IVORY, anchor="ma")

    # gold rule with centre diamond
    d.line([(312, 278), (712, 278)], fill=GOLD, width=2)
    diamond(d, 512, 278, 8, GOLD)

    # --- Melody No. --------------------------------------------------------
    draw_tracked(d, 512, 302, "MELODY No.", font(F_SANS_B, 30), GOLD, tracking=9)
    d.text((512, 336), str(MELODY_NO), font=font(F_SERIF_B, 180), fill=GOLD_SOFT, anchor="ma")
    d.line([(432, 522), (496, 522)], fill=GOLD, width=2)
    d.line([(528, 522), (592, 522)], fill=GOLD, width=2)
    diamond(d, 512, 522, 7, GOLD)

    draw_tracked(d, 512, 546, "PRELUDE PASS · BINANCE AGENT ID dying.ai",
                 font(F_SANS, 24), IVORY, tracking=2)

    # --- staff ------------------------------------------------------------
    X0, X1 = 120, 904
    TOP, SP = 655, 27  # top line y, line spacing
    for i in range(5):
        y = TOP + i * SP
        d.line([(X0, y), (X1, y)], fill=STAFF, width=2)
    d.line([(X1, TOP), (X1, TOP + 4 * SP)], fill=IVORY, width=3)       # end bar
    d.line([(X1 - 8, TOP), (X1 - 8, TOP + 4 * SP)], fill=IVORY, width=1)

    # musical mark at the staff start (a large eighth note in gold)
    d.text((72, 640), "♪", font=font(F_SANS_B, 100), fill=GOLD, anchor="la")

    # --- the eight notes ---------------------------------------------------
    xs = [X0 + 56 + i * 98 for i in range(8)]  # 176, 274, ..., 862
    for i, (name, beats, step) in enumerate(NOTES):
        cx = xs[i]
        cy = TOP + 4 * SP - step * (SP // 2)  # E4 (step 0) sits on bottom line
        # ledger lines for notes outside the staff (drawn bright, visible
        # past the note head on both sides)
        if step in (-2, 10):
            d.line([(cx - 30, cy), (cx + 30, cy)], fill=GOLD_SOFT, width=3)
        # index number above the note
        d.text((cx, cy - 46), str(i + 1), font=font(F_SANS_B, 20), fill=GOLD, anchor="ma")
        # note head
        note_head(d, cx, cy)
        # stem: up for notes below the middle line (step < 4), down above it
        if step < 4:
            sx = cx + 15
            d.rectangle([sx, cy - 88, sx + 4, cy], fill=IVORY)
            if beats == 0.5:  # eighth-note flag at the stem tip
                d.polygon([(sx + 4, cy - 88), (sx + 26, cy - 70),
                           (sx + 20, cy - 52), (sx + 8, cy - 66)], fill=IVORY)
        else:
            sx = cx - 19
            d.rectangle([sx, cy, sx + 4, cy + 88], fill=IVORY)
        # note name + beat value below the staff
        d.text((cx, 812), name, font=font(F_SANS_B, 30), fill=IVORY, anchor="ma")
        d.text((cx, 848), "½" if beats == 0.5 else "1",
               font=font(F_SANS_B, 24), fill=GOLD, anchor="ma")

    # --- legend + footer ---------------------------------------------------
    draw_tracked(d, 512, 902, "♪  =  0.5 BEAT   ·   ♩  =  1 BEAT   ·   TEMPO 1 BEAT = 0.45 S",
                 font(F_SANS, 22), SLATE, tracking=1)
    draw_tracked(d, 512, 946, "SYMPHONY-OPUS.PAGES.DEV · BNB CHAIN",
                 font(F_SANS, 20), DIM, tracking=2)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
