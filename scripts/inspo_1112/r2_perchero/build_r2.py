#!/usr/bin/env python3
"""Ref 2 «Perchero de estudio» — montaje cuadro a cuadro sobre el mapa exacto de la referencia
(Df1_badhsVj, 25 fps, 275 cuadros). Escribe RGB crudo 1080x1920 a stdout."""
import sys, math
import numpy as np
from PIL import Image, ImageFilter

R = '/tmp/w/r2/'
W, H = 1080, 1920
FPS = 25
N = 275

def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722

plate = np.asarray(Image.open(R + 'plate.png').convert('RGB')).astype(np.float32)
PL = lum(plate) + 1.0

ROD_BOTTOM = 1082
POLE_X = 1225          # todo lo que esté a la derecha es el pie: no forma parte de la capa

def load_layer(name):
    E = np.asarray(Image.open(R + name + '.png').convert('RGB')).astype(np.float32)
    m = np.asarray(Image.open(R + name + '_mask.png')).astype(np.float32) / 255.0
    EL = lum(E) + 1.0
    ratio = EL / PL
    expo = float(np.median(ratio[300:900, 80:1150]))           # exposición del fondo de la edición vs placa
    # sombra de piso: cociente normalizado, sólo en la zona del piso bajo la remera
    sh = np.clip(ratio / float(np.median(ratio[1950:2400, 100:1150])), 0, 1.0)
    zone = np.zeros_like(sh); zone[1930:2380, 80:1160] = 1.0
    zone = np.asarray(Image.fromarray((zone * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25))).astype(np.float32) / 255
    sh = 1.0 - (1.0 - sh) * zone
    sh = np.asarray(Image.fromarray(np.clip(sh * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    # capa: máscara sin barra ni pie; el gancho entra
    lm = m.copy()
    lm[:, POLE_X:] = 0
    lm[:ROD_BOTTOM - 30] = 0
    # pivote: tallo del gancho justo debajo de la barra
    rows = (m[ROD_BOTTOM + 5:ROD_BOTTOM + 25, 450:950] > 0.5)
    xs = np.where(rows.any(0))[0]
    px = 450 + (xs.min() + xs.max()) / 2.0 if len(xs) else 693.0
    pivot = (px, 1060.0)
    # en la franja de la barra, la capa sólo conserva el gancho (±18 px del tallo)
    band = slice(ROD_BOTTOM - 30, ROD_BOTTOM + 2)
    keep = np.zeros(lm.shape[1], np.float32); keep[int(px) - 18:int(px) + 18] = 1
    lm[band] *= keep[None, :]
    rgb = np.clip(E / expo, 0, 255)
    y0, y1, x0, x1 = ROD_BOTTOM - 30, 2060, 40, POLE_X
    rgba = np.dstack([rgb, lm * 255])[y0:y1, x0:x1].astype(np.uint8)
    return dict(rgba=Image.fromarray(rgba, 'RGBA'), off=(x0, y0), pivot=pivot, shadow=sh, expo=expo)

LAY = {n: load_layer(n) for n in ['negra_esp', 'blanca_esp', 'ambas', 'blanca_fr', 'negra_fr']}
for n, L in LAY.items():
    print(n, 'expo', round(L['expo'], 3), 'pivot', L['pivot'], file=sys.stderr)

def sway(tau, amp):
    if tau is None:
        return 0.0
    return amp * math.exp(-tau / 0.45) * math.cos(2 * math.pi * tau / 1.05) + 0.12 * math.sin(2 * math.pi * tau / 2.3)

def to_frame(img_arr):
    """placa 1520x2688 -> 1080x1920 (escala por alto, recorte centrado)."""
    im = Image.fromarray(np.clip(img_arr, 0, 255).astype(np.uint8))
    im = im.resize((1086, 1920), Image.LANCZOS)
    return np.asarray(im.crop((3, 0, 3 + W, H)))

def rack(name, tau=None, amp=2.2, slide=False):
    base = plate.copy()
    if name is None:
        return to_frame(base)
    L = LAY[name]
    th = sway(tau, amp)
    px, py = L['pivot']
    sh = L['shadow']
    dx_sh = int(round((2150 - py) * math.sin(math.radians(th)) * 0.6))
    if slide:                       # dos perchas: se asientan deslizando sobre la barra
        dx = 7.0 * math.exp(-tau / 0.45) * math.cos(2 * math.pi * tau / 1.05) if tau is not None else 0.0
        dx_sh = int(round(dx))
    if dx_sh:
        sh = np.roll(sh, dx_sh, axis=1)
    base *= sh[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    lay = L['rgba']
    ox, oy = L['off']
    if slide:
        canvas = Image.new('RGBA', im.size, (0, 0, 0, 0))
        canvas.paste(lay, (ox + int(round(dx)), oy))
    else:
        canvas = Image.new('RGBA', im.size, (0, 0, 0, 0))
        canvas.paste(lay, (ox, oy))
        if abs(th) > 1e-3:
            canvas = canvas.rotate(th, resample=Image.BICUBIC, center=(px, py))
    im.alpha_composite(canvas)
    return to_frame(np.asarray(im.convert('RGB')).astype(np.float32))

def fill(path_or_img, zoom=1.0, cx=0.5, cy=0.5, box=None):
    im = path_or_img if isinstance(path_or_img, Image.Image) else Image.open(path_or_img).convert('RGB')
    if box:
        im = im.crop(box)
    w, h = im.size
    tw = min(w, h * W / H) / zoom
    th = tw * H / W
    x0 = (w - tw) * cx; y0 = (h - th) * cy
    return np.asarray(im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + tw, y0 + th)))

# ---------- cierre: logo original (sin fondo) sobre crema, parpadeo copiado de la referencia ----------
CREMA = (239, 232, 220)
logo = Image.open('/home/user/1/LOGO/ROCCE_logo_sin_fondo.png').convert('RGBA').crop((357, 182, 868, 1050))
LH = 300
logo = logo.resize((round(logo.width * LH / logo.height), LH), Image.LANCZOS)
def logo_alpha(f):
    on = [(206, 215), (218, 221), (225, 233), (271, 275)]
    for a, b in on:
        if a <= f < b:
            return 1.0
    if 245 <= f <= 270:
        return [4, 9, 15, 22, 30, 39, 47, 58, 67, 78, 91, 101, 113, 124, 136, 150, 161, 173, 185, 196, 206, 217, 227, 235, 245, 251][f - 245] / 255.0
    return 0.0
def endcard(f):
    bg = Image.new('RGBA', (W, H), CREMA + (255,))
    a = logo_alpha(f)
    if a > 0:
        l = logo.copy()
        l.putalpha(Image.eval(l.getchannel('A'), lambda v: int(v * a)))
        bg.alpha_composite(l, ((W - logo.width) // 2, (H - logo.height) // 2))
    return np.asarray(bg.convert('RGB'))

# ---------- mapa cuadro a cuadro (idéntico a la referencia) ----------
PH = '/tmp/w/ref_hf/'
def frame(f):
    if f < 15:   return rack(None)
    if f < 43:   return rack('negra_esp', (f - 15) / FPS)
    if f < 45:   return fill(R + 'm_bf_full.png', 1.0 + 0.004 * (f - 43), 0.5, 0.35)
    if f < 48:   return fill(R + f'fr/m27a_{f - 44}.png', 1.25, 0.55, 0.30)
    if f < 50:   return fill(R + 'm_bf_hem.png', 1.0 + 0.004 * (f - 48), 0.5, 0.4)
    if f < 54:   return fill(R + f'fr/m27b_{f - 49}.png', 1.30, 0.45, 0.45)
    if f < 77:   return rack('blanca_esp', (f - 54) / FPS)
    if f < 80:   return fill(R + 'model.png', 1.10 + 0.004 * (f - 77), 0.5, 0.25)
    if f < 83:   return fill(PH + 'negra_frente_detalle_estampado.jpg', 1.0 + 0.01 * (f - 80), 0.5, 0.5, box=(406, 708, 1106, 1952))
    if f < 86:   return fill(PH + 'negra_espalda_estudio.jpg', 1.0 + 0.01 * (f - 83), 0.5, 0.5, box=(300, 398, 820, 1322))
    if f < 93:   return fill(R + f'fr/mnf_{f - 85}.png')
    if f < 145:  return rack('ambas', (f - 93) / FPS, slide=True)
    if f < 172:  # placa: alternancia entre dos encuadres y queda en el cercano
        A = {145, 147, 148, 152}
        if f in A:
            return fill(R + f'fr/p61a_{min(4, f - 144 if f < 149 else 4)}.png', 1.0, 0.5, 0.5)
        return fill(R + f'fr/p61b_{min(26, f - 145)}.png', 1.15 + 0.002 * (f - 153 if f >= 153 else 0), 0.5, 0.85)
    if f < 197:  # vuelta: frente/espalda de la negra y queda el frente
        if f in (173, 176, 179, 180):
            return rack('negra_esp', None)
        return rack('negra_fr', (f - 181) / FPS if f >= 181 else None, amp=0.8)
    if f < 206:  return rack(None)
    return endcard(f)

if __name__ == '__main__':
    out = sys.stdout.buffer
    for f in range(N):
        a = frame(f)
        assert a.shape == (H, W, 3), (f, a.shape)
        out.write(np.ascontiguousarray(a, dtype=np.uint8).tobytes())
        if f % 25 == 0:
            print('frame', f, file=sys.stderr)
