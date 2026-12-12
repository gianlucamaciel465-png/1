# R3 «Ruleta Costa Azzurra»: tarjetas 1080x1920 (RGB float) para la ruleta de la referencia Dd1S7zouDPK.
# Paleta del álbum (comun_album.py / costa.py) + celeste medido en la cursiva de la blanca real.
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
IN = '/tmp/w/r3/in'
IN4 = '/tmp/w/r3/in_v04'   # v04: packshots de estudio desde las fotos reales (Higgsfield gpt_image_2_6) y cuadros 4K reales de IMG_7857
FT = '/tmp/w/fonts'
NOCHE, NOCHE2 = (12, 22, 34), (17, 31, 48)
AZUL = (18, 58, 150)
CREMA = (242, 236, 224)
CREMA_L = (246, 242, 234)          # fondo de producto: un punto más claro que la crema (lum > 0,85)
BLANCO_ROTO = (250, 250, 247)
CEL_PREN = (184, 201, 220)         # cursiva «Founders Privée» de la blanca real
CEL_WEB = (222, 231, 238)

def garamond(size, wght=500, italic=False):
    f = ImageFont.truetype(f'{FT}/EBGaramond{"-Italic" if italic else ""}[wght].ttf', size)
    f.set_variation_by_axes([wght]); return f

def inter(size, wght=600):
    f = ImageFont.truetype(f'{FT}/InterTight[wght].ttf', size); f.set_variation_by_axes([wght]); return f

def spaced(d, xy_center, text, font, fill, track, anchor_y='m'):
    ws = [d.textlength(c, font=font) for c in text]
    tw = sum(ws) + track * (len(text) - 1)
    x = xy_center[0] - tw / 2
    for c, wc in zip(text, ws):
        d.text((x, xy_center[1]), c, font=font, fill=fill, anchor='l' + anchor_y); x += wc + track
    return tw

def solid(col):
    return Image.new('RGB', (W, H), col)

def cover(path, cx=0.5, cy=0.5, zoom=1.0):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0 = int((im.width - W) * cx); y0 = int((im.height - H) * cy)
    return im.crop((x0, y0, x0 + W, y0 + H))

def gradient(top, bot, glow=None):
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    a = np.repeat(a, W, 1)
    if glow is not None:  # brillo suave arriba a la izquierda (tela/estudio)
        yy, xx = np.mgrid[0:H, 0:W]
        g = np.exp(-(((xx - glow[0]) / glow[2]) ** 2 + ((yy - glow[1]) / glow[3]) ** 2))[..., None]
        a = a * (1 - g * glow[5]) + np.array(glow[4], np.float32) * g * glow[5]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def paste_cut(bg, path, width, top, cx=540, shadow=True):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im.split()[3]).astype(np.float32)
    im.putalpha(Image.fromarray(np.clip((a - 55) / 200 * 255, 0, 255).astype(np.uint8)))  # sin halo de recorte
    s = width / im.width
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int(cx - im.width / 2)
    if shadow:  # sombra de contacto suave, hacia abajo
        a = im.split()[3].filter(ImageFilter.GaussianBlur(28))
        sh = Image.new('RGBA', im.size, (40, 34, 26, 0)); sh.putalpha(a.point(lambda v: int(v * 0.22)))
        bg.paste(sh, (x + 10, top + 26), sh)
    bg.paste(im, (x, top), im)
    return bg

def mark(img, col, shadow=False):
    """Marca chica fija al centro, como la de la referencia: ROCCÉ espaciada en Garamond."""
    d = ImageDraw.Draw(img)
    f = garamond(30, 560)
    if shadow:
        sh = Image.new('L', img.size, 0); ds = ImageDraw.Draw(sh)
        spaced(ds, (W / 2, H / 2), 'ROCCÉ', f, 255, 9)
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * 0.35)))
        d = ImageDraw.Draw(img)
    spaced(d, (W / 2, H / 2), 'ROCCÉ', f, col, 9)
    return img

# ── tarjetas fijas ───────────────────────────────────────────────────────────────────────────────────
def c_tee_frente():
    return cover(f'{IN4}/tee_frente_estudio.png')   # sin marca: sobre la prenda se leía como parte del estampado (Roma 12/12)

def c_tee_espalda():
    return cover(f'{IN4}/tee_espalda_estudio.png')

def c_negra():
    return cover(f'{IN4}/negra_estudio.png')

def c_macro():
    return Image.open(f'{IN4}/macro_frente_real.png').convert('RGB')   # «so f★cking close.» de la foto real de producto, retocada (real/macro_frente.py)

def c_solid(col, mc):
    return mark(solid(col), mc)

def c_tagline():
    bg = gradient((26, 44, 70), NOCHE, glow=(300, 0, 900, 900, (60, 80, 110), 0.55))
    d = ImageDraw.Draw(bg); f = garamond(44, 520)
    spaced(d, (W / 2, 300), 'GIVE HISTORY', f, CREMA, 13)
    spaced(d, (W / 2, 366), 'YOUR NAME.', f, CREMA, 13)
    return mark(bg, CREMA)

def c_foto(name, cx=0.5, cy=0.5, zoom=1.0):
    return mark(cover(f'{IN}/{name}.png', cx, cy, zoom), BLANCO_ROTO, shadow=True)

def c_cut_crema(name, width, top):
    bg = solid(CREMA_L); paste_cut(bg, f'{IN}/{name}.png', width, top)
    return bg

_PL = {}
def _placa_src():
    if not _PL:
        _PL['im'] = Image.open(f'{IN4}/placa_estudio.png').convert('RGB')
        _PL['bg'] = Image.open(f'{IN4}/placa_fondo.png').convert('RGB')   # el mismo fondo de estudio sin la placa (márgenes por fila)
    return _PL['im'], _PL['bg']

PL_ROCCE = (760, 1255)               # centro del «ROCCÉ» de la placa en el packshot (1520x2688)
PL_BOT = 1770                        # borde inferior de la placa en el packshot
PL_SCALE = 0.585                     # la placa queda de ≈ 830 px de ancho, como en v03

def c_placa(settle=0.0):
    im, bgm = _placa_src()
    s = PL_SCALE * (1 + 0.035 * settle)
    iw, ih = round(im.width * s), round(im.height * s)
    x0 = round(540 - PL_ROCCE[0] * s); y0 = round(960 - PL_ROCCE[1] * s)
    ims = np.asarray(im.resize((iw, ih), Image.LANCZOS)).astype(np.float32)
    mod = np.asarray(bgm.resize((iw, ih), Image.LANCZOS)).astype(np.float32)
    # lienzo: el modelo del fondo en la misma posición, extendido por sus bordes hasta cubrir la pantalla
    pl, pt = max(0, x0), max(0, y0)
    pr, pb = max(0, W - (x0 + iw)), max(0, H - (y0 + ih))
    ext = np.pad(mod, ((pt, pb), (pl, pr), (0, 0)), mode='edge')
    ox, oy = pl - x0, pt - y0
    canvas = ext[oy:oy + H, ox:ox + W].copy()
    # la foto entra con un borde suave lejos de la placa (ahí foto y modelo coinciden)
    m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rectangle((50, 50, iw - 51, ih - 51), fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)[..., None] / 255
    comp = ims * m + mod * (1 - m)
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + iw), min(H, y0 + ih)
    canvas[ya:yb, xa:xb] = comp[ya - y0:yb - y0, xa - x0:xb - x0]
    bg = Image.fromarray(np.clip(canvas + 0.5, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(bg)
    f = garamond(56, 480, italic=True)
    d.text((W / 2, y0 + round(PL_BOT * s) + 80), 'Viene con tu compra.', font=f, fill=AZUL, anchor='mm')
    return bg

def palette(dark=True):
    if dark:
        prim, prim_n, grid = (NOCHE, 'NOCHE'), 1, [(CREMA, 'CREMA', 2), (AZUL, 'AZUL', 3), (CEL_PREN, 'CELESTE', 4), (NOCHE2, 'NOCHE 2', 5)]
    else:
        prim, prim_n, grid = (CREMA, 'CREMA'), 2, [(AZUL, 'AZUL', 3), (BLANCO_ROTO, 'BLANCO', 6), (NOCHE, 'NOCHE', 1), (CEL_PREN, 'CELESTE', 4)]
    im = solid(prim[0]); d = ImageDraw.Draw(im)
    blocks = [((0, 0, W, 1270), prim[0], prim[1], prim_n)]
    for i, (c, n, k) in enumerate(grid):
        x0 = (i % 2) * 540; y0 = 1270 + (i // 2) * 325
        blocks.append(((x0, y0, x0 + 540, y0 + 325), c, n, k))
    fl, fs, fn = inter(27, 640), inter(19, 520), inter(17, 600)
    for (x0, y0, x1, y1), c, n, k in blocks:
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        tc = (20, 24, 30) if lum > 140 else (236, 232, 224)
        d.text((x0 + 40, y0 + 40), n, font=fl, fill=tc, anchor='lt')
        hx = '#%02X%02X%02X' % c
        yb = y1 - 86
        for j, (a, b) in enumerate([('HEX', hx), ('RGB', '%d, %d, %d' % c)]):
            d.text((x0 + 40, yb + j * 30), a, font=fs, fill=tc + (0,) if False else tc, anchor='lt')
            d.text((x0 + 130, yb + j * 30), b, font=fs, fill=tc, anchor='lt')
    return mark(im, CREMA if dark else AZUL)

# ── tarjetas animadas (dependen del cuadro local k) ─────────────────────────────────────────────────
def big_rocce(dark, k):
    if dark:
        bg = gradient((34, 48, 68), NOCHE, glow=(540, -200, 1100, 700, (92, 106, 126), 0.8)); col = CREMA; mc = CREMA
    else:
        bg = gradient((206, 214, 222), CREMA_L, glow=(540, -200, 1100, 700, (178, 186, 196), 0.7)); col = AZUL; mc = AZUL
    mark(bg, mc)
    d = ImageDraw.Draw(bg); f = garamond(250, 560)
    x = 720 - 26 * k  # se desliza hacia la izquierda, cortada por el borde
    d.text((x, H / 2), 'ROCCÉ', font=f, fill=col, anchor='lm')
    return bg

STATIC = {
    'tee_frente': c_tee_frente, 'tee_espalda': c_tee_espalda, 'negra': c_negra, 'macro': c_macro,
    'crema': lambda: c_solid(CREMA, AZUL), 'blanco': lambda: c_solid(BLANCO_ROTO, AZUL),
    'noche': lambda: c_solid(NOCHE, CREMA), 'azul': lambda: c_solid(AZUL, CREMA),
    'tagline': c_tagline, 'pal_osc': lambda: palette(True), 'pal_cla': lambda: palette(False),
    'red': lambda: c_foto('c_red'), 'cancha': lambda: c_foto('c_cancha'), 'raqueta': lambda: c_foto('c_raqueta'),
    'sombrillas': lambda: c_foto('c_sombrillas'), 'linea': lambda: c_foto('c_linea2', 0.5, 0.5, 1.0),
    'detras': lambda: c_cut_crema('detras_escena', 1000, 1010), 'puesta': lambda: Image.open(f'{IN4}/puesta_7857_6s.png').convert('RGB'),
    'placa': lambda: c_placa(0.0),
    'aguja': lambda: cover(f'{IN}/aguja.png'), 'tijera': lambda: cover(f'{IN}/tijera.png'),
}
ANIM = {'big_osc': lambda k: big_rocce(True, k), 'big_cla': lambda k: big_rocce(False, k),
        'placa_in': lambda k: c_placa(max(0.0, 1 - k / 5))}

if __name__ == '__main__':
    os.makedirs('/tmp/w/r3/cards', exist_ok=True)
    for n, fn in STATIC.items():
        fn().save(f'/tmp/w/r3/cards/{n}.png')
    for n, fn in ANIM.items():
        fn(2).save(f'/tmp/w/r3/cards/{n}.png')
    print('ok')
