# Álbum Roccé · Track 06 «Frases» (09/12/2026). Referencia de Gianluca: Reel DbVHTDDxQNI (tipografía cinética, una palabra
# por golpe, fondos que se alternan, cortes que se aceleran). Su indicación: «pegarle la música y poner frases de Roccé y al
# final poner la placa». Mismos tiempos de corte y misma música que la referencia (permiso del 09/12); textos de Roccé con la
# tipografía y los colores de rocce.shop; cierra con la placa.
# Uso: python3 scripts/album/frases.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDbVHTDDxQNI.mp4")
TRACK = 5                                   # 10/12: pasa a 05 (Del scroll es 06)
ESTRELLA = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CEL_MARCA = (150, 196, 232)                       # celeste de la cursiva de la remera
# cortes de la referencia (detección de escenas, 09/12), en segundos
CORTES = [0.0, 0.73, 1.40, 2.00, 2.53, 3.03, 3.50, 3.97, 4.37, 4.73, 5.17, 5.53, 5.90, 6.23, 6.57, 6.90, 7.20, 7.50, 7.80,
          8.03, 8.33, 8.60, 8.90, 9.40]
# cada tramo: (fondo, renglones) ; renglón = (texto, estilo, tamaño)   estilo: s = Inter Tight 700, i = EB Garamond itálica
O, C = NOCHE, BLANCO_ROTO
TRAMOS = [
    (O, [("no", "s", 150)]),
    (C, [("no", "s", 150), ("es", "s", 230)]),
    (O, [("solo una", "s", 110)]),
    (C, [("solo una", "s", 110), ("remera.", "i", 250)]),
    (O, [("es", "s", 300)]),
    (C, ["ESTRELLA"]),
    (O, [("ambición", "s", 150)]),
    (C, [("disciplina", "s", 150)]),
    (O, [("movimiento", "s", 140)]),
    (C, [("presencia", "s", 150)]),
    (O, [("identidad", "s", 150)]),
    (C, [("pertenencia", "s", 136)]),
    (O, [("intentos", "s", 150)]),
    (C, [("caídas", "s", 150)]),
    (O, [("otra vez", "s", 150)]),
    (C, [("so", "i", 200)]),
    (O, ["FCKING"]),
    (C, [("close.", "i", 220)]),
    (O, [("give", "s", 190)]),
    (C, [("history", "s", 190)]),
    (O, [("your", "s", 190)]),
    (C, [("name.", "i", 260)]),
    (C, [("name.", "i", 260)]),          # se desenfoca y se va (como «repeat.» en la referencia)
]
CY = 880
N_CIERRE = 78


def color_texto(fondo):
    return BLANCO_ROTO if fondo == NOCHE else NOCHE


def capa_renglon(t, estilo, size, color):
    f = fuente("tight", size, 700) if estilo == "s" else fuente("garamond_i", size, 500)
    return texto(t, f, color, tracking=-int(size * 0.03) if estilo == "s" else 0)


def capa_estrella(size, color):
    f = ImageFont.truetype(ESTRELLA, size)
    return texto("★", f, color)


def capa_fcking(color):
    f = fuente("garamond_i", 220, 500)
    a = texto("f", f, color); b = capa_estrella(150, CEL_MARCA); c = texto("cking", f, color)
    h = max(a.shape[0], c.shape[0])
    lienzo = np.zeros((h, a.shape[1] + b.shape[1] + c.shape[1] - 20, 4), np.uint8)
    x = 0
    for capa, dy in ((a, 0), (b, int(h * 0.30)), (c, 0)):
        hh, ww = capa.shape[:2]
        sub = lienzo[dy:dy + hh, x:x + ww]
        hh2 = sub.shape[0]
        al = capa[:hh2, ..., 3:4] / 255.0
        sub[..., :3] = (sub[..., :3] * (1 - al) + capa[:hh2, ..., :3] * al).astype(np.uint8)
        sub[..., 3] = np.maximum(sub[..., 3], capa[:hh2, ..., 3])
        x += ww - 10
    return lienzo


def polvo(a, i, fondo):
    """Motas de polvo de película, como en la referencia (cambian cada cuadro)."""
    r = np.random.default_rng(1000 + i)
    n = 26
    xs, ys = r.integers(0, W, n), r.integers(0, H, n)
    col = (255, 255, 255) if fondo == NOCHE else (40, 40, 40)
    for x, y in zip(xs, ys):
        rad = int(r.integers(1, 3))
        cv2.circle(a, (int(x), int(y)), rad, col, -1, lineType=cv2.LINE_AA)
    return a


def cuadro_tramo(j, k, nk):
    fondo, renglones = TRAMOS[j]
    a = np.empty((H, W, 3), np.uint8); a[:] = fondo
    col = color_texto(fondo)
    capas = []
    for r in renglones:
        if r == "ESTRELLA": capas.append(capa_estrella(300, CEL_MARCA))
        elif r == "FCKING": capas.append(capa_fcking(col))
        else: capas.append(capa_renglon(*r, col))
    alto = sum(c.shape[0] for c in capas) - 30 * (len(capas) - 1)
    y = CY - alto / 2
    for n_r, c in enumerate(capas):
        nuevo = n_r == len(capas) - 1           # el último renglón es el que entra en este golpe
        esc, alfa = 1.0 + 0.05 * k / max(1, nk), 1.0     # empuje lento: el cartel nunca queda quieto
        if nuevo and k < 3:
            esc = 1.10 - 0.035 * k + 0.05 * k / max(1, nk); alfa = 0.55 + 0.15 * k
            c = cv2.GaussianBlur(c, (0, 0), 6 - 2 * k)
        if j == len(TRAMOS) - 1:               # «name.» final: se desenfoca y se va
            u = k / max(1, nk - 1)
            c = cv2.GaussianBlur(c, (0, 0), 0.5 + 14 * u); alfa = 1 - 0.85 * u
        pegar(a, c, 540, y + c.shape[0] / 2, alfa=alfa, escala=esc)
        y += c.shape[0] - 30
    return polvo(a, j * 50 + k, fondo)


if __name__ == "__main__":
    salida = sys.argv[1]
    enc = Codificador(salida, crf=16)
    bordes = [round(t * FPS) for t in CORTES]
    ult = None
    for j in range(len(TRAMOS)):
        nk = bordes[j + 1] - bordes[j]
        for k in range(nk):
            a = cuadro_tramo(j, k, nk)
            a = etiqueta_album(a, TRACK, color=color_texto(TRAMOS[j][0]))
            enc.poner(a); ult = a
    n0 = bordes[-1]
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, n0 + k))
    N = n0 + N_CIERRE

    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF)
    nf = int(0.25 * SR); mus[-nf:] *= np.linspace(1, 0, nf)[:, None]
    est[: len(mus)] += mus * 0.9
    x = np.zeros(len(est))
    t_c = n0 / FPS
    golpe(x, t_c, g=0.45, f0=50, caida=0.8)
    brillo(x, t_c + 0.4, g=0.09, dur=1.6)
    colchon(x, t_c - 0.3, dur, [98.0, 146.83, 196.0, 246.94, 293.66], g=0.24, ataque=0.4, suelta=0.9)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(cortes=CORTES, sonoridad=m), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, m)
