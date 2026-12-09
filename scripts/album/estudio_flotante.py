# Álbum Roccé · Track 04 (09/12/2026): cuadro inicial para Higgsfield. Estudio vacío generado (gpt_image_2_6, 0,75 créditos)
# + la remera blanca REAL recortada de PRODUCTO/blanca_frente_estudio.jpg, flotando, con sombra en el piso.
# La prenda no se genera: el video de Higgsfield solo le da movimiento. Uso: python3 estudio_flotante.py SALIDA.png
import sys, os
import numpy as np, cv2
from PIL import Image
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
T = os.path.join(RAIZ, "TRABAJO/ads3/t04")
W, H = 1080, 1920


def remera_rgba(ancho, ang=-3.0):
    a = np.array(Image.open(os.path.join(T, "blanca_frente_estudio.png"))).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    # la foto está subexpuesta (la remera blanca se ve gris): niveles para que lo más claro de la tela quede en ~242
    p = np.percentile(rgb[al > 200].mean(axis=1), 92)
    rgb = np.clip(rgb * (242.0 / p), 0, 255)
    # leve calidez para que la luz coincida con el estudio (ventana de luz cálida)
    rgb = rgb * np.array([1.012, 1.0, 0.975])
    a = np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8)
    ys, xs = np.nonzero(al > 10); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = ancho / a.shape[1]
    a = cv2.resize(a, (ancho, int(a.shape[0] * s)), interpolation=cv2.INTER_AREA)
    h, w = a.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))


def componer(fondo_png, ancho=780, cy=860, sombra_y=1560):
    f = np.array(Image.open(fondo_png).convert("RGB"))
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    # sombra suave en el piso
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (540, sombra_y), (int(ancho * 0.42), 46), 0, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 38)
    f = f * (1 - 0.30 * sh[..., None])
    r = remera_rgba(ancho).astype(np.float32)
    h, w = r.shape[:2]
    x0, y0 = 540 - w // 2, cy - h // 2
    al = r[..., 3:4] / 255.0
    f[y0:y0 + h, x0:x0 + w] = f[y0:y0 + h, x0:x0 + w] * (1 - al) + r[..., :3] * al
    return np.clip(f, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    Image.fromarray(componer(os.path.join(T, "estudio_a.png"))).save(sys.argv[1])
