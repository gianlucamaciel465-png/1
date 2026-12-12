#!/usr/bin/env python3
"""Ref 1 «Flash en el mar»: cinco instantes congelados con giro de cámara (Kling 3.0, inicio y fin
fijados), destello de flash en cada corte, el tiempo vuelve a correr en el último y cierre
«so f★cking close.». Escribe RGB crudo 1080x1920 a 24 fps en stdout."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 24
V = '/tmp/w/r1/vid/'
# (archivo, desde_s, duración_s, velocidad)
# (archivo, cuadro inicial de la fuente, cuadros de salida, velocidad)
SEGS = [  # v02 (Roma 12/12): los cuatro primeros planos bajan de ~2,45 s a 1,75 s; k4b sin la sombra gris (fix_sombra.py)
    ('k1_fix.mp4', 16, 42, 1),    # 0.000 chico en el aire (negra, espalda; ROCCÉ tono sobre tono, fix_negra.py)
    ('k2.mp4', 33, 42, 1),        # 1.750 chica de espaldas (blanca, espalda)
    ('k0b.mp4', 32, 42, 1),       # 3.500 abuelo con los puños arriba (blanca, frente)
    ('k4b_fix.mp4', 37, 42, 1),   # 5.250 ola congelada (negra, frente)
    ('k3b.mp4', 52, 69, 1),       # 7.000 abuela: el giro termina en el cuadro de enlace (fuente 120)
    ('k3u.mp4', 0, 46, 2),        # 9.875 el tiempo vuelve; la pelota se despega en la fuente 15 -> 10,19 s
]
END_N = 57                    # 11.792 -> 14.167
FLASH = [1.55, 1.28, 1.12, 1.04]    # ganancia del destello en los cuadros del corte

def seg_frames(name, f0, n_out, speed):
    vf = f"select='gte(n\\,{f0})',setpts=N/({FPS}*TB)"
    if speed != 1.0:
        vf += f",select='not(mod(n\\,{int(speed)}))',setpts=N/({FPS}*TB)"
    vf += ",scale=1085:1920:flags=lanczos,crop=1080:1920"
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', V + name, '-vf', vf, '-frames:v', str(n_out),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n_out):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            fr = last                 # no debería pasar: se avisa
            print('AVISO: cuadro repetido en', name, i, file=sys.stderr)
        else:
            fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        last = fr
        yield fr
    p.stdout.close(); p.wait()

def flash(fr, k):
    if k >= len(FLASH):
        return fr
    g = FLASH[k]
    x = fr.astype(np.float32) / 255.0
    x = 1.0 - (1.0 - x) ** g          # aclara sin quemar del todo los blancos
    return np.clip(x * 255.0, 0, 255).astype(np.uint8)

FD = '/tmp/w/fonts/'
def endcard_frames():
    NAVY = (9, 22, 48)
    serif = ImageFont.truetype(FD + 'EBGaramond[wght].ttf', 104)
    try:
        serif.set_variation_by_axes([500])
    except Exception:
        pass
    small = ImageFont.truetype(FD + 'EBGaramond[wght].ttf', 38)
    try:
        small.set_variation_by_axes([500])
    except Exception:
        pass
    star = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 78)
    CEL = (150, 196, 232)
    parts = [('so f', serif, (255, 255, 255)), ('★', star, CEL), ('cking close.', serif, (255, 255, 255))]
    tmp = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(tmp)
    widths = [d.textlength(t, font=f) for t, f, _ in parts]
    gap = 4
    total = sum(widths) + gap * 2
    x = (W - total) / 2; y = 860
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    for (t, f, c), w in zip(parts, widths):
        if t == '★':
            d.text((x + gap, y + 28), t, font=f, fill=c + (255,), anchor='la')
            x += w + gap * 2
        else:
            d.text((x, y), t, font=f, fill=c + (255,), anchor='la')
            x += w
    # ROCCÉ espaciado, chico
    word = 'ROCCÉ'; sp = 14
    ws = [d.textlength(ch, font=small) for ch in word]
    tw = sum(ws) + sp * (len(word) - 1)
    x = (W - tw) / 2; y2 = 1040
    for ch, w in zip(word, ws):
        d.text((x, y2), ch, font=small, fill=(255, 255, 255, 205), anchor='la'); x += w + sp
    for i in range(END_N):
        a = min(1.0, max(0.0, (i - 3) / 8.0))
        bg = Image.new('RGBA', (W, H), NAVY + (255,))
        if a > 0:
            lay = base.copy(); lay.putalpha(Image.eval(base.getchannel('A'), lambda v: int(v * a)))
            bg.alpha_composite(lay)
        yield np.asarray(bg.convert('RGB'))

if __name__ == '__main__':
    out = sys.stdout.buffer
    total = 0
    for si, (name, t0, dur, sp) in enumerate(SEGS):
        for k, fr in enumerate(seg_frames(name, t0, dur, sp)):
            fr = flash(fr, k)                # cada corte es un disparo de flash (también cuando el tiempo vuelve)
            out.write(np.ascontiguousarray(fr).tobytes()); total += 1
        print('seg', si, name, 'cuadros acumulados', total, file=sys.stderr)
    for fr in endcard_frames():
        out.write(np.ascontiguousarray(fr).tobytes()); total += 1
    print('total', total, total / FPS, file=sys.stderr)
