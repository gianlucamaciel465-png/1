# Relleno de la frase de los pines (Anton), renglón por renglón sobre su propia máscara.
# Arreglo del 29/11/2026 (revisión de Roma, doc 10): antes el color se pintaba por franjas fijas de y0+i·lh a y0+(i+1)·lh,
# pero el trazo de Anton empieza más abajo que la y del dibujo; el pie de cada renglón caía en la franja del siguiente
# (franja celeste debajo del penúltimo) y el pie del último quedaba sin color (negro: «PRIVILEGIO_»).
import numpy as np
from PIL import Image, ImageDraw


def relleno(size, f, lineas, xs, y0, lh, colores):
    """colores[i] = (c0, c1): degradé de arriba a abajo del trazo real del renglón i.
    Devuelve el relleno RGB (float32) y la máscara booleana de cada renglón."""
    PW, PH = size
    rel = np.zeros((PH, PW, 3), np.float32)
    masks = []
    for i, l in enumerate(lineas):
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).text((xs[i], y0 + i * lh), l, font=f, fill=255)
        a = np.asarray(m) > 0
        ys = np.nonzero(a.any(axis=1))[0]
        ya, yb = int(ys.min()), int(ys.max()) + 1
        t = np.linspace(0, 1, yb - ya, dtype=np.float32)[:, None]
        c0, c1 = (np.asarray(c, np.float32) for c in colores[i])
        banda = np.broadcast_to((c0 * (1 - t) + c1 * t)[:, None, :], (yb - ya, PW, 3))
        sel = a[ya:yb]
        rel[ya:yb][sel] = banda[sel]
        masks.append(a)
    return rel, masks


def control(rgb, masks, capa, celestes):
    """Sobre los píxeles opacos (capa ≥ 250) de cada renglón: cuántos salen negros (máx. canal < 60) y cuántos tienen el
    color de otro renglón (blanco en un renglón celeste: R > 200; celeste en uno blanco: B − R > 30). Los dos deben dar 0."""
    rgb = np.asarray(rgb).astype(np.int32)
    op = np.asarray(capa) >= 250
    out = []
    for i, m in enumerate(masks):
        px = rgb[m & op]
        negros = int((px.max(axis=1) < 60).sum())
        ajenos = int((px[:, 0] > 200).sum()) if i in celestes else int(((px[:, 2] - px[:, 0]) > 30).sum())
        out.append(dict(renglon=i, color="celeste" if i in celestes else "blanco", pixeles=int(len(px)), negros=negros,
                        color_ajeno=ajenos))
    return out
