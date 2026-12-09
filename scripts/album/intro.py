# Álbum Roccé · Track 01 «ROCCÉ» (09/12/2026). Referencia de Gianluca: Reel DgsWvoNpcVi (fondo blanco, un objeto chico al
# centro que cambia al ritmo, tres vueltas cada vez más lentas, cae en la marca, parpadea y queda). «Para una publicación, para
# lo que sea». Acá los objetos son piezas reales del mundo Roccé: el logo, la placa, la estrella de «so f★cking close.», el
# bordado del pecho en blanca y negra, el parche de jean de la espalda, la cursiva celeste, la ola, las rocas. Cae en el logo,
# parpadea con el ROCCÉ de la web y cierra con la placa.
# Uso: python3 scripts/album/intro.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
from la_web import foto_producto

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDgsWvoNpcVi.mp4")
SRC = os.path.join(RAIZ, "TRABAJO/ads3/src")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
TRACK = 1
FONDO = (254, 254, 254)                          # el fondo del logo es #FEFEFE: así no se nota su borde
CY = 880
# eventos de la referencia (cuadro donde cambia el objeto): vuelta 1 cada cuadro, vuelta 2 cada 3, vuelta 3 cada 6
EVENTOS = list(range(0, 12)) + [14, 17, 20, 23, 26, 29, 32, 35, 38, 41, 44] + [50, 56, 62, 68, 74, 80, 86, 92, 98, 103, 109] + [118, 128]
LLEGA = 141                                      # cae en el logo
PARPADEO = [182, 185, 188, 191, 194, 197, 200]   # logo ↔ ROCCÉ de la web
FIN = 252
N_CIERRE = 78


def redondeado(img, lado, radio=0.06):
    """Recorte cuadrado con esquinas redondeadas (RGBA), del lado pedido."""
    im = cv2.resize(img, (lado, lado), interpolation=cv2.INTER_AREA)
    a = np.zeros((lado * 4, lado * 4), np.uint8); r = int(radio * lado * 4)
    cv2.rectangle(a, (r, 0), (lado * 4 - r, lado * 4), 255, -1); cv2.rectangle(a, (0, r), (lado * 4, lado * 4 - r), 255, -1)
    for cx, cy in ((r, r), (lado * 4 - r, r), (r, lado * 4 - r), (lado * 4 - r, lado * 4 - r)): cv2.circle(a, (cx, cy), r, 255, -1)
    return np.dstack([im, cv2.resize(a, (lado, lado), interpolation=cv2.INTER_AREA)])


def cuadrado(img, cx, cy, lado):
    """Recorte cuadrado de img centrado en (cx, cy) en fracciones, de lado (fracción del ancho)."""
    h, w = img.shape[:2]; L = int(lado * w)
    x0 = int(min(max(cx * w - L / 2, 0), w - L)); y0 = int(min(max(cy * h - L / 2, 0), h - L))
    return img[y0:y0 + L, x0:x0 + L]


def src(k): return np.array(Image.open(os.path.join(SRC, f"{k}.png")).convert("RGB"))


def objetos():
    L = 440
    obs = []
    logo = np.array(Image.open(LOGO).convert("RGB"))
    obs.append(("logo", np.dstack([cv2.resize(logo, (500, 500), interpolation=cv2.INTER_AREA), np.full((500, 500), 255, np.uint8)])))
    pl, _ = placa_rgba(500); obs.append(("placa", pl))
    est = texto("★", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 330), (150, 196, 232)); obs.append(("estrella", est))
    obs.append(("pecho_blanca", redondeado(cuadrado(foto_producto("blanca_frente_detalle_estampado"), 0.53, 0.55, 0.95), L)))
    obs.append(("ola", redondeado(cuadrado(src("n"), 0.16, 0.40, 0.30), L)))
    obs.append(("parche_jean", redondeado(cuadrado(src("t5"), 0.49, 0.41, 0.62), L)))
    obs.append(("pecho_negra", redondeado(cuadrado(foto_producto("negra_frente_detalle_estampado"), 0.50, 0.55, 0.92), L)))
    obs.append(("rocas", redondeado(cuadrado(src("c"), 0.60, 0.56, 0.70), L)))
    obs.append(("espalda_blanca", redondeado(cuadrado(foto_producto("blanca_espalda_estudio"), 0.50, 0.50, 0.95), L)))
    obs.append(("frase", frase_close()))
    obs.append(("negra_estudio", redondeado(cuadrado(foto_producto("negra_espalda_estudio"), 0.50, 0.47, 0.95), L)))
    return obs


def frase_close():
    """«so f★cking close.» en Garamond itálica con la estrella celeste (como en el bordado)."""
    f = fuente("garamond_i", 110, 500)
    partes = [texto("so f", f, NOCHE), texto("★", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 74), (150, 196, 232)),
              texto("cking close.", f, NOCHE)]
    h = max(p.shape[0] for p in partes); w = sum(p.shape[1] for p in partes) - 16
    out = np.zeros((h, w, 4), np.uint8); x = 0
    for i, p in enumerate(partes):
        dy = int(h * 0.36) if i == 1 else 0
        hh, ww = p.shape[:2]; hh = min(hh, h - dy)
        sub = out[dy:dy + hh, x:x + ww]; al = p[:hh, ..., 3:4] / 255.0
        sub[..., :3] = (sub[..., :3] * (1 - al) + p[:hh, ..., :3] * al).astype(np.uint8); sub[..., 3] = np.maximum(sub[..., 3], p[:hh, ..., 3])
        x += ww - 8
    return out


def marca_web():
    """El ROCCÉ espaciado de la cabecera de rocce.shop (Garamond, letras separadas), en azul noche."""
    return texto("ROCCÉ", fuente("garamond", 120, 500), NOCHE, tracking=38)


def lienzo(): a = np.empty((H, W, 3), np.uint8); a[:] = FONDO; return a


if __name__ == "__main__":
    salida = sys.argv[1]
    obs = objetos()
    orden = [o for o in obs if o[0] != "logo"]
    enc = Codificador(salida, crf=16)
    bordes = EVENTOS + [LLEGA]
    logo = obs[0][1]; mw = marca_web()
    ult = None
    for i in range(len(bordes) - 1):
        cap = orden[i % len(orden)][1]
        for f in range(bordes[i], bordes[i + 1]):
            a = lienzo(); pegar(a, cap, 540, CY); a = etiqueta_album(a, TRACK, color=NOCHE)
            enc.poner(grano(a, 1.2, f))
    for f in range(LLEGA, FIN):
        a = lienzo()
        fase = sum(1 for p in PARPADEO if f >= p)
        if f >= PARPADEO[-1]:
            pegar(a, logo, 540, CY - 70, escala=0.62); pegar(a, mw, 540, CY + 190)      # queda la firma: logo + ROCCÉ
        elif fase % 2 == 1:
            pegar(a, mw, 540, CY)
        else:
            esc = 1.0 + 0.04 * (1 - suave((f - LLEGA) / 6)) if f < LLEGA + 6 else 1.0
            pegar(a, logo, 540, CY, escala=esc)
        a = etiqueta_album(a, TRACK, color=NOCHE)
        a = grano(a, 1.2, f); enc.poner(a); ult = a
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, FIN + k))
    N = FIN + N_CIERRE

    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF)[: int((FIN / FPS + 0.3) * SR)]
    nf = int(0.45 * SR); mus[-nf:] *= np.linspace(1, 0, nf)[:, None]
    est[: len(mus)] += mus * 0.9
    x = np.zeros(len(est))
    t_c = FIN / FPS
    golpe(x, t_c, g=0.4, f0=50, caida=0.8)
    brillo(x, t_c + 0.4, g=0.08, dur=1.6)
    colchon(x, t_c - 0.3, dur, [110.0, 164.81, 220.0, 277.18, 329.63], g=0.24, ataque=0.4, suelta=0.9)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(objetos=[o[0] for o in obs], sonoridad=m), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, m)
