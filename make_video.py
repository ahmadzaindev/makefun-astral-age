"""Astral Age Sprint — make the pilot video (run on your own machine).

Builds video.mp4: a 60-second vertical (540x960) 80s New Age space
magic fantasy pilot. Everything is generated here: nebula skies from
layered radial gradients, chrome geometry, glowing sigils, a hooded
traveller drawn from shapes (met in the first shot, back by the last),
and an original synth-pad score written as raw samples. No borrowed
footage, art, music, logos or characters.

Eight beats, one per eighth of the runtime:
 1 traveller on a chrome platform raises a hand; a sigil ignites
 2 the traveller walks toward a ringed portal under a ringed planet
 3 chrome pyramids and turning sigil rings
 4 a hand touches a star-map sigil; constellations light up
 5 a bridge of light over a nebula storm
 6 a crystal garden of chrome flowers
 7 twin moons; the rings align above the traveller's staff
 8 the traveller turns, sigil crown lit, title glow: ASTRAL AGE
"""

import math
import os
import random
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960
FPS = 24
DURATION = 60
FRAMES = FPS * DURATION
OUT = os.path.dirname(os.path.abspath(__file__))
random.seed(7394)
np.random.seed(7394)

TEAL = (90, 230, 210)
GOLD = (255, 205, 110)
MAGENTA = (255, 110, 200)
VIOLET = (150, 110, 255)
CREAM = (245, 240, 225)
CHROME = (205, 215, 230)


def nebula(palette, seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (8, 6, 26)
    for color, cx, cy, r, strength in palette:
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)
        glow = np.exp(-d2 * 2.2) * strength
        for ch in range(3):
            base[:, :, ch] += glow * color[ch]
    # wispy bands
    for k in range(5):
        phase = rng.uniform(0, 6.28)
        band = np.exp(-((yy - (H * (0.2 + 0.16 * k) + 60 * np.sin(xx / 90 + phase))) ** 2) / (2 * 46 ** 2))
        col = palette[k % len(palette)][0]
        for ch in range(3):
            base[:, :, ch] += band * col[ch] * 0.35
    img = Image.fromarray(np.clip(base * 1.18, 0, 255).astype(np.uint8))
    # airbrush glow: a blurred copy screened back over the base
    glow = img.filter(ImageFilter.GaussianBlur(26))
    img = Image.blend(img, glow, 0.42)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(420):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.6, 2.2)
        a = int(rng.uniform(90, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    return img


def planet(img, cx, cy, r, ring=True):
    """Banded airbrushed gas giant: violet/teal/pink bands, crescent
    shadow on the night side, chrome ring with a soft glow."""
    size = r * 2
    ball = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bd = ImageDraw.Draw(ball, "RGBA")
    bands = [(88, 70, 180), (150, 110, 255), (90, 230, 210),
             (255, 110, 200), (120, 90, 220), (70, 60, 150)]
    for y in range(size):
        t = y / size
        col = bands[min(int(t * len(bands)), len(bands) - 1)]
        wave = int(6 * math.sin(t * 22))
        bd.line([0, y + wave, size, y + wave], fill=col + (255,))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size, size], fill=255)
    ball.putalpha(mask)
    ball = ball.filter(ImageFilter.GaussianBlur(1.2))
    img.alpha_composite(ball, (cx - r, cy - r))
    d = ImageDraw.Draw(img, "RGBA")
    # crescent night shadow + rim light (kept soft so the bands glow)
    d.ellipse([cx + r * 0.15, cy - r, cx + r * 1.7, cy + r],
              fill=(10, 8, 34, 62))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=95, end=265,
          fill=(200, 240, 255, 220), width=max(2, r // 18))
    d.ellipse([cx - r * 0.62, cy - r * 0.72, cx - r * 0.2, cy - r * 0.34],
              fill=(255, 255, 255, 70))
    if ring:
        for wdt, alpha in ((16, 50), (9, 110), (4, 210)):
            d.ellipse([cx - r * 2.0, cy - r * 0.34, cx + r * 2.0, cy + r * 0.34],
                      outline=(230, 238, 250, alpha), width=wdt)
        d.ellipse([cx - r * 1.62, cy - r * 0.27, cx + r * 1.62, cy + r * 0.27],
                  outline=(255, 205, 110, 150), width=2)


def sigil_ring(size, color, teeth=12):
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    c = size // 2
    for rr, wdt in ((c - 6, 5), (c - 26, 3), (c - 52, 2)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=color + (230,), width=wdt)
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        x1, y1 = c + (c - 52) * math.cos(a), c + (c - 52) * math.sin(a)
        x2, y2 = c + (c - 10) * math.cos(a), c + (c - 10) * math.sin(a)
        d.line([x1, y1, x2, y2], fill=color + (200,), width=3)
        d.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=color + (255,))
    d.polygon([(c, c - 34), (c + 30, c + 22), (c - 30, c + 22)],
              outline=color + (220,), width=3)
    return ring


def _star(d, x, y, r, color):
    d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
               (x + r * 0.28, y + r * 0.28), (x, y + r),
               (x - r * 0.28, y + r * 0.28), (x - r, y),
               (x - r * 0.28, y - r * 0.28)], fill=color)


def traveller(scale=1.0, raise_hand=False, turn=False, walk=False):
    """The Star Traveller: a hooded young mage drawn large and detailed
    so she reads at a glance — visible face with glowing teal eyes,
    chrome circlet with a crystal, long dark hair, an indigo cloak
    embroidered with gold stars, a crystal clasp, and a chrome staff
    crowned with a glowing orb. Poses: raise_hand (casting), turn
    (front-facing reveal), walk (cloak swaying mid-stride)."""
    w, h = int(210 * scale), int(430 * scale)
    pad = int(90 * scale)
    img = Image.new("RGBA", (w + 2 * pad, h + int(30 * scale)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx = (w + 2 * pad) // 2
    sway = int(14 * scale) if walk else 0
    cloak = (26, 22, 62, 255)
    cloak_hi = (52, 44, 110, 255)
    lining = (24, 120, 118, 255)
    skin = (238, 199, 164, 255)
    hair = (30, 20, 48, 255)
    # --- cloak body (layered, with a lit shoulder) ---
    d.polygon([(cx - w * 0.46 + sway, h), (cx - w * 0.3, h * 0.36),
               (cx - w * 0.12, h * 0.2), (cx + w * 0.12, h * 0.2),
               (cx + w * 0.3, h * 0.36), (cx + w * 0.46 + sway, h)],
              fill=cloak)
    d.polygon([(cx - w * 0.3, h * 0.36), (cx - w * 0.12, h * 0.2),
               (cx - w * 0.02, h * 0.34), (cx - w * 0.18, h * 0.5)],
              fill=cloak_hi)
    # teal lining V + gold trim
    d.polygon([(cx - w * 0.13, h * 0.24), (cx, h * 0.46),
               (cx + w * 0.13, h * 0.24), (cx + w * 0.07, h * 0.24),
               (cx, h * 0.4), (cx - w * 0.07, h * 0.24)], fill=lining)
    d.line([cx - w * 0.3, h * 0.36, cx - w * 0.44 + sway, h],
           fill=GOLD + (200,), width=max(2, int(3 * scale)))
    d.line([cx + w * 0.3, h * 0.36, cx + w * 0.44 + sway, h],
           fill=GOLD + (200,), width=max(2, int(3 * scale)))
    # gold star embroidery on the cloak
    rng = random.Random(7)
    for _ in range(16):
        ex = cx + rng.uniform(-0.3, 0.3) * w
        ey = h * rng.uniform(0.5, 0.94)
        _star(d, ex, ey, rng.uniform(3, 6) * scale,
              (GOLD if rng.random() < 0.6 else TEAL) + (210,))
    # belt + crystal clasp
    d.rectangle([cx - w * 0.24, h * 0.56, cx + w * 0.24, h * 0.6],
                fill=(40, 32, 84, 255))
    d.line([cx - w * 0.24, h * 0.58, cx + w * 0.24, h * 0.58],
           fill=GOLD + (220,), width=max(2, int(2 * scale)))
    d.polygon([(cx, h * 0.5), (cx + w * 0.055, h * 0.545),
               (cx, h * 0.59), (cx - w * 0.055, h * 0.545)],
              fill=MAGENTA + (255,), outline=CHROME + (255,))
    # --- hair behind the face ---
    d.polygon([(cx - w * 0.17, h * 0.06), (cx - w * 0.2, h * 0.3),
               (cx - w * 0.1, h * 0.34), (cx - w * 0.09, h * 0.12)],
              fill=hair)
    d.polygon([(cx + w * 0.17, h * 0.06), (cx + w * 0.2, h * 0.3),
               (cx + w * 0.1, h * 0.34), (cx + w * 0.09, h * 0.12)],
              fill=hair)
    # --- hood (outer + teal inner rim) ---
    d.ellipse([cx - w * 0.21, 0, cx + w * 0.21, h * 0.3], fill=cloak)
    d.ellipse([cx - w * 0.175, h * 0.02, cx + w * 0.175, h * 0.27],
              fill=lining)
    # --- face ---
    d.ellipse([cx - w * 0.135, h * 0.045, cx + w * 0.135, h * 0.25],
              fill=skin)
    d.ellipse([cx - w * 0.135, h * 0.045, cx + w * 0.135, h * 0.13],
              fill=hair)  # fringe
    # glowing eyes (both poses show the face; 'turn' brightens them)
    eye_r = max(2.5, 4.5 * scale) if turn else max(2.0, 3.5 * scale)
    for ex in (-0.055, 0.055):
        exx = cx + ex * w
        d.ellipse([exx - eye_r * 2.2, h * 0.145 - eye_r * 2.2,
                   exx + eye_r * 2.2, h * 0.145 + eye_r * 2.2],
                  fill=TEAL + (90,))
        d.ellipse([exx - eye_r, h * 0.145 - eye_r,
                   exx + eye_r, h * 0.145 + eye_r], fill=TEAL + (255,))
        d.ellipse([exx - eye_r * 0.4, h * 0.145 - eye_r * 0.4,
                   exx + eye_r * 0.4, h * 0.145 + eye_r * 0.4],
                  fill=(255, 255, 255, 255))
    d.line([cx, h * 0.16, cx - w * 0.012, h * 0.19],
           fill=(190, 140, 110, 255), width=max(1, int(2 * scale)))
    d.arc([cx - w * 0.035, h * 0.19, cx + w * 0.035, h * 0.225],
          start=15, end=165, fill=(150, 80, 80, 255),
          width=max(1, int(2 * scale)))
    # chrome circlet + crystal
    d.arc([cx - w * 0.14, h * 0.05, cx + w * 0.14, h * 0.16],
          start=180, end=360, fill=CHROME + (255,),
          width=max(2, int(4 * scale)))
    d.polygon([(cx, h * 0.085), (cx + w * 0.03, h * 0.115),
               (cx, h * 0.145), (cx - w * 0.03, h * 0.115)],
              fill=TEAL + (255,), outline=CHROME + (255,))
    # --- staff: chrome shaft, spiral bands, glowing orb ---
    sx = cx + w * 0.4
    tilt = int(10 * scale) if walk else 0
    d.line([sx + tilt, h * 0.1, sx, h], fill=CHROME + (255,),
           width=max(3, int(6 * scale)))
    for k in range(5):
        yy = h * (0.3 + 0.13 * k)
        d.line([sx + tilt * (1 - k / 5) - w * 0.02, yy,
                sx + tilt * (1 - k / 5) + w * 0.02, yy - h * 0.02],
               fill=GOLD + (230,), width=max(2, int(3 * scale)))
    ox, oy = sx + tilt, h * 0.055
    orb_r = int(26 * scale)
    d.ellipse([ox - orb_r * 1.9, oy - orb_r * 1.9,
               ox + orb_r * 1.9, oy + orb_r * 1.9], fill=GOLD + (60,))
    d.ellipse([ox - orb_r, oy - orb_r, ox + orb_r, oy + orb_r],
              fill=(255, 225, 150, 255))
    d.ellipse([ox - orb_r * 0.55, oy - orb_r * 0.7,
               ox + orb_r * 0.1, oy - orb_r * 0.05],
              fill=(255, 255, 255, 230))
    d.ellipse([ox - orb_r * 1.5, oy - orb_r * 0.4,
               ox + orb_r * 1.5, oy + orb_r * 0.4],
              outline=CHROME + (200,), width=max(1, int(2 * scale)))
    # --- raised casting hand with a palm sigil ---
    if raise_hand:
        hx, hy = cx - w * 0.52, h * 0.14
        d.line([cx - w * 0.2, h * 0.38, hx + w * 0.04, hy + h * 0.03],
               fill=cloak, width=max(6, int(16 * scale)))
        d.line([cx - w * 0.2, h * 0.38, hx + w * 0.04, hy + h * 0.03],
               fill=GOLD + (160,), width=max(2, int(3 * scale)))
        d.ellipse([hx - w * 0.045, hy - h * 0.02, hx + w * 0.045,
                   hy + h * 0.02], fill=skin)
        pr = int(30 * scale)
        d.ellipse([hx - pr, hy - pr, hx + pr, hy + pr],
                  outline=TEAL + (255,), width=max(2, int(3 * scale)))
        d.polygon([(hx, hy - pr * 0.6), (hx + pr * 0.5, hy + pr * 0.45),
                   (hx - pr * 0.5, hy + pr * 0.45)],
                  outline=GOLD + (255,), width=max(1, int(2 * scale)))
        _star(d, hx, hy, pr * 0.5, (255, 255, 255, 255))
    return img


def chrome_platform(d, cx, cy, w):
    d.polygon([(cx - w, cy), (cx - w * 0.6, cy - 26), (cx + w * 0.6, cy - 26),
               (cx + w, cy)], fill=(60, 70, 95, 255))
    d.polygon([(cx - w * 0.6, cy - 26), (cx + w * 0.6, cy - 26),
               (cx + w * 0.45, cy - 40), (cx - w * 0.45, cy - 40)],
              fill=CHROME + (255,))
    d.line([cx - w, cy, cx + w, cy], fill=TEAL + (200,), width=3)


def text_glow(img, text, cy, size=54, color=CREAM):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    try:
        from PIL import ImageFont
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except Exception:
        font = None
    d.text((W // 2, cy), text, fill=color + (255,), font=font, anchor="mm")
    glow = layer.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(glow)
    img.alpha_composite(layer)


def build_scenes():
    scenes = []
    palettes = [
        [(VIOLET, 140, 240, 300, 0.85), (TEAL, 430, 700, 260, 0.5),
         (MAGENTA, 480, 180, 200, 0.45)],
        [(TEAL, 120, 300, 280, 0.7), (VIOLET, 440, 620, 300, 0.8),
         (GOLD, 300, 120, 170, 0.35)],
        [(MAGENTA, 150, 220, 280, 0.75), (VIOLET, 430, 560, 320, 0.8),
         (TEAL, 260, 880, 240, 0.5)],
        [(VIOLET, 270, 200, 340, 0.9), (TEAL, 120, 760, 240, 0.55),
         (MAGENTA, 470, 820, 220, 0.5)],
        [(TEAL, 270, 480, 360, 0.65), (MAGENTA, 110, 150, 230, 0.6),
         (VIOLET, 460, 240, 260, 0.75)],
        [(GOLD, 150, 260, 250, 0.5), (TEAL, 420, 480, 300, 0.7),
         (VIOLET, 200, 820, 280, 0.7)],
        [(VIOLET, 130, 200, 270, 0.8), (TEAL, 450, 300, 260, 0.65),
         (MAGENTA, 270, 760, 300, 0.55)],
        [(VIOLET, 270, 300, 380, 0.95), (GOLD, 270, 560, 260, 0.5),
         (TEAL, 110, 820, 230, 0.55)],
    ]
    for i, pal in enumerate(palettes):
        img = nebula(pal, seed=100 + i).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        if i == 0:
            planet(img, 400, 210, 86)
            chrome_platform(d, W // 2, 800, 190)
        elif i == 1:
            planet(img, 130, 190, 64)
            d.ellipse([W // 2 - 120, 300, W // 2 + 120, 700],
                      outline=TEAL + (200,), width=6)
            d.ellipse([W // 2 - 92, 330, W // 2 + 92, 670],
                      outline=GOLD + (160,), width=3)
            chrome_platform(d, W // 2, 840, 210)
        elif i == 2:
            for px, ph in ((110, 300), (270, 420), (430, 260)):
                d.polygon([(px - 90, 860), (px, 860 - ph), (px + 90, 860)],
                          fill=(52, 62, 88, 255))
                d.polygon([(px, 860 - ph), (px + 90, 860), (px + 20, 860)],
                          fill=CHROME + (200,))
            d.line([0, 860, W, 860], fill=TEAL + (160,), width=3)
        elif i == 3:
            pts = [(90, 700), (170, 560), (270, 640), (350, 480), (450, 560),
                   (270, 360)]
            d.line(pts, fill=GOLD + (200,), width=3)
            for x, y in pts:
                d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=CREAM + (255,))
        elif i == 4:
            for k in range(7):
                x = 40 + k * 76
                y = 640 - int(120 * math.sin(k / 6 * math.pi))
                d.ellipse([x - 26, y - 8, x + 26, y + 8], fill=TEAL + (170,))
            planet(img, 430, 170, 52, ring=False)
        elif i == 5:
            for fx in range(36, W, 58):
                fh = 130 + (fx * 7) % 190
                d.line([fx, 940, fx, 940 - fh], fill=TEAL + (220,), width=5)
                d.polygon([(fx, 940 - fh - 52), (fx + 27, 940 - fh),
                           (fx, 940 - fh + 34), (fx - 27, 940 - fh)],
                          fill=MAGENTA + (235,), outline=CHROME + (180,))
                d.ellipse([fx - 8, 940 - fh - 8, fx + 8, 940 - fh + 8],
                          fill=GOLD + (255,))
            # foreground crystal shards framing the garden
            for sx, sh in ((18, 210), (500, 260), (64, 120)):
                d.polygon([(sx, 960), (sx + 16, 960 - sh), (sx + 34, 960)],
                          fill=TEAL + (200,), outline=CHROME + (200,))
        elif i == 6:
            planet(img, 120, 180, 56, ring=False)
            planet(img, 430, 240, 72)
            chrome_platform(d, W // 2, 830, 180)
        elif i == 7:
            planet(img, W // 2, 268, 62)
            chrome_platform(d, W // 2, 810, 200)
        scenes.append(img)
    return scenes


def frame(scenes, rings, trav, trav_raise, trav_turn, trav_walk,
          trav_small, t):
    beat = min(int(t / DURATION * 8), 7)
    local = (t - beat * DURATION / 8) / (DURATION / 8)   # 0..1 in beat
    img = scenes[beat].copy()
    # slow push-in
    zoom = 1.0 + 0.05 * local
    nw, nh = int(W * zoom), int(H * zoom)
    img = img.resize((nw, nh)).crop(((nw - W) // 2, (nh - H) // 2,
                                     (nw - W) // 2 + W, (nh - H) // 2 + H))
    d = ImageDraw.Draw(img, "RGBA")
    pulse = 0.75 + 0.25 * math.sin(t * 2.4)
    def place(sprite, cx, bottom):
        img.alpha_composite(sprite, (int(cx - sprite.width / 2),
                                     int(bottom - sprite.height)))

    if beat == 0:
        # opening grab: the Traveller fills the frame, casting — a huge
        # sigil ignites above her raised hand, ringed planet behind
        ring = rings[0].rotate(t * 18, resample=Image.BICUBIC)
        s = int(ring.width * 1.25 * (0.4 + 0.6 * min(local * 2.2, 1)))
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (150 - s // 2, 250 - s // 2))
        place(trav_raise, W // 2 + 30, 900)
    elif beat == 1:
        ring = rings[1].rotate(-t * 14, resample=Image.BICUBIC)
        img.alpha_composite(ring, (W // 2 - ring.width // 2, 500 - ring.height // 2))
        x = int(W // 2 + (local - 0.5) * 70)
        place(trav_walk, x, 915)
    elif beat == 2:
        for j, (rx, ry, sc) in enumerate(((120, 240, 0.8), (420, 200, 1.0),
                                          (270, 130, 0.6))):
            ring = rings[j % 2].rotate(t * (16 + 6 * j), resample=Image.BICUBIC)
            s = int(ring.width * sc)
            ring = ring.resize((s, s))
            img.alpha_composite(ring, (rx - s // 2, ry - s // 2))
        # she stands on the tallest chrome pyramid, staff orb lit
        place(trav_small, 270, 452)
    elif beat == 3:
        ring = rings[0].rotate(t * 10, resample=Image.BICUBIC)
        s = int(ring.width * 1.15 * pulse)
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (210 - s // 2, 470 - s // 2))
        place(trav_raise, 330, 905)
    elif beat == 4:
        x = int(90 + local * (W - 180))
        y = int(640 - 120 * math.sin(local * math.pi))
        place(trav_walk, x, y + 8)
        ring = rings[1].rotate(t * 20, resample=Image.BICUBIC)
        s = int(ring.width * 0.6)
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (x - s // 2, y - 330))
    elif beat == 5:
        ring = rings[0].rotate(-t * 12, resample=Image.BICUBIC)
        img.alpha_composite(ring, (W // 2 - ring.width // 2, 290 - ring.height // 2))
        place(trav, W // 2, 905)
    elif beat == 6:
        for j, sc in enumerate((1.15, 0.8, 0.5)):
            ring = rings[j % 2].rotate(t * (12 + 8 * j) * (1 if j % 2 == 0 else -1),
                                       resample=Image.BICUBIC)
            s = int(ring.width * sc * (0.9 + 0.1 * pulse))
            ring = ring.resize((s, s))
            img.alpha_composite(ring, (330 - s // 2, 300 - s // 2))
        place(trav_raise, W // 2 - 20, 905)
    else:
        # finale: front-facing reveal, sigil crown halo behind her head
        ring = rings[0].rotate(t * 9, resample=Image.BICUBIC)
        s = int(ring.width * 1.3)
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (W // 2 - s // 2, 430 - s // 2))
        place(trav_turn, W // 2, 910)
        if local > 0.3:
            text_glow(img, "ASTRAL AGE", 84, size=60)
            text_glow(img, "ONE MINUTE OF STAR MAGIC", 140, size=21, color=TEAL)
    # a comet streaks across every beat
    cxx = int((t * 90) % (W + 260)) - 130
    cyy = int(120 + (beat * 67) % 300 + 40 * math.sin(t))
    for k in range(9):
        a = 200 - k * 20
        d.ellipse([cxx - k * 13, cyy + k * 5, cxx - k * 13 + 5,
                   cyy + k * 5 + 5], fill=(200, 240, 255, a))
    _star(d, cxx, cyy, 9, (255, 255, 255, 240))
    # twinkling sparkles
    rng = random.Random(int(t * FPS))
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 180))
    # soft vignette
    return img.convert("RGB")


def make_audio(path):
    sr = 22050
    n = sr * DURATION
    t = np.arange(n) / sr
    audio = np.zeros(n)
    chords = [(110.0, 130.81, 164.81),      # A minor
              (87.31, 110.0, 130.81),       # F major
              (130.81, 164.81, 196.0),      # C major
              (98.0, 123.47, 146.83)]       # G major
    seg = DURATION // 4
    for i, chord in enumerate(chords):
        s0, s1 = i * seg * sr, (i + 1) * seg * sr
        tt = t[s0:s1]
        env = np.minimum(1, np.minimum((tt - tt[0]) / 2.5,
                                       (tt[-1] - tt) / 2.5 + 0.001))
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)
                  for f in chord) / len(chord)
        audio[s0:s1] += pad * env * 0.5
    # gentle pentatonic arpeggio, one note every two seconds
    scale = [440.0, 523.25, 587.33, 659.25, 783.99, 880.0]
    rng = random.Random(11)
    for k in range(DURATION // 2):
        f = scale[rng.randrange(len(scale))]
        s0 = k * 2 * sr
        tt = np.arange(sr * 2) / sr
        env = np.exp(-tt * 1.8)
        audio[s0:s0 + sr * 2] += np.sin(2 * np.pi * f * tt) * env * 0.16
    audio = audio / max(1e-9, np.max(np.abs(audio))) * 0.8
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    scenes = build_scenes()
    rings = [sigil_ring(300, TEAL), sigil_ring(300, GOLD, teeth=9)]
    trav = traveller(1.05)
    trav_raise = traveller(1.35, raise_hand=True)
    trav_turn = traveller(1.4, turn=True)
    trav_walk = traveller(1.1, walk=True)
    trav_small = traveller(0.5)
    frames_dir = os.path.join(OUT, "_frames")
    os.makedirs(frames_dir, exist_ok=True)
    for i in range(FRAMES):
        img = frame(scenes, rings, trav, trav_raise, trav_turn,
                    trav_walk, trav_small, i / FPS)
        img.save(os.path.join(frames_dir, f"f{i:05d}.png"))
        if i % 240 == 0:
            print(f"frame {i}/{FRAMES}", flush=True)
    wav = os.path.join(OUT, "_score.wav")
    make_audio(wav)
    video = os.path.join(OUT, "video.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
         "-i", os.path.join(frames_dir, "f%05d.png"), "-i", wav,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         "-c:a", "aac", "-shortest", video], check=True)
    print(video)


if __name__ == "__main__":
    main()
