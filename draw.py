#!/usr/bin/env python3
"""Draw the v8 news front page for 3 December 2026 (code-drawn, PIL only).

Same layout and verified facts as v7. V8 changes: painterly treatment
(bloom halo around the blast, faint grain, richer dusk sky with stars and
cloud streaks, warm window glints, a shimmer path on the boat panel sea,
a spotlight cone over the Rubio figure) and slightly larger panel subheads.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 1024
CREAM = (246, 241, 231)
NAVY = (31, 42, 74)
RED = (214, 48, 32)
DARK = (20, 22, 30)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w):
    """Largest font size (<= size) whose text fits max_w."""
    while size > 10:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, 10)


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def vgrad(size, stops):
    """Vertical gradient image from (pos, color) stops."""
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                k = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                px[0, y] = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                break
        else:
            px[0, y] = stops[-1][1]
    return img.resize((w, h))


def starburst(cx, cy, spikes, r_out, r_in, rot=0.0):
    pts = []
    for i in range(spikes * 2):
        ang = rot + math.pi * i / spikes
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def main():
    rng = random.Random(20261203)
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    f = fit(d, "THE WORLD", SERIF_B, 104, 948)
    d.text((512, 12), "THE WORLD", font=f, fill=DARK, anchor="mt")
    d.line([(28, 128), (996, 128)], fill=DARK, width=3)
    d.line([(28, 134), (996, 134)], fill=DARK, width=1)

    # ---- date band ----
    d.rectangle([28, 148, 996, 198], fill=NAVY)
    f = fit(d, "THURSDAY, 3 DECEMBER 2026", SANS_B, 44, 948)
    d.text((512, 173), "THURSDAY, 3 DECEMBER 2026", font=f,
           fill=(255, 255, 255), anchor="mm")

    # ---- Kyiv panel ----
    px0, py0, px1, py1 = 28, 206, 996, 396
    pw, ph = px1 - px0, py1 - py0
    panel = vgrad((pw, ph), [
        (0.0, (13, 15, 42)),
        (0.45, (58, 38, 74)),
        (0.78, (150, 62, 52)),
        (1.0, (202, 98, 42)),
    ]).convert("RGBA")
    pd = ImageDraw.Draw(panel)

    # faint stars in the top of the sky
    for _ in range(46):
        x = rng.randint(4, pw - 4)
        y = rng.randint(4, 62)
        a = rng.randint(70, 190)
        r = 1 if rng.random() < 0.8 else 2
        pd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 214, a))

    # thin cloud streaks
    clouds = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for cx, cy, cw, chh in [(150, 34, 300, 12), (620, 58, 260, 10),
                            (880, 26, 200, 9)]:
        cd.ellipse([cx - cw // 2, cy - chh // 2, cx + cw // 2, cy + chh // 2],
                   fill=(216, 196, 210, 30))
    clouds = clouds.filter(ImageFilter.GaussianBlur(7))
    panel.alpha_composite(clouds)

    # bloom halo around the blast, behind the buildings
    bx, by = 640 - px0, 300 - py0
    halo = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for r, a in [(230, 26), (190, 40), (150, 58), (115, 82), (85, 110)]:
        hd.ellipse([bx - r, by - r, bx + r, by + r],
                   fill=(255, 138, 42, a))
    halo = halo.filter(ImageFilter.GaussianBlur(26))
    panel.alpha_composite(halo)

    # buildings (deterministic); lower rooftops around the blast gap
    buildings = []
    x = 0
    while x < pw:
        w = rng.randint(44, 68)
        if 480 <= x <= 700:
            top = rng.randint(118, 146)
        else:
            top = rng.randint(44, 138)
        buildings.append((x, w, top))
        x += w + rng.randint(2, 6)

    for (bx0, bw, top) in buildings:
        pd.rectangle([bx0, top, bx0 + bw, ph], fill=(18, 20, 38, 255))
        # side shading: lit left face, darker right face
        pd.rectangle([bx0, top, bx0 + 4, ph], fill=(30, 34, 60, 255))
        pd.rectangle([bx0 + bw - 5, top, bx0 + bw, ph], fill=(10, 11, 24, 255))
        # warm roofline
        near = abs((bx0 + bw / 2) - bx) < 210
        pd.line([(bx0, top), (bx0 + bw, top)],
                fill=(255, 176, 96, 255) if near else (196, 178, 140, 255),
                width=2)
        # windows
        for wy in range(top + 12, ph - 8, 17):
            for wx in range(bx0 + 7, bx0 + bw - 7, 14):
                dist = math.hypot(wx + 3 - bx, wy + 4 - by)
                if dist < 170:
                    col = rng.choice([(255, 186, 92), (255, 214, 130),
                                      (255, 150, 60)])
                else:
                    col = rng.choice([(255, 196, 92), (255, 168, 64),
                                      (255, 228, 150), (52, 56, 82),
                                      (52, 56, 82)])
                pd.rectangle([wx, wy, wx + 6, wy + 9], fill=col + (255,))

    # warm wash over rooftops near the blast (tints windows/roofs)
    wash = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.ellipse([bx - 150, by - 80, bx + 150, by + 90],
               fill=(255, 150, 52, 52))
    wash = wash.filter(ImageFilter.GaussianBlur(24))
    panel.alpha_composite(wash)

    # explosion: jagged ASYMMETRIC starburst, fully inside the panel
    ex, ey = bx, by
    burst = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    bd = ImageDraw.Draw(burst)
    jr = random.Random(77)
    spikes = 14
    angs = []
    for i in range(spikes * 2):
        base = math.pi * i / spikes
        angs.append(base + jr.uniform(-0.22, 0.22))
    # per-spike radii: uneven outer/inner lengths so it never reads as a sun
    radii = []
    for i in range(spikes * 2):
        if i % 2 == 0:
            radii.append(jr.uniform(46, 70))
        else:
            radii.append(jr.uniform(20, 36))
    for scale, col in [(1.00, (216, 60, 20, 255)),
                       (0.74, (244, 128, 28, 255)),
                       (0.50, (250, 196, 58, 255)),
                       (0.24, (255, 242, 196, 255))]:
        pts = []
        for i, a in enumerate(angs):
            r = radii[i] * scale
            pts.append((ex + 5 + r * math.cos(a), ey + 3 + r * math.sin(a)))
        bd.polygon(pts, fill=col)
    burst = burst.filter(ImageFilter.GaussianBlur(1))
    panel.alpha_composite(burst)

    # embers around the burst (kept inside the panel)
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(66, 84)
        exx = ex + r * math.cos(a)
        eyy = ey + r * math.sin(a)
        if 4 < exx < pw - 4 and 4 < eyy < ph - 4:
            rr = rng.randint(1, 3)
            col = rng.choice([(255, 190, 80), (255, 150, 50),
                              (255, 220, 140)])
            pd.ellipse([exx - rr, eyy - rr, exx + rr, eyy + rr],
                       fill=col + (255,))

    # smoke: two columns anchored to real rooftops + one wisp attached
    # to the burst (all coordinates panel-relative; nothing floats free)
    smoke = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)

    def roof_at(px):
        for (bx0, bw, top) in buildings:
            if bx0 <= px <= bx0 + bw:
                return top
        return 120

    def smoke_chain(points, r0, r1):
        for i, (sx, sy) in enumerate(points):
            k = i / max(1, len(points) - 1)
            rr = r0 + (r1 - r0) * k
            sd.ellipse([sx - rr, sy - rr, sx + rr, sy + rr],
                       fill=(204, 204, 210, 150))

    for cx in (110, 420):
        base = roof_at(cx) + 2
        top = max(8, base - 68)
        n = 5
        pts = [(cx + ((-1) ** i) * 3, base - (base - top) * i / (n - 1))
               for i in range(n)]
        smoke_chain(pts, 10, 17)
    # wisp curling up-left, starting on the burst edge
    smoke_chain([(596, 84), (578, 70), (560, 58), (544, 48)], 7, 12)
    smoke = smoke.filter(ImageFilter.GaussianBlur(5))
    panel.alpha_composite(smoke)

    img.paste(panel.convert("RGB"), (px0, py0))

    # ---- headline band ----
    d.rectangle([28, 408, 996, 544], fill=NAVY)
    d.text((48, 416), "UKRAINE WAR", font=font(SANS_B, 28),
           fill=(255, 96, 62), anchor="lt")
    f = fit(d, "KYIV UNDER ATTACK", SANS_B, 84, 948)
    d.text((48, 444), "KYIV UNDER ATTACK", font=f, fill=(255, 255, 255),
           anchor="lt")
    d.text((48, 512), "Russian strikes damage a German facility; "
           "25 killed across Ukraine.", font=font(SANS, 25),
           fill=(226, 232, 244), anchor="lt")

    # ---- three lower panels ----
    cols = [(28, 340), (352, 672), (684, 996)]
    py0, py1 = 556, 690

    # panel 1: UAE + Sudan flags
    p1 = Image.new("RGB", (312, 134), CREAM)
    p1d = ImageDraw.Draw(p1)
    # UAE flag at (20, 14), 120x72
    fx, fy, fw, fh = 20, 14, 120, 72
    p1d.rectangle([fx + 30, fy, fx + fw, fy + fh // 3], fill=(0, 122, 61))
    p1d.rectangle([fx + 30, fy + fh // 3, fx + fw, fy + 2 * fh // 3],
                  fill=(255, 255, 255))
    p1d.rectangle([fx + 30, fy + 2 * fh // 3, fx + fw, fy + fh],
                  fill=(0, 0, 0))
    p1d.rectangle([fx, fy, fx + 30, fy + fh], fill=(200, 16, 46))
    p1d.rectangle([fx, fy, fx + fw, fy + fh], outline=(90, 90, 90), width=1)
    # Sudan flag at (172, 14), 120x72
    fx = 172
    p1d.rectangle([fx, fy, fx + fw, fy + fh // 3], fill=(210, 16, 52))
    p1d.rectangle([fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3],
                  fill=(255, 255, 255))
    p1d.rectangle([fx, fy + 2 * fh // 3, fx + fw, fy + fh], fill=(0, 0, 0))
    p1d.polygon([(fx, fy), (fx, fy + fh), (fx + 52, fy + fh // 2)],
                fill=(0, 122, 61))
    p1d.rectangle([fx, fy, fx + fw, fy + fh], outline=(90, 90, 90), width=1)
    img.paste(p1, (cols[0][0], py0))

    # panel 2: boat on the sea, moonlight shimmer path
    p2 = vgrad((312, 134), [(0.0, (22, 48, 104)), (1.0, (36, 82, 148))])
    p2 = p2.convert("RGBA")
    p2d = ImageDraw.Draw(p2)
    # moon glow top-right
    glow = Image.new("RGBA", (312, 134), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([232, -28, 312, 52], fill=(255, 238, 196, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    p2.alpha_composite(glow)
    # shimmer path: warm dashes on the water BELOW the hull only,
    # plus a soft reflection column under the boat
    refl = Image.new("RGBA", (312, 134), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    rd.ellipse([128, 108, 184, 134], fill=(255, 214, 140, 46))
    refl = refl.filter(ImageFilter.GaussianBlur(6))
    p2.alpha_composite(refl)
    for i, yy in enumerate(range(116, 133, 5)):
        wdt = 16 + ((i * 7) % 18)
        xx = 132 + ((i * 13) % 22) - 11
        a = 80 + ((i * 37) % 80)
        p2d.rectangle([xx, yy, xx + wdt, yy + 2],
                      fill=(255, 214, 140, a))
    # waves: full-width scallops, three tones
    for yy, col in [(96, (150, 188, 226, 200)), (112, (120, 164, 210, 200)),
                    (126, (94, 142, 196, 200))]:
        for xx in range(0, 312, 26):
            p2d.arc([xx, yy - 7, xx + 26, yy + 7], 180, 360, fill=col,
                    width=2)
    # boat: dark hull + white sail
    p2d.polygon([(88, 92), (224, 92), (204, 112), (106, 112)],
                fill=(14, 18, 32, 255))
    p2d.line([(156, 92), (156, 34)], fill=(14, 18, 32, 255), width=3)
    p2d.polygon([(160, 38), (160, 88), (206, 88)], fill=(250, 250, 246, 255))
    # lifebuoy
    lx, ly = 268, 40
    p2d.ellipse([lx - 16, ly - 16, lx + 16, ly + 16], fill=(240, 110, 30, 255))
    p2d.ellipse([lx - 8, ly - 8, lx + 8, ly + 8], fill=(22, 48, 104, 255))
    for a in (45, 135, 225, 315):
        sx = lx + 12 * math.cos(math.radians(a))
        sy = ly + 12 * math.sin(math.radians(a))
        p2d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3],
                    fill=(255, 255, 255, 255))
    img.paste(p2.convert("RGB"), (cols[1][0], py0))

    # panel 3: US flag + podium + spotlight cone
    p3 = Image.new("RGB", (312, 134), (255, 255, 255))
    p3d = ImageDraw.Draw(p3)
    for i in range(13):
        y = i * 134 // 13
        col = (178, 34, 52) if i % 2 == 0 else (255, 255, 255)
        p3d.rectangle([0, y, 312, (i + 1) * 134 // 13], fill=col)
    p3d.rectangle([0, 0, 125, 72], fill=(30, 50, 110))
    for r in range(5):
        for c in range(6):
            sx = 10 + c * 20 + (10 if r % 2 else 0)
            sy = 8 + r * 13
            p3d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2],
                        fill=(255, 255, 255))
    p3 = p3.convert("RGBA")
    # spotlight cone from above
    cone = Image.new("RGBA", (312, 134), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon([(138, 0), (174, 0), (216, 134), (96, 134)],
               fill=(255, 240, 190, 44))
    cone = cone.filter(ImageFilter.GaussianBlur(8))
    p3.alpha_composite(cone)
    p3d = ImageDraw.Draw(p3)
    # podium + figure silhouette
    p3d.polygon([(108, 134), (204, 134), (188, 96), (124, 96)],
                fill=(16, 18, 30, 255))
    p3d.ellipse([140, 52, 172, 84], fill=(16, 18, 30, 255))
    p3d.polygon([(118, 134), (194, 134), (182, 84), (130, 84)],
                fill=(16, 18, 30, 255))
    # warm rim light on the figure's lit side
    p3d.arc([140, 52, 172, 84], 300, 60, fill=(255, 200, 110, 255), width=2)
    # microphone
    p3d.line([(178, 92), (196, 66)], fill=(16, 18, 30, 255), width=3)
    p3d.ellipse([192, 58, 202, 68], fill=(16, 18, 30, 255))
    img.paste(p3.convert("RGB"), (cols[2][0], py0))

    # dividers between panels
    for x in (346, 678):
        d.line([(x, 556), (x, 690)], fill=(190, 184, 172), width=1)

    # ---- headlines + subheads ----
    heads = [("UAE QUITS SUDAN", "PEACE GROUP"),
             ("BOAT TRAGEDY OFF", "MAURITANIA"),
             ("RUBIO WARNS OF", "WIDER WAR")]
    subs = ["Emirates quits the Quartet alliance mediating Sudan's war.",
            "Boat carrying about 300 capsizes; at least 224 feared dead.",
            "Warns Ukraine war risks spilling over with "
            "'unimaginable' dangers."]
    for (x0, x1), (h1, h2), sub in zip(cols, heads, subs):
        cx = (x0 + x1) // 2
        d.text((cx, 700), h1, font=font(SANS_B, 28), fill=DARK, anchor="mt")
        d.text((cx, 730), h2, font=font(SANS_B, 28), fill=DARK, anchor="mt")
        sf = font(SANS, 24)
        lines = wrap(d, sub, sf, 300)
        y = 766
        for ln in lines:
            d.text((cx, y), ln, font=sf, fill=(64, 64, 64), anchor="mt")
            y += 28
        if y > 872:
            raise SystemExit(f"subhead overflow in column {cx}: ends {y}")

    # ---- ALSO TODAY strip ----
    d.rectangle([28, 872, 996, 936], fill=(226, 232, 244))
    d.text((48, 882), "ALSO TODAY", font=font(SANS_B, 24), fill=RED,
           anchor="lt")
    f = fit(d, "Kim Jong Un's first state visit to China; "
            "Xi pledges 'unwavering' support.", SANS, 26, 948)
    d.text((48, 908), "Kim Jong Un's first state visit to China; "
           "Xi pledges 'unwavering' support.", font=f, fill=NAVY,
           anchor="lt")

    # ---- footer ----
    d.text((512, 950), "All events reported on 3 December 2026  ·  "
           "Sources: Reuters and wire reports",
           font=font(SANS, 20), fill=(110, 110, 110), anchor="mt")

    # ---- faint grain over the whole image (never artefacts) ----
    noise = Image.effect_noise((W, H), 9).convert("RGB")
    img = Image.blend(img, noise, 0.02)

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
