# Álbum Roccé · Track 01 v03 (10/12/2026): recortes sin fondo para el objeto del centro.
# Pedido de Gianluca (10/12 11:21 UTC): «hacé las fotos más llamativas, podés agregar otras fotos que tengan que ver con
# Roccé, hacelas más grandes y sacale el fondo a las imágenes que pongas».
# Paso 1 (python del sistema):  python3 scripts/album/recortes_01.py exportar   → TRABAJO/ads3/t01/in/*.png (sRGB)
# Paso 2 (rembg, isnet-general-use, entorno aparte): /tmp/rb/bin/python scripts/album/recortes_01.py fondo
# Paso 3 (python del sistema):  python3 scripts/album/recortes_01.py bordados → recortes de bordado por máscara (sin IA)
# Paso 4 (python del sistema):  python3 scripts/album/recortes_01.py frente   → arregla la blanca de frente: rembg se
#   comía la manga izquierda (blanco sobre el reflejo de la ventana). GrabCut con la máscara de rembg espejada por el
#   eje del cuello como «probable prenda» la recupera → t01/out/blanca_frente_estudio_gc.png
import sys, os
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
T01 = os.path.join(RAIZ, "TRABAJO/ads3/t01")
FOTOS = ["blanca_espalda_estudio", "blanca_frente_estudio", "negra_espalda_estudio", "negra_frente_arena_F266ACD9",
         "blanca_negra_espalda_playa", "blanca_puesta_espalda_balcon_playa", "blanca_puesta_frente_detalle_mar",
         "blanca_espalda_rocas_espuma", "detras_escena_negra_puesta_fotografia_blanca_rocas"]

if __name__ == "__main__" and sys.argv[1] == "exportar":
    sys.path.insert(0, os.path.dirname(__file__))
    from la_web import foto_producto
    from PIL import Image
    for f in FOTOS:
        im = Image.fromarray(foto_producto(f)); im.thumbnail((2000, 2000)); im.save(os.path.join(T01, "in", f + ".png"))
        print("exportada", f, im.size)

if __name__ == "__main__" and sys.argv[1] == "fondo":
    from rembg import remove, new_session
    from PIL import Image
    ses = new_session("isnet-general-use")
    for f in FOTOS:
        im = Image.open(os.path.join(T01, "in", f + ".png")).convert("RGB")
        out = remove(im, session=ses, post_process_mask=True)
        out.save(os.path.join(T01, "out", f + ".png")); print("sin fondo", f)

if __name__ == "__main__" and sys.argv[1] == "bordados":
    # bordados reales sin la tela: la máscara de cada pieza (la misma de «De cerca») recorta los píxeles de la foto
    sys.path.insert(0, os.path.dirname(__file__))
    import numpy as np, cv2
    from PIL import Image
    import de_cerca
    os.makedirs(os.path.join(T01, "bord"), exist_ok=True)

    def guardar(nombre, img, m):
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        al = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.4)
        ys, xs = np.nonzero(al > 8)
        y0, y1, x0, x1 = max(0, ys.min() - 6), ys.max() + 7, max(0, xs.min() - 6), xs.max() + 7
        rgba = np.dstack([img[y0:y1, x0:x1], np.clip(al[y0:y1, x0:x1], 0, 255).astype(np.uint8)])
        Image.fromarray(rgba).save(os.path.join(T01, "bord", nombre + ".png")); print("bordado", nombre, rgba.shape)

    MF = de_cerca.macro_frente()
    todo = np.zeros(MF.img.shape[:2], np.uint8)
    for n, B in MF.B.items(): todo |= (B.m > 0).astype(np.uint8) * 255
    guardar("pecho_bordado", MF.img, todo)
    # estrella: la máscara por umbral sale escalonada (croma JPEG a media resolución); se rehace suavizando B−R
    e = (MF.B["estrella"].m > 0).astype(np.uint8)
    ys, xs = np.nonzero(e); y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
    x = MF.img[y0:y1, x0:x1].astype(np.float32)
    br = cv2.GaussianBlur(x[..., 2] - x[..., 0], (0, 0), 2.5)
    tela = np.median(br[:8]); pico = np.percentile(br, 99)
    m = (br > tela + 0.5 * (pico - tela)).astype(np.uint8) * 255
    n_, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    est = np.zeros(MF.img.shape[:2], np.uint8); est[y0:y1, x0:x1] = (lab == k).astype(np.uint8) * 255
    guardar("estrella_bordada", MF.img, est)
    ME = de_cerca.macro_espalda(700, 3300)          # más ancho: con 950–2750 la cursiva perdía la última «e» de Privée
    # solo las letras ROCCÉ: en la remera puesta la cursiva da la vuelta al costado y la última «e» de Privée no se ve
    guardar("espalda_rocce", ME.img, (ME.B["rocce"].m > 0).astype(np.uint8) * 255)

if __name__ == "__main__" and sys.argv[1] == "frente":
    import numpy as np, cv2
    from PIL import Image
    f = "blanca_frente_estudio"
    img = np.array(Image.open(os.path.join(T01, "in", f + ".png")).convert("RGB"))
    r = (np.array(Image.open(os.path.join(T01, "out", f + ".png")))[..., 3] > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(r); r = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    banda = img.mean(2)[380:470, 450:850]; cx = 450 + int(np.median(np.nonzero(banda < 90)[1]))   # etiqueta del cuello
    xs = 2 * cx - np.arange(r.shape[1]); ok = (xs >= 0) & (xs < r.shape[1])
    esp = np.zeros_like(r); esp[:, ok] = r[:, xs[ok]]
    union = np.maximum(r, esp)
    m = np.full(r.shape, cv2.GC_BGD, np.uint8)
    m[cv2.dilate(union, np.ones((81, 81), np.uint8)) > 0] = cv2.GC_PR_BGD
    m[union > 0] = cv2.GC_PR_FGD
    m[cv2.erode(r, np.ones((31, 31), np.uint8)) > 0] = cv2.GC_FGD
    cv2.grabCut(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    g = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(g); g = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    al = (cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.2) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([img, al])).save(os.path.join(T01, "out", f + "_gc.png"))
    print("eje del cuello", cx, "px prenda", int(g.sum()), "(rembg", int(r.sum()), ")")
