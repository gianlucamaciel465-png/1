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


T01 = os.path.join(RAIZ, "TRABAJO/ads3/t01")          # recortes sin fondo (scripts/album/recortes_01.py)
CAJA = (880, 1000)                                    # ancho y alto máximos del objeto (v03: más grande, sin fondo)


def recorte(ruta, ganancia=1.0, limpiar=True, neutro=False, quitar=None):
    """RGBA sin fondo, recortado a su contenido. ganancia='auto': la zona clara de la prenda llega a ~244 (las fotos de
    estudio están subexpuestas). limpiar: deja solo la pieza más grande (rembg suelta restos chicos)."""
    a = np.array(Image.open(ruta).convert("RGBA"))
    al = a[..., 3].copy()
    if limpiar:
        n, lab, st, _ = cv2.connectedComponentsWithStats((al > 128).astype(np.uint8))
        if n > 2:
            k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
            cerca = cv2.dilate((lab == k).astype(np.uint8), np.ones((15, 15), np.uint8))
            al = (al * cerca).astype(np.uint8)
    corte = {"arriba": (al[0] > 128).sum(), "abajo": (al[-1] > 128).sum(),
             "izq": (al[:, 0] > 128).sum(), "der": (al[:, -1] > 128).sum()}
    ys, xs = np.nonzero(al > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(); al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if quitar is not None:
        # v06 (Roma, ronda 4): las piernas que la foto corta se sacan con un polígono fundido, sin dejar mancha gris
        pol = np.zeros(al.shape, np.uint8); cv2.fillPoly(pol, [np.array(quitar, np.int32)], 1)
        al = al * (1 - cv2.GaussianBlur(pol.astype(np.float32), (0, 0), 8))
        # v07 (Roma, ronda 5): el costado derecho quedaba como una recta vertical (x≈1150). Se funde hacia la derecha
        # desde x 1010 hasta 1150, solo debajo del hombro (y 780→900 entra de a poco)
        yy, xx = np.mgrid[0:al.shape[0], 0:al.shape[1]].astype(np.float32)
        ss = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
        al = (al * (1 - ss((yy - 780) / 120) * ss((xx - 1010) / 140))).astype(np.uint8)
        ys, xs = np.nonzero(al > 8)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(); al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    else:
        al = fundir_cortes(al, [k for k, v in corte.items() if v > 300])   # solo cuerpos cortados, no puntas de manga
    rgb = a[..., :3].astype(np.float32)
    if limpiar:
        # v07: rembg deja un borde fino del fondo (roca oscura) alrededor de la blanca. Se achica el alfa 2 px y el
        # borde semitransparente toma el color de la tela de adentro, así no queda un contorno oscuro
        al = cv2.erode(al, np.ones((5, 5), np.uint8))
        nucleo = (al > 235).astype(np.float32)
        den = cv2.GaussianBlur(nucleo, (0, 0), 3)
        num = cv2.GaussianBlur(rgb * nucleo[..., None], (0, 0), 3)
        borde = (al <= 235) & (den > 0.02)
        rgb[borde] = (num / np.maximum(den, 1e-4)[..., None])[borde]
    if neutro:
        rgb = neutro_por_tonos(rgb, al)
    if ganancia == "auto":
        l = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[al > 200]
        ganancia = min(1.6, 244.0 / max(1.0, np.percentile(l, 99)))
    rgb = np.clip(rgb * ganancia, 0, 255)
    return np.dstack([rgb.astype(np.uint8), al])


def cursiva_celeste(rgb, tela):
    """Máscara de la cursiva celeste: B−R por encima de la dominante de su mismo tono (base relativa por luminancia,
    como realzar_celeste del 02), dilatada para que el balance no la toque."""
    lum = rgb.mean(2); d = rgb[..., 2] - rgb[..., 0]
    bordes = np.percentile(lum[tela], np.linspace(0, 100, 13)); base = np.zeros_like(lum)
    idx = np.clip(np.searchsorted(bordes, lum) - 1, 0, 11)
    for k in range(12):
        sel = tela & (idx == k)
        if sel.sum() > 50: base[idx == k] = np.median(d[sel])
    cur = ((d - base) > 14) & tela
    cur = cv2.dilate(cur.astype(np.uint8), np.ones((7, 7), np.uint8))
    # v08 (Roma, ronda 6): manchitas azuladas del borde y del ruedo pasaban por cursiva y quedaban sin balancear.
    # La cursiva es un bloque grande: se descartan los pedazos de menos de 3000 px
    n, lab, st, _ = cv2.connectedComponentsWithStats(cur)
    grandes = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 3000])
    return grandes


def neutro_por_tonos(rgb, al):
    """v07 (Roma, ronda 5): la blanca en las rocas seguía celeste plateada en los pliegues porque el balance de v06
    miraba solo el 25 % más claro. Ahora se corrige por tramos de luminancia (12), con la tela sin color: sin cursiva,
    sin piel ni rocas (croma alto) y sin la remera negra (luminancia baja)."""
    lum = rgb.mean(2); cro = rgb.max(2) - rgb.min(2)
    tela0 = (al > 200) & (lum > 70) & (cro < 60)
    cur = cursiva_celeste(rgb, tela0)
    tela = tela0 & ~cur
    qs = np.percentile(lum[tela], np.linspace(1, 99.5, 13)); cen, gan = [], []
    for k in range(12):
        sel = tela & (lum >= qs[k]) & (lum < qs[k + 1])
        if sel.sum() < 200: continue
        med = np.array([rgb[..., i][sel].mean() for i in range(3)])
        cen.append(lum[sel].mean()); gan.append(med.mean() / med)
    cen = np.array(cen); gan = np.array(gan)
    g = np.dstack([np.interp(lum, cen, gan[:, i]) for i in range(3)])            # ganancia según el tono del píxel
    g_top = gan[-1]
    w = np.clip((lum - 50) / 40, 0, 1) * np.clip((75 - cro) / 30, 0, 1)
    w *= 1 - cv2.GaussianBlur(cur.astype(np.float32), (0, 0), 2)
    w = w[..., None]
    return rgb * (w * g + (1 - w) * g_top)


def fundir_cortes(al, lados, frac=0.22):
    """v05: donde la foto corta a la persona (borde recto del cuadro original), el alfa se funde al blanco en el 22 %
    del objeto en lugar de terminar en una línea recta (piernas cortadas en detras_escena, cintura en puesta_espalda)."""
    if not lados: return al
    h, w = al.shape; f = np.ones((h, w), np.float32)
    def rampa(n):
        t = np.linspace(0, 1, n, dtype=np.float32); return t * t * (3 - 2 * t)
    for lado in lados:
        if lado in ("abajo", "arriba"):
            n = int(h * frac); r = rampa(n)
            if lado == "abajo": f[h - n:, :] *= r[::-1, None]
            else: f[:n, :] *= r[:, None]
        else:
            n = int(w * frac); r = rampa(n)
            if lado == "der": f[:, w - n:] *= r[None, ::-1]
            else: f[:, :n] *= r[None, :]
    return (al * f).astype(np.uint8)


def encajar(rgba, caja=CAJA):
    h, w = rgba.shape[:2]
    s = min(caja[0] / w, caja[1] / h)
    return cv2.resize(rgba, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)


def con_sombra(rgba, dy=26, sigma=22, fuerza=0.20):
    """Sombra suave abajo: el recorte se apoya en el blanco en lugar de flotar plano."""
    h, w = rgba.shape[:2]; m = 3 * sigma + dy
    out = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32)
    sh = np.zeros(out.shape[:2], np.float32); sh[m + dy:m + dy + h, m:m + w] = rgba[..., 3] / 255.0
    sh = cv2.GaussianBlur(sh, (0, 0), sigma) * fuerza
    ao = rgba[..., 3:4].astype(np.float32) / 255.0
    obj = np.zeros_like(out); obj[m:m + h, m:m + w, :3] = rgba[..., :3]; obj[m:m + h, m:m + w, 3:] = ao
    a_t = obj[..., 3] + sh * (1 - obj[..., 3])
    rgb = obj[..., :3] * obj[..., 3:4] / np.maximum(a_t[..., None], 1e-4)     # la sombra es negra: solo suma alfa
    return np.dstack([np.clip(rgb, 0, 255), np.clip(a_t * 255, 0, 255)]).astype(np.uint8)


# v06: piernas de detras_escena (coordenadas del recorte a resolución nativa, 1426×1410), medidas sobre una grilla
PIERNAS = [(1150, 880), (1426, 700), (1426, 1410), (850, 1410), (850, 1238), (1000, 1218), (1150, 1192), (1156, 1000)]

# v06 (Roma, ronda 4): orden fijo en lugar de un ciclo. Las fotos se quedan en los tramos largos y las letras pasan rápido;
# detrás de escena una sola vez; «so f★cking close.» y la placa justo antes de que caiga el logo.
# v07 (Roma, ronda 5): las negras (20 % del cuadro oscuro sobre blanco) son los únicos destellos grandes. Antes caían en
# los cuadros 3, 8, 14 y 29: 4 en un segundo. Ahora en 5, 26, 50, 74 y 109: como máximo 2 por segundo.
SECUENCIA = (["placa", "blanca_espalda", "estrella_bordada", "puesta_espalda", "pecho_bordado", "negra_frente",
              "blanca_espalda", "espalda_rocce", "blanca_frente", "estrella_bordada", "frase", "placa"]        # 1 cuadro
             + ["blanca_frente", "estrella_bordada", "puesta_espalda", "pecho_bordado", "negra_espalda", "placa",
                "espalda_rocce", "blanca_espalda", "estrella_bordada", "frase", "placa"]                       # 3 cuadros
             + ["negra_frente", "placa", "puesta_espalda", "estrella_bordada", "negra_espalda", "detras_escena",
                "blanca_espalda", "pecho_bordado", "blanca_frente", "puesta_espalda", "negra_frente"]          # 6 cuadros
             + ["frase", "placa"])                                                                              # 10 y 13


def objetos():
    """v03 (10/12, Gianluca: «más llamativas… más grandes… sacale el fondo»): todo recortado sin fondo y grande."""
    O, B = os.path.join(T01, "out"), os.path.join(T01, "bord")
    obs = []
    logo = np.array(Image.open(LOGO).convert("RGB"))
    obs.append(("logo", np.dstack([cv2.resize(logo, (760, 760), interpolation=cv2.INTER_AREA), np.full((760, 760), 255, np.uint8)])))
    pl, _ = placa_rgba(880); obs.append(("placa", con_sombra(pl)))
    lista = [("blanca_espalda", os.path.join(O, "blanca_espalda_estudio.png"), "auto", CAJA),
             ("estrella_bordada", os.path.join(B, "estrella_bordada.png"), 1.0, (430, 430)),
             ("puesta_espalda", os.path.join(O, "blanca_puesta_espalda_balcon_playa.png"), 1.0, CAJA),
             ("negra_frente", os.path.join(O, "negra_frente_arena_F266ACD9.png"), 1.10, CAJA),
             ("pecho_bordado", os.path.join(B, "pecho_bordado.png"), 1.0, (880, 600)),
             ("negra_espalda", os.path.join(O, "negra_espalda_estudio.png"), 1.22, CAJA),
             ("espalda_rocce", os.path.join(B, "espalda_rocce.png"), 1.0, (880, 600)),
             ("blanca_frente", os.path.join(O, "blanca_frente_estudio_gc.png"), "auto", CAJA),   # v07: con manga izq.
             ("detras_escena", os.path.join(O, "detras_escena_negra_puesta_fotografia_blanca_rocas.png"), 1.0, CAJA)]
    # blanca_puesta_frente_detalle_mar quedó afuera: la foto corta la cabeza y el brazo, y el recorte termina en rectas.
    # blanca_espalda_rocas_espuma salió en v08 (Roma, rondas 5 y 6): arrugada sobre roca con cielo, el borde y las sombras
    # azuladas no quedan limpios sin retocar la prenda; la misma remera sobre las rocas sigue en detras_escena
    blancas = {"blanca_espalda", "puesta_espalda", "blanca_frente", "detras_escena"}
    for nombre, ruta, g, caja in lista:
        r = encajar(recorte(ruta, g, limpiar=not nombre.endswith(("bordado", "rocce")), neutro=nombre in blancas,
                            quitar=PIERNAS if nombre == "detras_escena" else None), caja)
        # v06: la blanca sobre fondo blanco pierde el borde; sombra un poco más marcada solo para las blancas
        fz = 0.12 if nombre.endswith(("bordado", "rocce")) else 0.28 if nombre in blancas else 0.20
        obs.append((nombre, con_sombra(r, fuerza=fz)))
    obs.append(("frase", frase_close()))
    return obs


def frase_close():
    """«so f★cking close.» en Garamond itálica con la estrella celeste (como en el bordado)."""
    f = fuente("garamond_i", 150, 500)
    partes = [texto("so f", f, NOCHE), texto("★", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 100), (150, 196, 232)),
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
    return texto("ROCCÉ", fuente("garamond", 160, 500), NOCHE, tracking=50)


def lienzo(): a = np.empty((H, W, 3), np.uint8); a[:] = FONDO; return a


if __name__ == "__main__":
    salida = sys.argv[1]
    obs = objetos()
    dic = dict(obs); assert len(SECUENCIA) == len(EVENTOS)
    orden = [(n, dic[n]) for n in SECUENCIA]
    assert all(a != b for a, b in zip(SECUENCIA, SECUENCIA[1:])), "dos objetos iguales seguidos"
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
            pegar(a, logo, 540, CY - 90, escala=0.62); pegar(a, mw, 540, CY + 250)      # queda la firma: logo + ROCCÉ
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
