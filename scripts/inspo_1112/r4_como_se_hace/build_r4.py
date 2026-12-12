# R4 «Cómo se hace»: montaje del render Seedance 2.5 (final.mp4) + plano del perchero corregido
# (Mfix/) + placa final. Escribe cuadros RGB crudos 1080x1920 a stdout (24 fps).
import subprocess, sys, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
SRC = '/tmp/w/r4/final.mp4'
# (desde, hasta) inclusive, en cuadros del render
# v03 (Roma, 2ª ronda): la palabra ROCCÉ entera no aparece antes de la revelación.
# Orden del final: borde dorado (pista) → placa → perchero de frente (estampado chico,
# juega en contra) → mano sobre las letras ROCCÉ (giro, 10,29 s) → chico de espaldas
# frente al mar (consecuencia) → cierre en el golpe de 12,33 s. Sale la red.
SHOTS = [(153, 170),  # aguja cosiendo la letra de denim (apuesta: ¿qué letra es?)
         (22, 39),    # tejedora
         (40, 55),    # rollo
         (56, 80),    # ola en las rocas
         (83, 111),   # vapor
         (112, 132),  # cuchilla
         (133, 152),  # tijera en el denim
         (187, 202),  # relieve «Founders Privée» (celeste, fix_i.py)
         (203, 216),  # borde dorado de la placa (pista)
         (217, 252),  # placa en la roca con espuma (cara celeste pálida, fix_k.py)
         'MSTR',      # perchero frente al mar, 29 -> 34 cuadros (stretch_m.py)
         (312, 332),  # mano sobre las letras ROCCÉ (desde 312: en 310-311 la C se duplica)
         (253, 280)]  # chico de espaldas frente al mar (cursiva celeste, fix_l.py)
END_N = 25
need = sorted({n for sh in SHOTS if sh != 'MSTR' for n in range(sh[0], sh[1] + 1)})
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
frames = {}
n = 0; fs = W * H * 3
while True:
    buf = p.stdout.read(fs)
    if len(buf) < fs: break
    if n in need: frames[n] = buf
    n += 1
p.wait()
# v02: planos corregidos (fix_i.py cursiva celeste, fix_k.py cara de la placa,
# fix_l.py cursiva de la espalda, fix_m2.py etiqueta gris y menos transparencia)
FIX = [('Ifix/i', 187, 202), ('Kfix/k', 217, 252), ('Lfix/l', 253, 280)]
for pre, a_, b_ in FIX:
    for k in range(a_, b_ + 1):
        frames[k] = np.asarray(Image.open('/tmp/w/r4/%s_%d.png' % (pre, k)).convert('RGB')).tobytes()

def endcard():
    CREMA = (239, 232, 220); COB = (22, 48, 112)
    im = Image.new('RGB', (W, H), CREMA); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype('/tmp/w/fonts/EBGaramond[wght].ttf', 150); f1.set_variation_by_axes([560])
    f2 = ImageFont.truetype('/tmp/w/fonts/EBGaramond[wght].ttf', 34); f2.set_variation_by_axes([520])
    t1 = 'ROCCÉ'
    bb = d.textbbox((0, 0), t1, font=f1); w1 = bb[2] - bb[0]
    y1 = 800
    d.text(((W - w1) / 2 - bb[0], y1 - bb[1]), t1, font=f1, fill=COB)
    ybase = y1 + (bb[3] - bb[1])
    ry = ybase + 46
    d.line([(W / 2 - 250, ry), (W / 2 + 250, ry)], fill=COB, width=3)
    t2 = 'GIVE HISTORY YOUR NAME.'
    sp = 7  # espaciado entre letras
    ws = [d.textlength(c, font=f2) for c in t2]
    tw = sum(ws) + sp * (len(t2) - 1)
    x = (W - tw) / 2; y2 = ry + 44
    for c, wc in zip(t2, ws):
        d.text((x, y2), c, font=f2, fill=COB); x += wc + sp
    a = np.asarray(im).astype(np.float32)
    return a

out = sys.stdout.buffer
MSTR = [np.asarray(Image.open('/tmp/w/r4/Mstr/m_%03d.png' % i).convert('RGB')).tobytes() for i in range(34)]
for sh in SHOTS:
    if sh == 'MSTR':
        for fr in MSTR: out.write(fr)
        continue
    for k in range(sh[0], sh[1] + 1):
        out.write(frames[k])
E = endcard()
rng = np.random.default_rng(7)
for i in range(END_N):
    g = rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    out.write(np.clip(E + g, 0, 255).astype(np.uint8).tobytes())
tot = sum(34 if sh == 'MSTR' else sh[1] - sh[0] + 1 for sh in SHOTS) + END_N
print('cuadros', tot, 'seg', tot / 24, 'placa en', (tot - END_N) / 24, file=sys.stderr)
