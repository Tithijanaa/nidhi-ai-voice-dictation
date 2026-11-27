"""
Creates NidhiFlow.ico from scratch using Pillow.
Draws the indigo mic icon programmatically.
"""
from PIL import Image, ImageDraw
import math

def draw_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = size * 0.08

    # Rounded rect background — indigo gradient approximation
    r = size * 0.22
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=r,
        fill=(79, 70, 229, 255)   # indigo-600
    )

    # Mic body
    cx = size / 2
    mw = size * 0.16   # mic width (half)
    mh = size * 0.30   # mic height
    mt = size * 0.20   # mic top y
    mb = mt + mh       # mic bottom y
    mr = mw * 0.95     # corner radius

    draw.rounded_rectangle(
        [cx - mw, mt, cx + mw, mb],
        radius=mr,
        fill=(255, 255, 255, 255)
    )

    # Mic arc (stand curve)
    arc_r  = size * 0.22
    arc_cx = cx
    arc_cy = mb
    arc_box = [arc_cx - arc_r, arc_cy - arc_r,
               arc_cx + arc_r, arc_cy + arc_r]
    lw = max(2, int(size * 0.045))
    draw.arc(arc_box, start=0, end=180, fill=(255, 255, 255, 255), width=lw)

    # Vertical stem
    stem_top = mb + arc_r - lw // 2
    stem_bot = stem_top + size * 0.10
    draw.line([cx, stem_top, cx, stem_bot], fill=(255, 255, 255, 255), width=lw)

    # Base line
    base_w = size * 0.22
    draw.line([cx - base_w, stem_bot, cx + base_w, stem_bot],
              fill=(255, 255, 255, 255), width=lw)

    return img


sizes = [16, 32, 48, 64, 128, 256]
images = [draw_icon(s) for s in sizes]

# Save as .ico
images[0].save(
    "NidhiFlow.ico",
    format="ICO",
    sizes=[(s, s) for s in sizes],
    append_images=images[1:],
)
print("Created NidhiFlow.ico")
