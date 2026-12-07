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
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(420):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.6, 2.2)
        a = int(rng.uniform(90, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    return img


def planet(img, cx, cy, r, ring=True):
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(r, 0, -3):
        t = i / r
        col = (int(90 + 90 * t), int(70 + 60 * t), int(170 - 40 * t), 255)
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=col)
    d.ellipse([cx - r * 0.3, cy - r * 0.45, cx - r * 0.02, cy - r * 0.17],
              fill=(255, 255, 255, 55))
    if ring:
        for wdt, alpha in ((14, 60), (8, 120), (4, 200)):
            d.ellipse([cx - r * 1.9, cy - r * 0.32, cx + r * 1.9, cy + r * 0.32],
                      outline=(255, 220, 160, alpha), width=wdt)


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


def traveller(scale=1.0, raise_hand=False, turn=False):
    """Hooded traveller: dark cloak, teal trim, gold clasp, staff."""
    w, h = int(150 * scale), int(300 * scale)
    img = Image.new("RGBA", (w + 80, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = (w + 80) // 2
    cloak = (18, 16, 40, 255)
    # cloak body
    d.polygon([(cx - w * 0.34, h), (cx - w * 0.2, h * 0.34), (cx, h * 0.1),
               (cx + w * 0.2, h * 0.34), (cx + w * 0.34, h)], fill=cloak)
    # hood
    d.ellipse([cx - w * 0.2, 0, cx + w * 0.2, h * 0.3], fill=cloak)
    d.ellipse([cx - w * 0.12, h * 0.05, cx + w * 0.12, h * 0.24],
              fill=(6, 4, 18, 255))
    # eyes glow (front) or hood shadow (back)
    if turn:
        for ex in (-0.05, 0.05):
            d.ellipse([cx + ex * w - 3, h * 0.13, cx + ex * w + 3, h * 0.13 + 6],
                      fill=TEAL + (255,))
    # teal trim + gold clasp
    d.line([cx - w * 0.2, h * 0.34, cx, h * 0.55], fill=TEAL + (220,), width=3)
    d.line([cx + w * 0.2, h * 0.34, cx, h * 0.55], fill=TEAL + (220,), width=3)
    d.ellipse([cx - 6, h * 0.52, cx + 6, h * 0.52 + 12], fill=GOLD + (255,))
    # staff
    sx = cx + w * 0.34
    d.line([sx, h * 0.12, sx, h], fill=(120, 90, 50, 255), width=5)
    d.ellipse([sx - 8, h * 0.05, sx + 8, h * 0.05 + 16], fill=GOLD + (255,))
    # raised hand with spark
    if raise_hand:
        d.line([cx - w * 0.18, h * 0.4, cx - w * 0.44, h * 0.18],
               fill=cloak, width=10)
        hx, hy = cx - w * 0.46, h * 0.16
        d.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=TEAL + (255,))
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
            for fx in range(50, W, 62):
                fh = 90 + (fx * 7) % 130
                d.line([fx, 900, fx, 900 - fh], fill=TEAL + (200,), width=4)
                d.polygon([(fx, 900 - fh - 34), (fx + 18, 900 - fh),
                           (fx, 900 - fh + 22), (fx - 18, 900 - fh)],
                          fill=MAGENTA + (220,))
                d.ellipse([fx - 6, 900 - fh - 6, fx + 6, 900 - fh + 6],
                          fill=GOLD + (255,))
        elif i == 6:
            planet(img, 120, 180, 56, ring=False)
            planet(img, 430, 240, 72)
            chrome_platform(d, W // 2, 830, 180)
        elif i == 7:
            planet(img, W // 2, 268, 62)
            chrome_platform(d, W // 2, 810, 200)
        scenes.append(img)
    return scenes


def frame(scenes, rings, trav, trav_raise, trav_turn, t):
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
    if beat == 0:
        ring = rings[0].rotate(t * 18, resample=Image.BICUBIC)
        s = int(ring.width * (0.35 + 0.65 * min(local * 2.2, 1)))
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (W // 2 - s // 2 - 95, 430 - s // 2))
        img.alpha_composite(trav_raise, (W // 2 - trav_raise.width // 2, 500))
    elif beat == 1:
        ring = rings[1].rotate(-t * 14, resample=Image.BICUBIC)
        img.alpha_composite(ring, (W // 2 - ring.width // 2, 500 - ring.height // 2))
        x = int(W // 2 - trav.width // 2 + (local - 0.5) * 60)
        img.alpha_composite(trav, (x, 560))
    elif beat == 2:
        for j, (rx, ry, sc) in enumerate(((120, 240, 0.8), (420, 200, 1.0),
                                          (270, 130, 0.6))):
            ring = rings[j % 2].rotate(t * (16 + 6 * j), resample=Image.BICUBIC)
            s = int(ring.width * sc)
            ring = ring.resize((s, s))
            img.alpha_composite(ring, (rx - s // 2, ry - s // 2))
    elif beat == 3:
        ring = rings[0].rotate(t * 10, resample=Image.BICUBIC)
        s = int(ring.width * pulse)
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (W // 2 - s // 2, 520 - s // 2))
        img.alpha_composite(trav_raise, (W // 2 - trav_raise.width // 2, 590))
    elif beat == 4:
        x = int(40 + local * (W - 80))
        y = int(640 - 120 * math.sin(local * math.pi)) - 190
        img.alpha_composite(trav, (x - trav.width // 2, y))
        ring = rings[1].rotate(t * 20, resample=Image.BICUBIC)
        s = int(ring.width * 0.55)
        ring = ring.resize((s, s))
        img.alpha_composite(ring, (x - s // 2, y - 60))
    elif beat == 5:
        ring = rings[0].rotate(-t * 12, resample=Image.BICUBIC)
        img.alpha_composite(ring, (W // 2 - ring.width // 2, 300 - ring.height // 2))
        img.alpha_composite(trav, (W // 2 - trav.width // 2, 600))
    elif beat == 6:
        for j, sc in enumerate((1.0, 0.7, 0.45)):
            ring = rings[j % 2].rotate(t * (12 + 8 * j) * (1 if j % 2 == 0 else -1),
                                       resample=Image.BICUBIC)
            s = int(ring.width * sc * (0.9 + 0.1 * pulse))
            ring = ring.resize((s, s))
            img.alpha_composite(ring, (W // 2 - s // 2, 430 - s // 2))
        img.alpha_composite(trav_raise, (W // 2 - trav_raise.width // 2, 545))
    else:
        ring = rings[0].rotate(t * 9, resample=Image.BICUBIC)
        img.alpha_composite(ring, (W // 2 - ring.width // 2, 400 - ring.height // 2))
        img.alpha_composite(trav_turn, (W // 2 - trav_turn.width // 2, 510))
        if local > 0.35:
            text_glow(img, "ASTRAL AGE", 92, size=58)
            text_glow(img, "ONE MINUTE OF STAR MAGIC", 148, size=21, color=TEAL)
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
    trav = traveller(1.0)
    trav_raise = traveller(1.0, raise_hand=True)
    trav_turn = traveller(1.15, turn=True)
    frames_dir = os.path.join(OUT, "_frames")
    os.makedirs(frames_dir, exist_ok=True)
    for i in range(FRAMES):
        img = frame(scenes, rings, trav, trav_raise, trav_turn, i / FPS)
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
