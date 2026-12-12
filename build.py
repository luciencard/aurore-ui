"""Aurore UI - draws every texture of the pack from scratch, then zips it.
Run: python build.py   ->  dist/aurore-ui-<version>.zip
"""
import json, math, os, random, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

VERSION = "1.0.0"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "pack")
GUI = os.path.join(OUT, "assets", "minecraft", "textures", "gui")
W = os.path.join(GUI, "sprites", "widget")

# palette
INK = (6, 9, 20)            # darkest outline
NAVY = (20, 28, 54)
NAVY2 = (14, 20, 40)
EDGE = (46, 60, 104)        # soft inner edge
TEAL = (64, 224, 186)
TEAL_HI = (150, 255, 226)
VIOLET = (160, 110, 255)
GREY = (40, 44, 58)
GREY2 = (30, 33, 44)


def save(img, path, mcmeta=None):
    full = os.path.join(GUI, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    img.save(full)
    if mcmeta:
        with open(full + ".mcmeta", "w", newline="\n") as f:
            json.dump(mcmeta, f, indent=2)


def nine(w, h, border, stretch=False):
    s = {"type": "nine_slice", "width": w, "height": h, "border": border}
    if stretch:
        s["stretch_inner"] = True
    return {"gui": {"scaling": s}}


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def rounded_box(w, h, outline, top, bottom, inner=None, accent=None, accent_rows=1, radius=1, alpha=255, open_bottom=False):
    """Button-like box: 1px outline with cut corners, vertical gradient fill, light top edge, optional bottom accent line."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        c = lerp(top, bottom, y / max(1, h - 1))
        for x in range(w):
            px[x, y] = c + (alpha,)
    for x in range(w):
        px[x, 0] = outline + (255,)
        if not open_bottom:
            px[x, h - 1] = outline + (255,)
    for y in range(h):
        px[0, y] = outline + (255,)
        px[w - 1, y] = outline + (255,)
    if inner:
        for x in range(1, w - 1):
            px[x, 1] = inner + (255,)
        for y in range(1, h - (1 if open_bottom else 2)):
            px[1, y] = lerp(inner, bottom, 0.5) + (255,)
            px[w - 2, y] = lerp(inner, bottom, 0.5) + (255,)
    if accent and not open_bottom:
        for r in range(accent_rows):
            for x in range(1, w - 1):
                px[x, h - 2 - r] = accent + (255,)
    # cut corners
    corners = [(0, 0), (w - 1, 0)] + ([] if open_bottom else [(0, h - 1), (w - 1, h - 1)])
    for (x, y) in corners:
        px[x, y] = (0, 0, 0, 0)
    return im


def widgets():
    # buttons 200x20, border 3
    save(rounded_box(200, 20, INK, (30, 41, 78), (17, 24, 47), inner=(52, 68, 120), accent=(42, 150, 140)),
         "sprites/widget/button.png", nine(200, 20, 3))
    save(rounded_box(200, 20, TEAL, (40, 60, 104), (22, 34, 66), inner=(90, 130, 190), accent=TEAL_HI),
         "sprites/widget/button_highlighted.png", nine(200, 20, 3))
    save(rounded_box(200, 20, (16, 18, 26), GREY, GREY2, inner=(52, 56, 70)),
         "sprites/widget/button_disabled.png", nine(200, 20, 3))
    # realms buttons share the look
    for n in ["realms_button", "realms_button_highlighted", "realms_button_disabled"]:
        src = n.replace("realms_", "")
        shutil.copy(os.path.join(W, src + ".png"), os.path.join(W, n + ".png"))
        shutil.copy(os.path.join(W, src + ".png.mcmeta"), os.path.join(W, n + ".png.mcmeta"))

    # slider track 200x20 border 1
    def track(edge):
        im = rounded_box(200, 20, edge, (9, 13, 28), (13, 19, 38))
        d = ImageDraw.Draw(im)
        d.line([(4, 10), (195, 10)], fill=(36, 48, 86, 255))
        return im
    save(track((44, 58, 100)), "sprites/widget/slider.png", nine(200, 20, 1))
    save(track(TEAL), "sprites/widget/slider_highlighted.png", nine(200, 20, 1))

    # slider handle 8x20
    def handle(c1, c2, out):
        return rounded_box(8, 20, out, c1, c2, inner=lerp(c1, (255, 255, 255), 0.35))
    border = {"left": 2, "top": 2, "right": 2, "bottom": 3}
    save(handle(TEAL, (34, 150, 140), INK), "sprites/widget/slider_handle.png", nine(8, 20, border))
    save(handle(TEAL_HI, TEAL, (230, 255, 248)), "sprites/widget/slider_handle_highlighted.png", nine(8, 20, border))

    # text fields 200x20 border 1
    save(rounded_box(200, 20, (50, 64, 110), (7, 10, 22), (10, 14, 30)), "sprites/widget/text_field.png", nine(200, 20, 1))
    save(rounded_box(200, 20, TEAL, (8, 12, 26), (12, 17, 34)), "sprites/widget/text_field_highlighted.png", nine(200, 20, 1))

    # scroll bar 6x32
    save(rounded_box(6, 32, INK, TEAL, (36, 160, 150), inner=TEAL_HI), "sprites/widget/scroller.png", nine(6, 32, 1))
    save(rounded_box(6, 32, (10, 14, 28), (14, 20, 38), (14, 20, 38), alpha=200), "sprites/widget/scroller_background.png", nine(6, 32, 1))

    # tabs 130x24, open at the bottom
    tb = {"left": 2, "top": 2, "right": 2, "bottom": 0}
    def tab(out, top, bottom, inner, line=None):
        im = rounded_box(130, 24, out, top, bottom, inner=inner, open_bottom=True)
        if line:
            d = ImageDraw.Draw(im)
            d.line([(2, 1), (127, 1)], fill=line + (255,))
            d.line([(2, 2), (127, 2)], fill=lerp(line, top, 0.5) + (255,))
        return im
    save(tab(INK, (22, 30, 58), (14, 20, 40), (40, 52, 92)), "sprites/widget/tab.png", nine(130, 24, tb))
    save(tab(TEAL, (30, 44, 80), (18, 26, 52), (70, 100, 160)), "sprites/widget/tab_highlighted.png", nine(130, 24, tb))
    save(tab(INK, (34, 46, 88), (20, 28, 56), (60, 80, 140), line=TEAL), "sprites/widget/tab_selected.png", nine(130, 24, tb))
    save(tab(TEAL, (42, 58, 104), (24, 34, 66), (90, 130, 190), line=TEAL_HI), "sprites/widget/tab_selected_highlighted.png", nine(130, 24, tb))

    # checkboxes 20x20
    def checkbox(out, checked):
        im = rounded_box(20, 20, out, (12, 17, 34), (18, 25, 48), inner=(40, 52, 92))
        if checked:
            d = ImageDraw.Draw(im)
            pts = [(5, 10), (8, 13), (14, 6)]
            d.line(pts, fill=TEAL + (255,), width=2)
        return im
    save(checkbox(INK, False), "sprites/widget/checkbox.png")
    save(checkbox(TEAL, False), "sprites/widget/checkbox_highlighted.png")
    save(checkbox(INK, True), "sprites/widget/checkbox_selected.png")
    save(checkbox(TEAL, True), "sprites/widget/checkbox_selected_highlighted.png")

    # small close button 14x14
    def cross(out, col):
        im = rounded_box(14, 14, out, (30, 41, 78), (17, 24, 47), inner=(52, 68, 120))
        d = ImageDraw.Draw(im)
        d.line([(4, 4), (9, 9)], fill=col + (255,)); d.line([(4, 9), (9, 4)], fill=col + (255,))
        return im
    save(cross(INK, (220, 230, 255)), "sprites/widget/cross_button.png")
    save(cross(TEAL, TEAL_HI), "sprites/widget/cross_button_highlighted.png")

    # slot frame (bundle / small slots) 18x18
    save(rounded_box(18, 18, (44, 58, 100), (10, 14, 30), (14, 20, 38)), "sprites/widget/slot_frame.png")


def noise_tile(size, base, amp, alpha, seed):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (size, size))
    px = im.load()
    for y in range(size):
        for x in range(size):
            n = rnd.uniform(-amp, amp)
            px[x, y] = tuple(max(0, min(255, int(c + n))) for c in base) + (alpha,)
    return im


def menus():
    save(noise_tile(16, (16, 22, 44), 3, 150, 1), "menu_background.png")
    save(noise_tile(16, (9, 13, 28), 2, 175, 2), "menu_list_background.png")
    save(noise_tile(16, (16, 22, 44), 3, 110, 3), "inworld_menu_background.png")
    save(noise_tile(16, (9, 13, 28), 2, 140, 4), "inworld_menu_list_background.png")
    save(noise_tile(16, (14, 20, 40), 2, 200, 5), "tab_header_background.png")

    def sep(top_line):
        im = Image.new("RGBA", (32, 2))
        for x in range(32):
            t = 0.5 + 0.5 * math.sin(x / 32 * 2 * math.pi)
            c = lerp(TEAL, VIOLET, t)
            im.putpixel((x, 0 if top_line else 1), c + (230,))
            im.putpixel((x, 1 if top_line else 0), (4, 6, 14, 200))
        return im
    for pre in ["", "inworld_"]:
        save(sep(False), pre + "header_separator.png")
        save(sep(True), pre + "footer_separator.png")

    # tooltip: dark glass + aurora frame
    bg = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([3, 3, 96, 96], radius=3, fill=(8, 12, 26, 236))
    save(bg, "sprites/tooltip/background.png", nine(100, 100, 9))
    fr = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    fp = fr.load()
    for y in range(100):
        for x in range(100):
            on_edge = (x in (4, 95) and 5 <= y <= 94) or (y in (4, 95) and 5 <= x <= 94)
            if on_edge:
                t = y / 99
                fp[x, y] = lerp(TEAL, VIOLET, t) + (255,)
    save(fr, "sprites/tooltip/frame.png", nine(100, 100, 10, stretch=True))

    # popup / toast style background 236x34
    pop = rounded_box(236, 34, INK, (24, 33, 64), (14, 20, 40), inner=(46, 60, 104), accent=TEAL)
    save(pop, "sprites/popup/background.png", nine(236, 34, 4))


def panorama():
    """Night cube map: starry sky, aurora bands over the north, dark blocky hills."""
    S = 1024
    rnd = np.random.default_rng(7)
    stars_dir = rnd.normal(size=(2600, 3))
    stars_dir /= np.linalg.norm(stars_dir, axis=1, keepdims=True)
    stars_dir = stars_dir[stars_dir[:, 1] > 0.02]
    stars_b = rnd.uniform(0.35, 1.0, len(stars_dir))
    # face directions (Minecraft order: 0 front(-z?) 1 right 2 back 3 left 4 up 5 down)
    def face_dirs(i):
        a = (np.arange(S) + 0.5) / S * 2 - 1
        u, v = np.meshgrid(a, -a)
        one = np.ones_like(u)
        if i == 0: d = np.stack([u, v, -one], -1)
        elif i == 1: d = np.stack([one, v, u], -1)
        elif i == 2: d = np.stack([-u, v, one], -1)
        elif i == 3: d = np.stack([-one, v, -u], -1)
        elif i == 4: d = np.stack([u, one, -v], -1)
        else: d = np.stack([u, -one, v], -1)
        return d / np.linalg.norm(d, axis=-1, keepdims=True)
    for i in range(6):
        d = face_dirs(i)
        x, y, z = d[..., 0], d[..., 1], d[..., 2]
        elev = np.arcsin(np.clip(y, -1, 1))
        az = np.arctan2(x, -z)
        h = np.clip(y, 0, 1)
        zen = np.array([0.012, 0.02, 0.06]); hor = np.array([0.06, 0.09, 0.2])
        col = zen + (hor - zen) * ((1 - h) ** 3)[..., None]
        # aurora: curtains around azimuth 0 (front), between 8 and 45 degrees high
        for k, (c, ph, base) in enumerate([((0.15, 1.0, 0.65), 0.0, 0.22), ((0.35, 0.65, 1.0), 1.7, 0.30), ((0.65, 0.4, 1.0), 3.1, 0.38)]):
            band_c = base + 0.07 * np.sin(az * 3 + ph) + 0.04 * np.sin(az * 7.3 + ph * 2)
            dist = (elev - band_c)
            curtain = np.exp(-np.maximum(dist, 0) / 0.12) * np.exp(-np.maximum(-dist, 0) / 0.025)
            rays = 0.6 + 0.4 * np.sin(az * 60 + np.sin(az * 9 + ph) * 4) ** 2
            focus = np.exp(-(np.angle(np.exp(1j * az)) ** 2) / 1.6)
            col = col + np.array(c)[None, None, :] * (curtain * rays * focus * (0.55 - 0.1 * k))[..., None] * (y > -0.05)[..., None]
        # ground and hills
        hill = 0.06 + 0.035 * np.round(np.sin(az * 5.0) * 2 + np.sin(az * 13.0 + 1) * 1.2) / 2
        ground = elev < hill
        col = np.where(ground[..., None], np.array([0.003, 0.006, 0.01]) + np.array([0.004, 0.02, 0.014]) * (elev > hill - 0.012)[..., None], col)
        img = np.clip(col, 0, 1)
        img = (img ** (1 / 2.2) * 255).astype(np.uint8)
        im = Image.fromarray(img, "RGB")
        # stars
        px = im.load()
        for sd, b in zip(stars_dir, stars_b):
            ax = np.argmax(np.abs(sd))
            # project star into this face
            dd = sd
            fx = None
            if i == 0 and dd[2] < 0 and ax == 2: fx, fy = dd[0] / -dd[2], dd[1] / -dd[2]
            elif i == 1 and dd[0] > 0 and ax == 0: fx, fy = dd[2] / dd[0], dd[1] / dd[0]
            elif i == 2 and dd[2] > 0 and ax == 2: fx, fy = -dd[0] / dd[2], dd[1] / dd[2]
            elif i == 3 and dd[0] < 0 and ax == 0: fx, fy = -dd[2] / -dd[0], dd[1] / -dd[0]
            elif i == 4 and dd[1] > 0 and ax == 1: fx, fy = dd[0] / dd[1], -dd[2] / dd[1]
            if fx is None: continue
            sx, sy = int((fx + 1) / 2 * S), int((1 - fy) / 2 * S)
            el = math.asin(dd[1])
            if el < 0.12: continue
            v = int(150 + 105 * b)
            for ox in range(2):
                for oy in range(2):
                    if 0 <= sx + ox < S and 0 <= sy + oy < S:
                        px[sx + ox, sy + oy] = (v, v, min(255, v + 15))
        save(im, f"title/background/panorama_{i}.png")
    ov = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    save(ov, "title/background/panorama_overlay.png")


# ---- inventories and hotbar: the vanilla layout is read from the game jar and recolored ----
VANILLA_JAR = os.environ.get("MC_JAR", os.path.expanduser("~/.gradle/caches/fabric-loom/26.4/minecraft-client.jar"))
PANEL = [(0, (12, 16, 34)), (55, (22, 30, 58)), (85, (62, 74, 112)), (139, (40, 52, 90)), (198, (150, 163, 198)), (255, (210, 220, 245))]
HUD = [(0, (8, 10, 22)), (93, (40, 52, 92)), (126, (64, 84, 136)), (147, (90, 110, 160)), (255, (200, 215, 245))]
GLOW = [(0, (6, 20, 22)), (95, (30, 120, 110)), (161, TEAL), (213, TEAL_HI), (255, (230, 255, 250))]


def ramp(anchors, v):
    for (a, ca), (b, cb) in zip(anchors, anchors[1:]):
        if v <= b:
            return lerp(ca, cb, (v - a) / max(1, b - a))
    return anchors[-1][1]


def recolor(im, anchors, grey_only=True, tint_dark=None):
    im = im.convert("RGBA")
    lut = [ramp(anchors, v) for v in range(256)]
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if grey_only and max(r, g, b) - min(r, g, b) > 14:
                if tint_dark and max(r, g, b) < 60:      # dark see-through backgrounds (hotbar)
                    px[x, y] = tint_dark + (a,)
                continue
            px[x, y] = lut[(r + g + b) // 3] + (a,)
    return im


def inventories():
    z = zipfile.ZipFile(VANILLA_JAR)
    base = "assets/minecraft/textures/gui/"
    for n in z.namelist():
        if not n.endswith(".png") or not n.startswith(base):
            continue
        rel = n[len(base):]
        if rel.startswith(("container/", "sprites/container/", "sprites/recipe_book/")) or rel in ("recipe_book.png",):
            im = recolor(Image.open(z.open(n)), PANEL)
        elif rel in ("sprites/hud/hotbar.png", "sprites/hud/hotbar_offhand_left.png", "sprites/hud/hotbar_offhand_right.png"):
            im = recolor(Image.open(z.open(n)), HUD, tint_dark=(12, 18, 38))
        elif rel == "sprites/hud/hotbar_selection.png":
            im = recolor(Image.open(z.open(n)), GLOW, grey_only=False)
        else:
            continue
        meta = n + ".mcmeta"
        save(im, rel, json.loads(z.read(meta)) if meta in z.namelist() else None)


def pack_meta():
    meta = {"pack": {"description": "§bAurore UI §7- night-blue menus and buttons",
                     "pack_format": 104, "supported_formats": [32, 104], "min_format": 32, "max_format": 104}}
    with open(os.path.join(OUT, "pack.mcmeta"), "w", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    shutil.copy(os.path.join(ROOT, "docs", "icon.png"), os.path.join(OUT, "pack.png"))


def build_zip():
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", f"aurore-ui-{VERSION}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(OUT):
            for f in fs:
                p = os.path.join(r, f)
                z.write(p, os.path.relpath(p, OUT).replace(os.sep, "/"))
        z.write(os.path.join(ROOT, "LICENSE"), "LICENSE.txt")
    return out


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(W, exist_ok=True)
    widgets(); menus(); inventories(); panorama(); pack_meta()
    print(build_zip())
