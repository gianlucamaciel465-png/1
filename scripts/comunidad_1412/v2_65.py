# Video 2 (14/12/2026) · «65» · ingenio propio para @rocce.ar (solo Instagram: el número es el de seguidores de IG).
# Apuesta desde el cuadro 0: «¿cuánta gente sigue a esta marca?» y un contador que arranca en 100.000.
# Evidencia a toda velocidad, a favor y en contra, y el contador reacciona a cada pista:
#   letras de jean (sube) · placa de metal (sube más) · este es el fundador (se desploma) · saca las fotos con su
#   celular (cae).
# Resolución lo más tarde posible: frena número por número, como el «casi impacto» de la casa, y se clava en N (9,0 s).
# Giro: una marca que parece grande la siguen N personas. La ola rompe bajo «siempre son pocos.»; CTA «sé el N+1.».
# Todo es material propio (ORIGINALES/ y material_gianluca/2026-11-26). Sonido propio sintetizado + sonido real.
# Uso: N=65 python3 v2_65.py SALIDA_DIR [VER]      (N = seguidores reales de @rocce.ar el día que se publica)
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from lila_tramo import lila_a_neutro

OUT = sys.argv[1]; VER = sys.argv[2] if len(sys.argv) > 2 else "v01"
N = int(os.environ.get("N", "65"))
os.makedirs(OUT, exist_ok=True)
BASE = os.path.join(OUT, f"ROCCE_SEGUIDORES_{N}_{VER}")

# ------------------------------------------------------------------ línea de tiempo (s)
T_B, T_C, T_D, T_E, T_F = 1.60, 3.00, 4.40, 5.90, 7.10
T_STOP = 9.00            # el contador se clava en N
T_G = 10.25              # «los que llegan primero / siempre son pocos.» (misma toma F, continua)
F_DESDE, F_HASTA = 0.95, 6.05      # IMG_7896 continua: acercamiento lento y la ola rompe a 5,4–6,0 s de la toma
T_CTA = round(T_F + (F_HASTA - F_DESDE), 2)     # 12,20: «sé el N+1.» sobre IMG_7824
CTA_DESDE, CTA_HASTA = 0.50, 3.00
DUR = round(T_CTA + (CTA_HASTA - CTA_DESDE), 2)

MATP = lambda n: os.path.join(MAT, n)
ORP = lambda n: os.path.join(ORIG, n)
Z116 = "crop=iw/1.16:ih/1.16:iw*0.024:ih*0.07"     # 7896 acercada 1,16× (CAMPANA_ACTUAL: ambas remeras completas)

# toma, desde, hasta, hdr, lila, recorte, etiqueta, sentido (+1 a favor de «grande», −1 en contra)
TOMAS = [
    ("A", ORP("IMG_7895.mov"), 0.00, 1.60, False, False, None, None, 0),
    ("B", MATP("IMG_5325.mov"), 2.60, 4.00, True, True, None, "letras de jean.", +1),
    ("C", MATP("IMG_5361.mov"), 1.40, 2.80, True, True, None, "placa de metal.", +1),
    # v02 (Roma, aprobación 1): «tiene 19 años.» iba sobre un plano de espalda (la edad no se ve). Ahora cada pista
    # en contra es lo que el plano muestra: 7887, Gianluca frente a la blanca; 7884, el celular en sus manos.
    ("D", ORP("IMG_7887.mov"), 1.90, 3.40, False, False, None, "este es el fundador.", -1),
    ("E", ORP("IMG_7884.mov"), 0.00, 1.20, False, False, None, "saca las fotos con su celular.", -1),
    ("F", ORP("IMG_7896.mov"), F_DESDE, F_HASTA, False, False, Z116, None, 0),
    ("H", ORP("IMG_7824.mov"), CTA_DESDE, CTA_HASTA, False, False, None, None, 0),
]
INICIO = {"A": 0.0, "B": T_B, "C": T_C, "D": T_D, "E": T_E, "F": T_F, "H": T_CTA}


def cargar():
    fr = {}
    for k, p, a, b, hdr, lila, crop, _, _ in TOMAS:
        L = tomar(p, a, b, hdr, None, crop)
        if lila: L = [lila_a_neutro(x) for x in L]
        fr[k] = L
    return fr


FR = cargar()
ORDEN = [t[0] for t in TOMAS]


def toma_en(t):
    k = ORDEN[0]
    for kk in ORDEN:
        if t >= INICIO[kk] - 1e-6: k = kk
    L = FR[k]; i = int(round((t - INICIO[k]) * FPS))
    return k, L[min(max(i, 0), len(L) - 1)]


# ------------------------------------------------------------------ contador (interpolación en escala log)
SEG = [  # (t0, t1, v0, v1, curva)
    (0.00, T_B, 100000, 84000, "lin"),
    (T_B + 0.15, T_C, 84000, 96000, "out"),
    (T_C + 0.15, T_D, 96000, 128000, "out"),
    (T_D + 0.20, T_E, 128000, 3800, "inout"),
    (T_E + 0.15, T_F, 3800, 420, "out"),
    (T_F, T_STOP, 420, N, "fin"),
]


def valor(t):
    if t >= T_STOP: return N
    v = SEG[0][2]
    for t0, t1, v0, v1, c in SEG:
        if t < t0: break
        u = min(1.0, (t - t0) / (t1 - t0))
        if c == "lin": e = u
        elif c == "out": e = ease_out(u)
        elif c == "inout": e = ease(min(1.0, u * 1.6))       # el desplome ocurre en el primer 60 % del tramo
        else: e = 1 - (1 - u) ** 3                            # frenada: los últimos números tardan
        v = math.exp(math.log(v0) + (math.log(v1) - math.log(v0)) * e)
    return max(N, int(round(v)))


def fmt(v): return f"{v:,}".replace(",", ".")


VALORES = [valor(f / FPS) for f in range(int(round(DUR * FPS)))]

# ------------------------------------------------------------------ gráfica
F_NUM = font(F_BLACK, 176)
CELDA = max(F_NUM.getlength(c) for c in "0123456789")
PUNTO = F_NUM.getlength(".")
GRAD = np.clip(1 - np.arange(H) / 820.0, 0, 1) ** 1.6       # degradé oscuro arriba para leer sobre cielo y espuma
GRAD_F = np.clip(1 - np.arange(H) / 1000.0, 0, 1) ** 1.1    # toma F: espuma blanca hasta y ≈ 900, degradé más largo
CHIP = logo_chip(120)
TITULO = "¿cuánta gente sigue a esta marca?"


def oscurecer_arriba(arr, k=0.62, g=GRAD):
    a = arr.astype(np.float32) * (1 - k * g)[:, None, None]
    return a.clip(0, 255).astype(np.uint8)


def contador(img, v, y=430, escala=1.0, alpha=1.0, color=(255, 255, 255)):
    s = fmt(v)
    ft = font(F_BLACK, int(round(176 * escala)))
    cel, pun = CELDA * escala, PUNTO * escala
    ancho = sum(pun if c == "." else cel for c in s)
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    x = W / 2 - ancho / 2
    for c in s:
        w = pun if c == "." else cel
        ds.text((x + w / 2, y + 8 * escala), c, font=ft, anchor="mm", fill=(0, 0, 0, int(170 * alpha)))
        d.text((x + w / 2, y), c, font=ft, anchor="mm", fill=color + (int(255 * alpha),))
        x += w
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    img.alpha_composite(capa)


def cuadro(f):
    t = f / FPS
    k, arr = toma_en(t)
    img = a_img(oscurecer_arriba(arr, 0.66 if k == "F" else 0.62, GRAD_F if k == "F" else GRAD))
    # título (pregunta) hasta que el contador se clava
    if t < T_STOP + 0.35:
        al = 1.0 if t < T_STOP else 1 - (t - T_STOP) / 0.35
        texto(img, TITULO, 250, 54, F_BOLD, alpha=al)
    # contador
    if t < T_G:
        esc = 1.0
        if T_STOP <= t < T_STOP + 0.40:
            u = (t - T_STOP) / 0.40; esc = 1 + 0.16 * math.sin(math.pi * u) * (1 - u * 0.3)
        al = 1.0 if t < T_G - 0.25 else (T_G - t) / 0.25
        contador(img, VALORES[f], 430 if t < T_STOP else 430 + 40 * ease((t - T_STOP) / 0.4), esc, al)
    # etiquetas de evidencia (debajo del contador)
    for kk, _, ta, tb, _, _, _, et, sen in TOMAS:
        if not et: continue
        t0 = INICIO[kk] + 0.10; t1 = INICIO[kk] + (tb - ta) - 0.08     # la etiqueta se va justo antes del corte
        if t0 <= t < t1:
            u = (t - t0) / 0.12
            texto(img, et, 600, 50, F_SEMI, fill=(255, 255, 255) if sen < 0 else (12, 12, 12),
                  fondo=(0, 0, 0) if sen < 0 else (255, 255, 255), alpha=min(1, u), escala=0.92 + 0.08 * ease(u))
    # revelación: «personas siguen a Roccé.»
    if T_STOP + 0.45 <= t < T_G:
        u = (t - T_STOP - 0.45) / 0.2
        al = min(1, u) if t < T_G - 0.25 else (T_G - t) / 0.25
        texto(img, "personas siguen a Roccé acá.", 650, 50, F_SEMI, fondo=(0, 0, 0), alpha=al)
    # frase de cierre
    if T_G + 0.15 <= t < T_CTA:
        u = (t - T_G - 0.15) / 0.25
        al = min(1, u) if t < T_CTA - 0.2 else (T_CTA - t) / 0.2
        texto(img, "los que llegan primero", 330, 68, F_XB, alpha=al)
        if t >= T_G + 0.85:
            texto(img, "siempre son pocos.", 414, 68, F_XB, alpha=min(al, (t - T_G - 0.85) / 0.25))
    # CTA
    if t >= T_CTA:
        u = (t - T_CTA) / 0.18
        texto(img, f"sé el {N + 1}.", 330, 150, F_BLACK, alpha=min(1, u), escala=1.12 - 0.12 * ease_out(min(1, u)))
        if t >= T_CTA + 0.90:
            ua = min(1, (t - T_CTA - 0.90) / 0.25)
            c = CHIP.copy(); c.putalpha(Image.eval(c.getchannel("A"), lambda p: int(p * ua)))
            img.alpha_composite(c, (int(W / 2 - 60), 440))
    return img


# ------------------------------------------------------------------ sonido
def audio_toma(path, ss, to):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", path, "-vn",
                        "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()
    n = int(0.02 * SR); a[:n] *= np.linspace(0, 1, n)[:, None]; a[-n:] *= np.linspace(1, 0, n)[:, None]
    return a


def sonido(path):
    m = Mezcla(DUR)
    # sonido real de cada toma, por debajo
    for k, p, a, b, *_ in TOMAS:
        g = {"A": -6, "F": -6, "H": -12}.get(k, -14)
        m.put(audio_toma(p, a, b), INICIO[k], g)
    m.put(kick(150, 48, 0.3, 0.6), 0.0, -3)
    m.put(dron(45, T_D + 0.1, pulso_hz=2.0, brillo=650), 0.0, -10)
    m.put(dron(45, T_STOP - T_D, pulso_hz=4.0, brillo=900), T_D, -9)
    # tics: cada vez que cambian las dos primeras cifras del contador (como máximo 15 por segundo)
    ult = -9; prev = None
    for f, v in enumerate(VALORES):
        t = f / FPS
        if t >= T_STOP: break
        dig = len(str(v)); clave = v // (10 ** max(0, dig - 2))
        if prev is not None and clave != prev and f - ult >= 2:
            m.put(tick(2600 + 900 * (f % 2)), t, -15 if v > 200 else -11); ult = f
        prev = clave
    # evidencia: a favor sube, en contra cae
    for kk, _, _, _, _, _, _, et, sen in TOMAS:
        t0 = INICIO[kk]
        m.put(kick(110, 45, 0.18, 0.4), t0, -9)
        if not et: continue
        if sen > 0:
            m.put(subida(0.35) * 0.8, t0 + 0.05, -12)
            m.put(campana(nota(84 if kk == "C" else 79), 0.6), t0 + 0.12, -13)
        else:
            m.put(whoosh(0.45, 5000, 250), t0 + 0.05, -8)
            m.put(kick(80, 34, 0.30, 0.6), t0 + 0.22, -3)
    # frenada final: latidos y el golpe en N
    for k in range(2): m.put(latido(), T_STOP - 1.9 + k * 0.95, -6)
    m.put(boom(2.2), T_STOP, 0)
    m.put(campana(nota(88), 1.0), T_STOP + 0.45, -13)
    m.put(pad([57, 64, 69, 73, 76], DUR - T_G, ataque=0.25, cola=1.0, brillo=2400), T_G, -5)
    m.put(kick(120, 42, 0.35, 0.8), T_CTA, -2)
    m.put(campana(nota(81), 1.2), T_CTA + 0.90, -14)
    m.guardar(path, DUR)


if __name__ == "__main__":
    n = int(round(DUR * FPS))
    if os.environ.get("SOLO"):
        for f in map(int, os.environ["SOLO"].split(",")):
            cuadro(f).convert("RGB").save(f"{BASE}_c{f:03d}.png")
        sys.exit()
    enc = Encoder(BASE + "_video.mkv")
    for f in range(n): enc.put(cuadro(f))
    enc.close()
    sonido(BASE + "_audio.wav")
    i, g = masterizar(BASE + "_video.mkv", BASE + "_audio.wav", BASE + ".mp4")
    json.dump(dict(N=N, cuadros=n, dur=DUR, lufs_previo=i, ganancia_db=g,
                   tiempos=dict(A=0, B=T_B, C=T_C, D=T_D, E=T_E, F=T_F, stop=T_STOP, frase=T_G, cta=T_CTA)),
              open(BASE + "_info.json", "w"), indent=1)
    print(BASE + ".mp4")
