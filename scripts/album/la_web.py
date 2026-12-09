# Álbum Roccé · Track 07 «La web» (09/12/2026). Referencia de Gianluca: Reel DfNgm-jN_uz (fotos que se apilan en collage
# sobre fondo blanco entre capas de un texto grande, y se van sacando hasta dejar solo el texto). Su indicación: «mostrá de
# manera indirecta nuestra web sin decir nada». El texto es la frase del pie de rocce.shop, «Give history your name.», con
# su tipografía; las piezas son recortes reales de la web (cabecera, precio, talles, «Agregar al carrito», placa, registro)
# mezclados con fotos del producto. Lo último que se va es «Agregar al carrito». Tiempos y música de la referencia.
# Uso: python3 scripts/album/la_web.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDfNgm-jN_uz.mp4")
WEB = os.path.join(RAIZ, "TRABAJO/ads3/web/producto_full.png")
SRC = os.path.join(RAIZ, "TRABAJO/ads3/src")
TRACK = 7
# recortes de la página de producto (captura de iPhone 13, 3×, 09/12): (x0, y0, x1, y1)
RECORTES_WEB = {"cabecera": (0, 0, 1170, 190), "portada": (0, 190, 1170, 2000), "barra": (0, 2030, 1170, 2220),
                "titulo": (0, 3830, 1170, 4190), "precio": (0, 4300, 1170, 4560), "talles": (0, 4980, 1170, 5250),
                "carrito": (0, 5290, 1170, 5470), "envio": (0, 5640, 1170, 5745), "placa": (0, 5935, 1170, 6040),
                "numero": (0, 6040, 1170, 6140), "pie": (0, 16780, 1170, 17090)}
FOTOS = ["blanca_espalda_estudio", "blanca_espalda_roca_ola", "blanca_espalda_rocas_espuma", "blanca_frente_detalle_estampado",
         "blanca_frente_estudio", "blanca_negra_espalda_playa", "blanca_negra_espalda_playa_2", "blanca_puesta_espalda_balcon_playa",
         "blanca_puesta_frente_detalle_mar", "detras_escena_blanca_rocas_mar", "negra_espalda_estudio", "negra_frente_detalle_estampado",
         "negra_frente_playa", "negra_frente_playa_2", "negra_espalda_arena_DFDC5DED", "negra_frente_arena_F266ACD9"]
CUADROS = ["b", "c", "t2", "aa", "k2", "t5", "u", "z", "a2"]
# eventos de la referencia (cuadros donde cambia la imagen): 36 altas y 24 bajas; el texto queda solo desde el 244
ALTAS = [3, 5, 7, 10, 13, 15, 18, 21, 24, 26, 29, 32, 35, 37, 40, 42, 43, 48, 51, 54, 56, 59, 62, 65, 67, 70, 73, 76, 80, 85,
         89, 95, 101, 107, 114, 123]
BAJAS = [127, 130, 133, 135, 138, 141, 144, 146, 149, 152, 155, 160, 162, 171, 182, 185, 187, 193, 196, 205, 211, 234, 239, 244]
FIN_REF = 274
N_CIERRE = 78
AZUL_TXT = NOCHE


def foto_producto(nombre):
    from PIL import ImageCms
    import io
    p = os.path.join(RAIZ, "PRODUCTO", nombre + (".png" if "_" in nombre and nombre.split("_")[-1].isupper() else ".jpg"))
    if not os.path.exists(p): p = p.replace(".jpg", ".png")
    im = Image.open(p); icc = im.info.get("icc_profile"); im = im.convert("RGB")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
    return np.array(im)


def tarjeta(img, ancho):
    """Pieza del collage: imagen escalada con un borde de 1 px muy suave (las tiras blancas de la web no se pierden)."""
    h, w = img.shape[:2]
    s = ancho / w
    im = cv2.resize(img, (int(ancho), int(h * s)), interpolation=cv2.INTER_AREA)
    cv2.rectangle(im, (0, 0), (im.shape[1] - 1, im.shape[0] - 1), (226, 226, 222), 1)
    return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])


def sombra_de(capa):
    sh = np.zeros((capa.shape[0] + 60, capa.shape[1] + 60, 4), np.uint8)
    sh[30:-30, 30:-30, 3] = 60
    return cv2.GaussianBlur(sh, (0, 0), 14)


def piezas():
    web = np.array(Image.open(WEB).convert("RGB"))
    r = np.random.default_rng(9)
    lista = []
    for k, (x0, y0, x1, y1) in RECORTES_WEB.items():
        lista.append(("web", k, web[y0:y1, x0:x1]))
    for f in FOTOS: lista.append(("foto", f, foto_producto(f)))
    for c in CUADROS:
        img = np.array(Image.open(os.path.join(SRC, f"{c}.png")).convert("RGB"))
        lista.append(("cuadro", c, neutralizar(img) if c in NEUTRO_SRC else img))
    # orden de alta: mezclado, con «precio» y «carrito» entre las últimas en entrar y las últimas en irse
    especiales = [p for p in lista if p[1] in ("precio", "carrito")]
    resto = [p for p in lista if p[1] not in ("precio", "carrito")]
    r.shuffle(resto)
    resto = resto[: len(ALTAS) - 2]
    orden = resto[:-3] + [especiales[0]] + resto[-3:-1] + [especiales[1]] + resto[-1:]
    out = []
    for i, (tipo, k, img) in enumerate(orden):
        if tipo == "web":
            ancho = r.uniform(500, 620) if img.shape[1] / img.shape[0] > 3 else r.uniform(360, 440)
        else:
            ancho = r.uniform(320, 430) if img.shape[0] >= img.shape[1] else r.uniform(400, 500)
        cap = tarjeta(img, ancho)
        hh, ww = cap.shape[:2]
        cx = r.uniform(40 + ww / 2, W - 40 - ww / 2)
        lo, hi = 340 + hh / 2, 1195 - hh / 2           # todo el collage dentro de la zona segura (y 300–1200; Roma, 10/12)
        cy = r.uniform(lo, hi) if lo < hi else (340 + 1195) / 2
        arriba = r.random() < 0.42 or k in ("precio", "carrito")
        out.append(dict(k=k, capa=cap, sombra=sombra_de(cap), cx=cx, cy=cy, arriba=arriba, alta=ALTAS[i]))
    # bajas: 24 eventos para 36 piezas; las dos especiales se van al final (carrito la última)
    idx = [i for i, p in enumerate(out) if p["k"] not in ("precio", "carrito")]
    r.shuffle(idx)
    grupos = []
    dobles = len(out) - len(BAJAS)          # cuántos eventos sacan dos piezas
    q = 0
    for e in range(len(BAJAS) - 2):
        n = 2 if e < dobles else 1
        grupos.append(idx[q:q + n]); q += n
    grupos.append(idx[q:] + [next(i for i, p in enumerate(out) if p["k"] == "precio")])
    grupos.append([next(i for i, p in enumerate(out) if p["k"] == "carrito")])
    for e, g in enumerate(grupos):
        for i in g: out[i]["baja"] = BAJAS[e]
    return out


def capa_texto_pie():
    """«Give / history / your / name.» como en el pie de rocce.shop: Garamond redonda y la segunda mitad en itálica."""
    lineas = [("Give", "garamond"), ("history", "garamond"), ("your", "garamond_i"), ("name.", "garamond_i")]
    capas = [texto(t, fuente(f, 215, 500), AZUL_TXT) for t, f in lineas]
    return capas


if __name__ == "__main__":
    salida = sys.argv[1]
    ps = piezas()
    lineas = capa_texto_pie()
    ys = [490, 685, 880, 1075]
    enc = Codificador(salida, crf=16)
    ult = None
    for f in range(FIN_REF):
        a = np.empty((H, W, 3), np.uint8); a[:] = BLANCO_ROTO
        vivas = [p for p in ps if p["alta"] <= f < p.get("baja", 10 ** 6)]
        for p in vivas:
            if not p["arriba"]:
                pegar(a, p["sombra"], p["cx"], p["cy"] + 8); pegar(a, p["capa"], p["cx"], p["cy"])
        for c, y in zip(lineas, ys): pegar(a, c, 540, y)
        for p in vivas:
            if p["arriba"]:
                pegar(a, p["sombra"], p["cx"], p["cy"] + 8); pegar(a, p["capa"], p["cx"], p["cy"])
        a = etiqueta_album(a, TRACK, color=NOCHE)
        a = grano(a, 1.5, f); enc.poner(a); ult = a
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, FIN_REF + k))
    N = FIN_REF + N_CIERRE

    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF)
    nf = int(0.3 * SR); mus[-nf:] *= np.linspace(1, 0, nf)[:, None]
    est[: len(mus)] += mus * 0.9
    x = np.zeros(len(est))
    t_c = FIN_REF / FPS
    golpe(x, t_c, g=0.4, f0=50, caida=0.8)
    brillo(x, t_c + 0.4, g=0.08, dur=1.6)
    colchon(x, t_c - 0.3, dur, [110.0, 164.81, 220.0, 277.18, 329.63], g=0.24, ataque=0.4, suelta=0.9)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(piezas=[(p["k"], p["alta"], p.get("baja")) for p in ps], sonoridad=m), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, m)
