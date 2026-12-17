"""Usage: python3 design/brand/make-icons.py [source.png]

New app icon (full Earth inside the cabin window) into every place the old 3D-window icon was used.
Each target keeps its current pixel size and colour mode. Small line-mark files (16/32 favicons, monochrome, notification,
badge, logo marks) are not touched.

Shapes:
  full      the square capture as is (iOS, stores and web install icons; the platform rounds the corners itself)
  maskable  web install icon that Android crops to its own shape: window scaled so the nameplate and Earth sit inside
            the central 80% circle (the maskable safe zone), the edge continued outward
  adaptive  Android adaptive-icon layer (108 units, only the central 72 are shown): the square capture fills the
            central two thirds, so what shows matches the full icon; the hidden rim is the edge continued outward
  rounded   rounded square with transparent corners (corner radius 22.5% of the width), optionally inset on a
            transparent canvas for splash screens
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# source: design/brand/icon-1024.png, or the 2048x2048 capture it was reduced from (kept outside the repo)
SRC = Image.open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'design/brand/icon-1024.png')).convert('RGB')
assert SRC.size[0] == SRC.size[1] >= 1024, SRC.size


def full(n):
    return SRC.resize((n, n), Image.LANCZOS)


def extended(n, scale):
    """square capture at `scale` of the canvas, the rim around it mirrored from the capture's own edge and blurred"""
    k = round(n * scale)
    k += (n - k) % 2
    inner = SRC.resize((k, k), Image.LANCZOS)
    pad = (n - k) // 2
    a = np.asarray(inner)
    bg = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='reflect')
    bg = Image.fromarray(bg).filter(ImageFilter.GaussianBlur(n * .02))
    # the rim falls off slightly toward the outside, so the eye stays on the window
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.maximum(np.abs(xx - n / 2), np.abs(yy - n / 2)) / (n / 2)
    shade = 1 - .28 * np.clip((d - scale) / (1 - scale), 0, 1) ** 1.4
    bg = Image.fromarray((np.asarray(bg, dtype=np.float32) * shade[..., None]).clip(0, 255).astype(np.uint8))
    # soft seam: the capture's outer band blends into the continued rim
    f = max(2, round(n * .018))
    m = Image.new('L', (k, k), 0)
    ImageDraw.Draw(m).rectangle((f, f, k - 1 - f, k - 1 - f), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(f / 2))
    bg.paste(inner, (pad, pad), m)
    return bg


def rounded(n, frac=1.0):
    k = round(n * frac)
    k += (n - k) % 2
    icon = full(k).convert('RGBA')
    ss = 4
    m = Image.new('L', (k * ss, k * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, k * ss - 1, k * ss - 1), radius=round(.225 * k * ss), fill=255)
    icon.putalpha(m.resize((k, k), Image.LANCZOS))
    out = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    out.alpha_composite(icon, ((n - k) // 2, (n - k) // 2))
    return out


def save(rel, img):
    p = os.path.join(REPO, rel)
    old = Image.open(p)
    size, mode = old.size, old.mode
    assert img.size == size, (rel, img.size, size)
    if mode == 'RGB':
        img = img.convert('RGB')
    elif mode == 'RGBA':
        img = img.convert('RGBA')
    else:
        raise SystemExit(f'{rel}: unexpected mode {mode}')
    img.save(p, optimize=True)
    print(f'{rel:<88} {size[0]}x{size[1]} {mode}')


def cur(rel):
    return Image.open(os.path.join(REPO, rel)).size[0]


FULL = ['frontend/public/apple-touch-icon.png', 'frontend/public/android-chrome-192x192.png',
        'frontend/public/android-chrome-512x512.png', 'frontend/public/mstile-150x150.png',
        'frontend/public/icons/icon-96.png', 'frontend/public/icons/icon-192.png', 'frontend/public/icons/icon-512.png',
        'frontend/public/toss-logo.png', 'mobile/assets/icon.png',
        'ios/WeWantPeace/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png',
        'docs/store-assets/2026-12/play-icon-512.png', 'docs/store-assets/2026-12/appstore-icon-1024.png',
        'design/brand/icon-1024.png', 'design/brand/android-chrome-192x192.png', 'design/brand/android-chrome-512x512.png',
        'design/brand/apple-touch-icon.png', 'design/brand/mstile-150x150.png']
MASKABLE = ['frontend/public/icons/icon-maskable-192.png', 'frontend/public/icons/icon-maskable-512.png',
            'design/brand/icon-maskable-512.png']
TWA = 'android-twa-legacy/app/src/main/res/'
DENS = ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']
ADAPTIVE = ['mobile/assets/adaptive-icon.png', 'mobile/assets/android-icon-foreground.png'] + \
           [f'{TWA}mipmap-{d}/ic_maskable.png' for d in DENS]
ROUNDED = [f'{TWA}mipmap-{d}/ic_launcher.png' for d in DENS]
SPLASH = [('mobile/assets/splash-icon.png', .625)] + [(f'{TWA}drawable-{d}/splash.png', .619) for d in DENS]

for r in FULL:
    save(r, full(cur(r)))
for r in MASKABLE:
    save(r, extended(cur(r), .86))
for r in ADAPTIVE:
    save(r, extended(cur(r), 2 / 3))
for r in ROUNDED:
    save(r, rounded(cur(r)))
for r, f in SPLASH:
    save(r, rounded(cur(r), f))
