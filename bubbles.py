"""Renders a neon bubble picture from a layout file.

  python3 bubbles.py wallpaper/layout.json wallpaper/neon-bubbles-wallpaper.png
  python3 bubbles.py keyboard/layout.json  keyboard/neon-bubbles-swiftkey.png --tube .5 --bloom .2 .07

Each bubble is [x, y, radius, colour top-left, colour bottom-right, brightness].
"""
import argparse, json
import numpy as np
from PIL import Image

COLOURS = dict(blue0="0a6cff", blue1="00a8ff", blue2="19d3ff", blue3="2b4bff",
               pink0="ff1fb4", pink1="ff3d9a", pink2="d61fff", pink3="9a2bff", pink4="ff10d8")
linear = lambda h: (np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255) ** 2.2

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def blur(a, s):
    h, w = a.shape; p = 200
    f = np.fft.rfft2(np.pad(a, p, mode="edge"))
    fy, fx = np.fft.fftfreq(h + 2*p)[:, None], np.fft.rfftfreq(w + 2*p)[None]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * s) ** 2 * (fx*fx + fy*fy)), (h + 2*p, w + 2*p))[p:-p, p:-p]

def bubble(img, cx, cy, R, c, c2, k, tube, crescent):
    H, W, _ = img.shape; m = R * 2.3 + 40
    x0, x1 = int(max(0, cx-m)), int(min(W, cx+m)); y0, y1 = int(max(0, cy-m)), int(min(H, cy+m))
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = (x - cx) / R, (y - cy) / R; d = np.hypot(dx, dy)
    mix = np.clip(.5 + .35 * (dx + dy), 0, 1)[..., None]; col = c * (1 - mix) + c2 * mix
    px = np.abs(d - 1) * R; fade = np.clip((2.2 - d) / 1.2, 0, 1); inside = 1 - smooth(1 - 1.2/R, 1 + 1.2/R, d)
    # neon tube: an even ring with a glow on both sides
    t = max(1.6, R * .028); core = np.exp(-(px / t) ** 2)
    glow = np.exp(-px / (t * 3.2)) * .55 + np.exp(-px / (R * .22 + 5)) * .16 * fade
    ring = glow[..., None] * col + core[..., None] * (col * .7 + .42)
    # crescent: a thin rim lit from the top left
    a = (dx * -.6 + dy * -.8) / np.maximum(d, .05)
    w1 = smooth(-.35, .95, a); w = w1 + smooth(.55, 1, -a) * .45; dc = np.minimum(d, 1)
    rim = (dc ** 14 * .9 + dc ** 5 * .18) * inside * w
    line = np.exp(-(px / max(1.4, R * .014)) ** 2) * (w * .95 + .05)
    halo = np.exp(-np.maximum(d - 1, 0) * 6) * (1 - inside) * .12 * w * fade
    cres = (rim + line + halo)[..., None] * col + (line * w1 ** 3 * .35)[..., None]
    img[y0:y1, x0:x1] += (ring * tube + cres * crescent) * k

def render(layout, tube, crescent, bloom):
    W, H = layout["size"]
    img = np.zeros((H, W, 3), np.float32) + linear("030208") * .6
    for x, y, R, a, b, k in layout["bubbles"]:
        bubble(img, x, y, R, linear(COLOURS[a]), linear(COLOURS[b]), k, tube, crescent)
    img = img + sum(g * np.stack([blur(img[..., i], s) for i in range(3)], -1) for g, s in zip(bloom, (14, 50)))
    out = np.clip(1 - np.exp(-np.maximum(img, 0) * 1.6), 0, 1) ** (1 / 2.2) * 255
    out += np.random.default_rng(0).uniform(-.6, .6, (H, W, 1))      # dither, avoids banding
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("layout"); p.add_argument("output")
    p.add_argument("--tube", type=float, default=.5, help="neon glow strength")
    p.add_argument("--crescent", type=float, default=.7, help="one-sided rim strength")
    p.add_argument("--bloom", type=float, nargs=2, default=(.22, .08), help="soft and wide glow")
    a = p.parse_args(); render(json.load(open(a.layout)), a.tube, a.crescent, a.bloom).save(a.output)
