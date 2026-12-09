#!/usr/bin/env python3
"""Logotipdan (www/img/logo.jpg) Android ikonkalari, splash va Play Store grafikalarini yaratadi.
Ishga tushirish: python3 tools/make_assets.py   (kerak: Pillow, numpy)"""
import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / 'android/app/src/main/res'
STORE = ROOT / 'store'
BG = (5, 5, 5)
GOLD = (255, 208, 0)

src = Image.open(ROOT / 'www/img/logo.jpg').convert('RGB')
CX, CY, R = 189, 192, 188   # logo doirasining markazi va radiusi (o'lchab topilgan)
logo = src.crop((CX - R, CY - R, CX + R, CY + R))
mask = Image.new('L', (R * 8, R * 8), 0)
ImageDraw.Draw(mask).ellipse((0, 0, R * 8 - 1, R * 8 - 1), fill=255)
mask = mask.resize(logo.size, Image.LANCZOS)
logo_rgba = logo.convert('RGBA'); logo_rgba.putalpha(mask)

def circle(d):
    return logo_rgba.resize((d, d), Image.LANCZOS)

def on_canvas(w, h, d, bg=None, dy=0):
    c = Image.new('RGBA', (w, h), (bg + (255,)) if bg else (0, 0, 0, 0))
    l = circle(d); c.alpha_composite(l, ((w - d) // 2, (h - d) // 2 + dy)); return c

# --- launcher ikonkalari ---
legacy = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
for k, px in legacy.items():
    d = RES / f'mipmap-{k}'
    on_canvas(px, px, px).save(d / 'ic_launcher.png'); on_canvas(px, px, px).save(d / 'ic_launcher_round.png')
    fg = px * 108 // 48                                  # adaptive: 108dp
    on_canvas(fg, fg, int(fg * 0.62)).save(d / 'ic_launcher_foreground.png')   # xavfsiz zona ~66dp
(RES / 'values/ic_launcher_background.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#050505</color>\n</resources>\n')
for f in [RES / 'drawable/ic_launcher_background.xml', RES / 'drawable-v24/ic_launcher_foreground.xml']:
    if f.exists(): f.unlink()   # standart Capacitor shablonidagi ishlatilmaydigan vektorlar
if (RES / 'drawable-v24').exists() and not any((RES / 'drawable-v24').iterdir()): (RES / 'drawable-v24').rmdir()

# --- splash (qora fon + markazda logotip) ---
def splash(path):
    im = Image.open(path); w, h = im.size
    on_canvas(w, h, int(min(w, h) * 0.42), BG).convert('RGB').save(path)
for p in RES.glob('drawable*/splash.png'): splash(p)

# --- Play Store: 512x512 ikonka va 1024x500 feature graphic ---
STORE.mkdir(exist_ok=True)
on_canvas(512, 512, 512, BG).convert('RGB').save(STORE / 'icon-512.png')

def font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
W, H = 1024, 500
g = Image.new('RGB', (W, H), BG)
glow = Image.new('RGB', (W, H), BG); ImageDraw.Draw(glow).ellipse((-150, -120, 620, 620), fill=(70, 46, 0))
g = Image.blend(g, glow.filter(ImageFilter.GaussianBlur(120)), 1.0)
g = g.convert('RGBA'); g.alpha_composite(circle(380), (60, 60))
d = ImageDraw.Draw(g)
d.text((470, 150), 'QORAQOSH', font=font(MONT, 84, 'ExtraBold'), fill=GOLD)
d.text((470, 238), 'BURGER', font=font(MONT, 84, 'ExtraBold'), fill=(245, 245, 247))
d.text((472, 350), 'Eng mazali burgerlar faqat bizda!', font=font(INTER, 30), fill=(142, 142, 152))
g.convert('RGB').save(STORE / 'feature-graphic-1024x500.png')
print('tayyor: ikonkalar, splash, store/icon-512.png, store/feature-graphic-1024x500.png')
