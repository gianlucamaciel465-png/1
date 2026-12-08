# Cierre de precio común de los anuncios v02 (08/12/2026): FOUNDERS PRIVÉE → −25% → $65.000 tachado → $48.750 → remera + placa
# · envío gratis → rocce.shop. Mismo diseño que el CTA de FOMO_04 (el que le encantó a Gianluca), sin «Black Friday».
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
from comun import W, H, fuente, capa_texto, pegar, suave

# ---------- textos del cierre ----------
GRIS = (214, 214, 214)
T_FP = capa_texto(["FOUNDERS PRIVÉE"], "disp_xb", 76, track=3)
T_PCT = capa_texto(["−25%"], "disp_xb", 220)
T_PRE = capa_texto(["$48.750"], "disp_xb", 132)
T_INC = capa_texto(["REMERA + PLACA · ENVÍO GRATIS"], "inter_sb", 38, track=2)
T_WEB = capa_texto(["rocce.shop"], "inter_sb", 50)


def precios(size_ant, size_pre, k_tach):
    """una línea: «$65.000» gris tachado (la raya se dibuja desde k_tach) + «$48.750» grande; centrada."""
    fa, fp = fuente("inter_sb", size_ant), fuente("disp_xb", size_pre)
    wa, wp, gap = fa.getlength("$65.000"), fp.getlength("$48.750"), int(size_pre * 0.28)
    x0 = (W - (wa + gap + wp)) / 2
    asc_p = fp.getmetrics()[0]; asc_a = fa.getmetrics()[0]
    ya = 12 + asc_p - asc_a                       # misma línea de base
    cache = {}

    def capa(k):
        p = round(min(max((k - k_tach) / 5, 0), 1), 2)
        if p not in cache:
            im = Image.new("RGBA", (W, int(size_pre * 1.4) + 24), (0, 0, 0, 0))
            sm = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sm)
            ds.text((x0, ya + 3), "$65.000", font=fa, fill=255); ds.text((x0 + wa + gap, 15), "$48.750", font=fp, fill=255)
            sm = sm.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55))
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(sm); im = Image.alpha_composite(im, sh)
            d = ImageDraw.Draw(im)
            d.text((x0, ya), "$65.000", font=fa, fill=GRIS + (255,))
            d.text((x0 + wa + gap, 12), "$48.750", font=fp, fill=(255, 255, 255, 255))
            if p > 0:
                yy = ya + asc_a * 0.62
                d.line([(x0 - 5, yy), (x0 - 5 + (wa + 10) * p, yy)], fill=(235, 70, 70, 255), width=max(5, size_ant // 11))
            cache[p] = (im, d, x0 + wa + gap)
        return cache[p][0]

    def con_nuevo(k, alfa_nuevo):
        base = capa(k).copy()
        if alfa_nuevo < 1:
            # el precio nuevo entra después: se borra con transparencia proporcional
            a = np.asarray(base).copy()
            xn = int(x0 + wa + gap - 8)
            a[:, xn:, 3] = (a[:, xn:, 3] * alfa_nuevo).astype(np.uint8)
            base = Image.fromarray(a, "RGBA")
        return base
    return con_nuevo


P_ALTO = precios(68, 128, 14)
P_COMP = precios(58, 112, 14)


def pop(k, dur=5, desde=1.25):
    return 1.0 if k >= dur else desde + (1 - desde) * suave(k / dur)


def pegar_esc(a, capa, y, esc=1.0, alfa=1.0):
    if alfa <= 0:
        return
    if esc != 1.0:
        w, h = capa.size
        c2 = capa.resize((max(1, int(w * esc)), max(1, int(h * esc))), Image.LANCZOS)
        pegar(a, c2, (W - c2.size[0]) / 2, y - (c2.size[1] - h) / 2, alfa)
    else:
        pegar(a, capa, 0, y, alfa)


def bloque(a, k, y0, compacto=False):
    """Precio por etapas: FOUNDERS PRIVÉE → −25% (con la voz) → $65.000 → tachado → $48.750 → incluye → web."""
    if compacto:
        ys = dict(fp=y0, pct=y0 + 64, pre=y0 + 268, inc=y0 + 418); pct, pp, tf = T_PCT_C, P_COMP, T_FP_C
    else:
        ys = dict(fp=y0, pct=y0 + 82, pre=y0 + 330, inc=y0 + 492); pct, pp, tf = T_PCT, P_ALTO, T_FP
    pegar(a, tf, 0, ys["fp"], alfa=suave(k / 4))
    pegar_esc(a, pct, ys["pct"], esc=pop(k - 5, 5, 1.3), alfa=suave((k - 5) / 3))
    pegar(a, pp(k, suave((k - 22) / 3)), 0, ys["pre"], alfa=suave((k - 9) / 4))
    pegar(a, T_INC_WEB if compacto else T_INC, 0, ys["inc"], alfa=suave((k - 30) / 4))
    if not compacto:
        pegar(a, T_WEB, 0, ys["inc"] + 52, alfa=suave((k - 34) / 4))


T_PCT_C = capa_texto(["−25%"], "disp_xb", 180)
T_FP_C = capa_texto(["FOUNDERS PRIVÉE"], "disp_xb", 64, track=3)
T_INC_WEB = capa_texto(["REMERA + PLACA · ENVÍO GRATIS · rocce.shop"], "inter_sb", 34, track=1)


def oscurecer(a, y1, y2, g):
    """oscurece de arriba (g) a y2 (0), con meseta hasta y1."""
    yy = np.arange(a.shape[0])[:, None, None].astype(np.float32)
    m = np.clip((y2 - yy) / max(1, (y2 - y1)), 0, 1) * g
    return (a.astype(np.float32) * (1 - m)).astype(np.uint8)


