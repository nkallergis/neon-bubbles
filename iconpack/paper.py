"""The Paper Circles look: line symbols on discs of worn, printed paper."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S, OUT = 512, 192            # working size, exported size
R = S * .42                  # disc radius
PAPER = dict(black="0e1118", slate="2a3142", teal="0f6377", sand="b9a587", red="c42f1e", orange="d27e13", cream="eee2ca")
# colour in apps.json -> disc, symbol, edge
STYLE = dict(blue=("teal", "cream", "cream"), deep=("slate", "cream", "sand"),
             pink=("red", "cream", "cream"), purple=("sand", "black", "black"))

rgb = lambda c: np.array([int(PAPER[c][i:i+2], 16) for i in (0, 2, 4)], np.float32)
y, x = np.mgrid[0:S, 0:S]

def noise(blur, seed):
    """Even noise that wraps around at the edges, so that shifting it leaves no seam."""
    f = np.fft.fftfreq(S)
    a = np.random.default_rng(seed).normal(size=(S, S))
    a = np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * blur) ** 2 * (f[:, None] ** 2 + f[None] ** 2))).real
    return (a / a.std()).astype(np.float32)
GRAIN = noise(1.6, 1) * .035 + noise(45, 2) * .04

def paper(colour, shift=0):
    return (rgb(colour) * (1 + np.roll(GRAIN, shift * 37, (0, 1)))[..., None]).clip(0, 255)

def disc(cx, cy, r): return np.clip(r - np.hypot(x - cx + .5, y - cy + .5), 0, 1)

def paste(img, alpha, top, mask):
    """Puts [top] over the picture where [mask] is 1. Returns the new colours and opacity."""
    a = mask + alpha * (1 - mask)
    return (top * mask[..., None] + img * (alpha * (1 - mask))[..., None]) / np.maximum(a, 1e-4)[..., None], a

def finish(img, alpha):
    im = Image.fromarray(np.dstack([img, alpha * 255]).round().clip(0, 255).astype(np.uint8), "RGBA")
    return im.resize((OUT, OUT), 1).quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)

def compose(colour, symbol=None, shift=0):
    base, ink, edge = STYLE[colour]
    m = disc(S / 2, S / 2, R)
    # The shadow and the thin edge keep a disc visible on a wallpaper circle of the same colour.
    shadow = Image.fromarray((disc(S / 2, S / 2 + S * .012, R) * 150).astype(np.uint8)).filter(ImageFilter.GaussianBlur(S * .022))
    img, alpha = np.zeros((S, S, 3), np.float32), np.asarray(shadow, np.float32) / 255
    img, alpha = paste(img, alpha, paper(base, shift), m)
    img, alpha = paste(img, alpha, paper(edge, shift), m * (1 - disc(S / 2, S / 2, R - S * .012)) * .55)
    if symbol is not None: img, alpha = paste(img, alpha, paper(ink, shift), np.asarray(symbol, np.float32) / 255)
    return finish(img, alpha)

def pack_icon():
    m = disc(S / 2, S / 2, R); img, alpha = paper("black") , m
    for i, (c, cx, cy, r) in enumerate((("red", .74, .30, .20), ("sand", .47, .27, .15), ("teal", .60, .57, .25),
                                        ("red", .40, .73, .07), ("orange", .27, .55, .045))):
        img, _ = paste(img, m, paper(c, i), disc(cx * S, cy * S, r * S) * m)
    return finish(img, alpha)
