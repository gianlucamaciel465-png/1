"""Borra el texto «capital.com» del cartel detrás de la red en D6 (Copa Davis, 6,40–7,40 s).
- Seguimiento por plantilla (con variantes desenfocadas en horizontal, por el barrido de cámara) en una ventana
  alrededor de la posición anterior.
- Máscara = las letras de la plantilla (cuadro nítido de 6,40 s) llevadas a la posición seguida y dilatadas; así la cinta
  blanca de la red, que pasa justo debajo, no entra en la máscara.
- Relleno = el color del cartel de los 4 renglones de arriba de las letras, columna por columna (suavizado), con borde
  difuminado. Probado sobre la fuente a 1080×1920 (sin recorte)."""
import numpy as np, cv2

CAJA0 = (938, 958, 1020, 981)   # plantilla: «capital.com» en la fuente a 6,40 s (x0, y0, x1, y1), medida a 1080

class BorraCapital:
    def __init__(self, plantilla_rgb):
        g = cv2.cvtColor(plantilla_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
        self.plantillas = [g] + [cv2.blur(g, (k, 1)) for k in (5, 9, 15)]
        self.th, self.tw = g.shape
        letras = (g > np.median(g) + 30).astype(np.uint8)
        self.m0 = letras
        self.pos = (CAJA0[0], CAJA0[1])
        self.registro = []

    def __call__(self, a):
        H_, W_ = a.shape[:2]
        gris = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
        px, py = self.pos
        x0, y0 = max(0, px - 90), max(0, py - 50)
        x1, y1 = min(W_, px + self.tw + 90), min(H_, py + self.th + 50)
        ven = gris[y0:y1, x0:x1]
        mejor = (-1.0, None)
        for p in self.plantillas:
            r = cv2.matchTemplate(ven, p, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > mejor[0]: mejor = (mx, (x0 + loc[0], y0 + loc[1]))
        puntaje, loc = mejor
        if puntaje >= 0.45: self.pos = loc
        px, py = self.pos
        self.registro.append((round(float(puntaje), 3), int(px), int(py)))
        # máscara de letras en la posición seguida, dilatada (más en horizontal por el desenfoque de barrido)
        m = 8
        mask = np.zeros((self.th + 2 * m, self.tw + 2 * m), np.uint8)
        mask[m:m + self.th, m:m + self.tw] = self.m0
        mask = cv2.dilate(mask, np.ones((5, 11), np.uint8)).astype(np.float32)
        alfa = np.clip(cv2.GaussianBlur(mask, (0, 0), 1.5) * 1.6, 0, 1)
        bx0, by0 = px - m, py - m
        # color del cartel: renglones py-7..py-4 sobre cada columna, suavizado en horizontal
        arriba = a[py - 7:py - 3, bx0:bx0 + self.tw + 2 * m].astype(np.float32).mean(0)
        arriba = cv2.blur(arriba[None], (9, 1))[0]
        relleno = np.repeat(arriba[None], self.th + 2 * m, 0)
        zona = a[by0:by0 + self.th + 2 * m, bx0:bx0 + self.tw + 2 * m].astype(np.float32)
        a = a.copy()
        a[by0:by0 + self.th + 2 * m, bx0:bx0 + self.tw + 2 * m] = (zona * (1 - alfa[..., None]) + relleno * alfa[..., None]).astype(np.uint8)
        return a
