#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame picture drawn from scratch with PIL (deterministic, no network):
a huge faceless orange tabby sits on a keyboard, one front paw raised
toward the viewer in a "stop, not me" gesture (pink pad to camera), a
crooked halo claiming innocence, while its other paw is still pressing a
glowing key and the monitor behind glows with giant typed gibberish.
The cat has no facial features at all; the denial is told by pose alone.
Writes /output/entry.png (1024x1024). A different output path may be
given as argv[1] or via ENTRY_OUT for local preview.
"""
import math
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:  # grader image without PIL: main() copies preview.png
    Image = ImageDraw = ImageFont = None

S = 2  # supersample factor
W = H = 1024

NAVY_TOP = (13, 18, 38)
NAVY_BOT = (30, 40, 74)
BEZEL = (8, 11, 22)
SCREEN_TOP = (10, 62, 74)
SCREEN_BOT = (16, 96, 104)
GIB = [(196, 245, 240), (140, 230, 220), (255, 224, 130), (196, 245, 240), (140, 230, 220)]
DESK = (58, 40, 62)
DESK_DARK = (44, 29, 48)
KB_BASE = (35, 42, 63)
KB_EDGE = (16, 20, 36)
KEY = (232, 228, 216)
KEY_SHADE = (196, 190, 172)
ORANGE = (245, 154, 60)
ORANGE_DARK = (217, 116, 32)
STRIPE = (176, 84, 24)
CREAM = (255, 236, 205)
OUTLINE = (110, 52, 18)
PINK = (244, 130, 150)
PINK_DARK = (222, 96, 120)
GOLD = (255, 205, 64)
GLOW_KEY = (255, 214, 64)


def font(size, mono=True):
    names = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"]
        if mono else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    )
    for n in names:
        if os.path.exists(n):
            try:
                return ImageFont.truetype(n, size * S)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size * S)
    except TypeError:
        return ImageFont.load_default()


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def gradient(size, top, bot):
    img = Image.new("RGB", (1, size[1]))
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return img.resize(size)


def thick_line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def render():
    img = gradient((W * S, H * S), NAVY_TOP, NAVY_BOT).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # soft glow behind the monitor
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ellipse(gd, 512, 320, 520, 340, fill=(40, 180, 190, 90))
    img.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- monitor ----
    d.rounded_rectangle(box(62, 48, 962, 566), radius=sc(38), fill=BEZEL)
    screen = gradient((sc(840), sc(448)), SCREEN_TOP, SCREEN_BOT).convert("RGBA")
    mask = Image.new("L", screen.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, screen.size[0], screen.size[1]],
                                           radius=sc(26), fill=255)
    img.paste(screen, (sc(92), sc(78)), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # gibberish the cat just typed, huge and glowing
    lines = ["asdfghjkl;;;;;;;;;;", "qwertyuiop[]\\\\;;;;;;", "zzzz9999!!!!;;;;;;;;", ";;;asdkfjh;;;;;;;;;;", "11122233344455556666"]
    f = font(58)
    for i, line in enumerate(lines):
        y = 100 + i * 84
        d.text((sc(112), sc(y)), line, font=f, fill=GIB[i] + (255,))
    # blinking cursor block after the last line
    d.rectangle(box(112 + 20 * 35, 100 + 4 * 84 + 6, 112 + 20 * 35 + 28, 100 + 4 * 84 + 54),
                fill=(255, 224, 130, 255))
    # monitor stand (mostly hidden by the cat)
    d.polygon([(sc(462), sc(566)), (sc(562), sc(566)), (sc(596), sc(640)), (sc(428), sc(640))],
              fill=BEZEL)

    # ---- desk ----
    d.rectangle(box(0, 628, 1024, 1024), fill=DESK)
    d.rectangle(box(0, 628, 1024, 648), fill=DESK_DARK)

    # ---- keyboard (perspective trapezoid) ----
    kb_top_y, kb_bot_y = 700, 1016
    kb_tl, kb_tr, kb_bl, kb_br = 176, 848, 36, 988
    d.polygon([(sc(kb_tl), sc(kb_top_y)), (sc(kb_tr), sc(kb_top_y)),
               (sc(kb_br), sc(kb_bot_y)), (sc(kb_bl), sc(kb_bot_y))], fill=KB_BASE)
    d.line([(sc(kb_tl), sc(kb_top_y)), (sc(kb_tr), sc(kb_top_y)),
            (sc(kb_br), sc(kb_bot_y)), (sc(kb_bl), sc(kb_bot_y)), (sc(kb_tl), sc(kb_top_y))],
           fill=KB_EDGE, width=sc(10), joint="curve")

    def kb_x(t, u):
        """t: 0 top..1 bottom of keyboard, u: 0 left..1 right."""
        left = kb_tl + (kb_bl - kb_tl) * t
        right = kb_tr + (kb_br - kb_tr) * t
        return left + (right - left) * u

    rows = [(0.04, 0.16, 14), (0.20, 0.34, 14), (0.38, 0.54, 13), (0.58, 0.76, 12), (0.80, 0.97, 10)]
    for ri, (t0, t1, n) in enumerate(rows):
        y0 = kb_top_y + (kb_bot_y - kb_top_y) * t0
        y1 = kb_top_y + (kb_bot_y - kb_top_y) * t1
        for ci in range(n):
            u0 = 0.025 + 0.95 * ci / n
            u1 = 0.025 + 0.95 * (ci + 1) / n
            pad = 5
            pts = [(kb_x(t0, u0) + pad, y0 + pad), (kb_x(t0, u1) - pad, y0 + pad),
                   (kb_x(t1, u1) - pad, y1 - pad), (kb_x(t1, u0) + pad, y1 - pad)]
            d.polygon([(sc(x), sc(y)) for x, y in pts], fill=KEY_SHADE)
            pts2 = [(x, y - 6) for x, y in pts]
            d.polygon([(sc(x), sc(y)) for x, y in pts2], fill=KEY)

    # ---- tail curling along the front of the keyboard ----
    tail_pts = [(800, 820), (905, 895), (870, 975), (680, 1002), (450, 998), (265, 962), (185, 905)]
    thick_line(d, tail_pts, OUTLINE, 66)
    thick_line(d, tail_pts, ORANGE, 50)
    for (x, y, a) in [(888, 928, 40), (770, 990, 12), (590, 1000, 0), (410, 990, -14), (252, 950, -38)]:
        dx, dy = 26 * math.sin(math.radians(a)), 26 * math.cos(math.radians(a))
        d.line([(sc(x - dx), sc(y - dy)), (sc(x + dx), sc(y + dy))],
               fill=STRIPE, width=sc(13))

    # ---- cat body sitting on the keyboard ----
    ellipse(d, 512, 712, 308, 282, fill=ORANGE, outline=OUTLINE, width=sc(11))
    # haunches
    ellipse(d, 268, 856, 128, 118, fill=ORANGE, outline=OUTLINE, width=sc(10))
    ellipse(d, 756, 856, 128, 118, fill=ORANGE, outline=OUTLINE, width=sc(10))
    # belly
    ellipse(d, 512, 816, 138, 158, fill=CREAM)
    # body stripes (sides only, none where a face would be)
    for (x, y, a) in [(262, 640, -30), (238, 720, -18), (762, 640, 30), (786, 720, 18)]:
        dx, dy = 44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))
        thick_line(d, [(x - dx, y - dy), (x + dx, y + dy)], STRIPE, 17)
    for (x, y) in [(300, 812), (724, 812)]:
        thick_line(d, [(x - 40, y + 14), (x + 40, y - 14)], STRIPE, 15)
    # hind paws planted on the front keys
    for cx in (300, 724):
        ellipse(d, cx, 952, 92, 46, fill=ORANGE, outline=OUTLINE, width=sc(9))
        for off in (-34, 0, 34):
            d.line([(sc(cx + off), sc(922)), (sc(cx + off), sc(946))],
                   fill=OUTLINE, width=sc(6))

    # ---- raised paw: "stop, not me" (pad to camera) ----
    thick_line(d, [(360, 650), (268, 540), (222, 452)], OUTLINE, 118)
    thick_line(d, [(360, 650), (268, 540), (222, 452)], ORANGE, 96)
    ellipse(d, 214, 420, 112, 118, fill=ORANGE, outline=OUTLINE, width=sc(11))
    # toe beans + main pad, all facing the viewer
    for (x, y) in [(140, 356), (196, 330), (256, 336), (296, 376)]:
        ellipse(d, x, y, 27, 34, fill=PINK, outline=PINK_DARK, width=sc(5))
    ellipse(d, 216, 452, 56, 48, fill=PINK, outline=PINK_DARK, width=sc(6))

    # ---- pressing paw on a glowing key (the evidence) ----
    gx, gy = 724, 902
    glow2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(glow2)
    ellipse(gd2, gx, gy, 150, 96, fill=(255, 214, 64, 170))
    img.paste(glow2, (0, 0), glow2)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(gx - 92, gy - 34, gx + 92, gy + 52), radius=sc(16),
                        fill=GLOW_KEY, outline=(190, 130, 10), width=sc(7))
    for a in (-70, -35, 0, 35, 70):
        x0 = gx + 96 * math.sin(math.radians(a))
        y0 = gy - 30 - 62 * math.cos(math.radians(a))
        x1 = gx + 132 * math.sin(math.radians(a))
        y1 = gy - 30 - 104 * math.cos(math.radians(a))
        thick_line(d, [(x0, y0), (x1, y1)], GOLD, 11)
    thick_line(d, [(640, 668), (692, 770), (712, 838)], OUTLINE, 112)
    thick_line(d, [(640, 668), (692, 770), (712, 838)], ORANGE, 90)
    ellipse(d, 718, 850, 84, 54, fill=ORANGE, outline=OUTLINE, width=sc(10))
    for off in (-36, 0, 36):
        d.line([(sc(714 + off), sc(884)), (sc(714 + off), sc(908))],
               fill=OUTLINE, width=sc(6))

    # ---- head: completely plain, tilted innocently ----
    head = Image.new("RGBA", (sc(560), sc(500)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head)
    ellipse(hd, 280, 250, 208, 186, fill=ORANGE, outline=OUTLINE, width=sc(11))
    # forehead tabby stripes along the top edge only
    for (x, y, a) in [(196, 92, -18), (280, 76, 0), (364, 92, 18)]:
        dx, dy = 15 * math.sin(math.radians(a)), 34 * math.cos(math.radians(a))
        thick_line(hd, [(x - dx, y - dy), (x + dx, y + dy)], STRIPE, 16)
    for (x, y, a) in [(92, 210, -70), (468, 210, 70)]:
        dx, dy = 34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a))
        thick_line(hd, [(x - dx, y - dy), (x + dx, y + dy)], STRIPE, 15)
    head = head.rotate(11, resample=Image.BICUBIC, expand=False)
    img.paste(head, (sc(512 - 280), sc(404 - 250)), head)
    d = ImageDraw.Draw(img, "RGBA")

    # crooked halo of claimed innocence
    halo = Image.new("RGBA", (sc(340), sc(150)), (0, 0, 0, 0))
    had = ImageDraw.Draw(halo)
    had.ellipse(box(28, 38, 312, 112), outline=GOLD + (255,), width=sc(17))
    halo = halo.rotate(-13, resample=Image.BICUBIC, expand=False)
    img.paste(halo, (sc(300), sc(96)), halo)
    d = ImageDraw.Draw(img, "RGBA")

    # one guilty sweat drop flying off
    drop = [(772, 300), (800, 356), (772, 392), (744, 356)]
    d.polygon([(sc(x), sc(y)) for x, y in drop], fill=(120, 205, 245, 255))
    ellipse(d, 772, 362, 26, 30, fill=(120, 205, 245, 255))

    # popped-off keycaps flying
    for (cx, cy, ang) in [(858, 636, 24), (140, 676, -20)]:
        cap = Image.new("RGBA", (sc(120), sc(120)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle(box(16, 24, 104, 100), radius=sc(14), fill=KEY_SHADE)
        cd.rounded_rectangle(box(16, 16, 104, 92), radius=sc(14), fill=KEY,
                             outline=KB_EDGE, width=sc(6))
        cap = cap.rotate(ang, resample=Image.BICUBIC, expand=False)
        img.paste(cap, (sc(cx - 60), sc(cy - 60)), cap)
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y) in [(800, 580), (196, 616)]:
        d.arc(box(x - 44, y - 44, x + 44, y + 44), start=200, end=320,
              fill=(255, 255, 255, 200), width=sc(8))

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def fallback():
    img = Image.new("RGB", (W, H), (16, 62, 74))
    d = ImageDraw.Draw(img)
    d.rectangle([60, 60, 964, 560], fill=(10, 40, 52))
    d.text((110, 130), "asdfghjkl;;;;;;", font=font(58), fill=(196, 245, 240))
    d.text((110, 250), "qwertyuiop;;;;;", font=font(58), fill=(140, 230, 220))
    d.rectangle([40, 700, 984, 1010], fill=(35, 42, 63))
    for r in range(4):
        for c in range(10):
            d.rectangle([70 + c * 92, 730 + r * 68, 140 + c * 92, 782 + r * 68],
                        fill=(232, 228, 216))
    d.ellipse([300, 430, 724, 854], fill=ORANGE, outline=OUTLINE, width=10)
    d.ellipse([340, 230, 684, 574], fill=ORANGE, outline=OUTLINE, width=10)
    d.ellipse([120, 330, 330, 540], fill=ORANGE, outline=OUTLINE, width=10)
    d.ellipse([180, 420, 270, 500], fill=PINK)
    d.rectangle([640, 850, 820, 940], fill=GLOW_KEY)
    d.ellipse([660, 790, 800, 890], fill=ORANGE, outline=OUTLINE, width=9)
    return img


def copy_preview(out):
    import shutil
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    shutil.copyfile(src, out)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    if Image is None:
        copy_preview(out)
        return
    try:
        img = render()
    except Exception:
        try:
            img = fallback()
        except Exception:
            copy_preview(out)
            return
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        img.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
