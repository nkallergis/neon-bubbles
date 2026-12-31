"""Draws the icons listed in apps.json, in the current theme, into build/res/drawable-nodpi, plus a preview sheet."""
import io, json, re, sys
from multiprocessing import Pool
from pathlib import Path
import cairosvg, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import paper
from themes import NAME, THEME

HERE = Path(__file__).parent
S, OUT = 512, 192            # working size, exported size
R = 9.8                      # ring radius on a 24-unit grid
HUES = dict(blue=("00a8ff", "19d3ff"), deep=("2b4bff", "00a8ff"),
            pink=("ff1fb4", "ff3d9a"), purple=("9a2bff", "ff10d8"))
PARTNER = dict(blue="pink", deep="purple", pink="blue", purple="deep")   # ring -> symbol

def slug(i): return "ic_" + re.sub(r"[^a-z0-9]", "_", i)
def rgb(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255

def mask(body, w):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{S}" height="{S}">'
           f'<g fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
    return Image.open(io.BytesIO(cairosvg.svg2png(svg.encode()))).getchannel("A")

def symbol(name, scale=.5):
    body = re.search(r"<svg[^>]*>(.*)</svg>", (HERE / f"symbols/{name}.svg").read_text(), re.S)[1]
    return mask(f'<g transform="translate(12 12) scale({scale}) translate(-12 -12)">{body}</g>', 1.2)

def neon(m, hue):
    a, b = map(rgb, HUES[hue])
    y, x = np.mgrid[0:S, 0:S] / S
    t = np.clip(x * .7 + y * .7 - .2, 0, 1)[..., None]
    col = a * (1 - t) + b * t
    f = lambda s: np.asarray(m.filter(ImageFilter.GaussianBlur(s)), np.float32)[..., None] / 255
    return f(1) * (col * .55 + .45) + (f(9) * .85 + f(24) * .75) * col

def compose(light):
    y, x = np.mgrid[0:S, 0:S]
    d = np.hypot(x - S / 2, y - S / 2) / (S * R / 24)
    base = np.clip((1 - d) * 60, 0, 1) * .78            # dark disc behind the symbol
    light = 1 - np.exp(-1.5 * light)
    a = light.max(-1); alpha = a + base * (1 - a)
    px = np.dstack([light / np.maximum(alpha, 1e-4)[..., None], alpha])
    return Image.fromarray((np.clip(px, 0, 1) * 255).round().astype(np.uint8), "RGBA").resize((OUT, OUT), 1)

def ring(hue): return neon(mask(f'<circle cx="12" cy="12" r="{R}"/>', .5), hue)
def job(app):
    if NAME == "paper-circles":
        im = paper.compose(app["color"], symbol(app["symbol"], .54), len(app["name"]) + ord(app["symbol"][0]))
    else:
        im = compose(ring(app["color"]) + neon(symbol(app["symbol"]), PARTNER[app["color"]]))
    im.save(HERE / f'build/res/drawable-nodpi/{slug(app["symbol"])}.png', optimize=True)

def extras(d):
    for i, h in enumerate(HUES): (paper.compose(h, shift=i) if NAME == "paper-circles" else compose(ring(h))).save(d / f"iconback_{i}.png", optimize=True)
    y, x = np.mgrid[0:OUT, 0:OUT]                          # opaque = cut away from un-themed icons
    m = np.clip((np.hypot(x - 95.5, y - 95.5) - OUT * .31), 0, 1) * 255
    Image.fromarray(np.dstack([np.zeros((OUT, OUT, 3)), m]).astype(np.uint8), "RGBA").save(d / "iconmask.png")
    if NAME == "paper-circles": return paper.pack_icon().save(d / "pack_icon.png")
    b = lambda x, y, r, h: neon(mask(f'<circle cx="{x}" cy="{y}" r="{r}"/>', .8), h)
    compose(ring("blue") + b(9.2, 13.6, 3.6, "blue") + b(15.4, 9.6, 2.6, "pink") + b(15.6, 15.8, 1.3, "purple")).save(d / "pack_icon.png")

def main():
    apps = json.loads((HERE / "apps.json").read_text())
    d = HERE / "build/res/drawable-nodpi"; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.png"): f.unlink()
    with Pool() as p: p.map(job, apps)
    extras(d)
    cols = 12; c = 150; rows = -(-len(apps) // cols)
    sh = Image.new("RGB", (cols * c + 40, rows * c + 40), "#" + THEME["background"])
    for k, a in enumerate(apps):
        im = Image.open(d / f'{slug(a["symbol"])}.png').convert("RGBA").resize((136, 136), 1)
        sh.paste(im, (27 + k % cols * c, 27 + k // cols * c), im)
    (HERE.parent / "preview").mkdir(exist_ok=True)
    sh.save(HERE.parent / "preview" / THEME["preview"])
    print(len(apps), "icons")
if __name__ == "__main__": main()
