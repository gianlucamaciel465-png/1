# Creativos para Meta Ads de Roccé (08/12/2026). Gianluca: «5 videos y carruseles de fotos y demás para meta-ads… analizar
# qué hacen otras marcas». Tomas propias únicamente (ORIGINALES y material del 26/11): sin clips de terceros, para que Meta no
# rechace el anuncio por derechos. Helpers copiados de scripts/jornada/marca_j07b.py (MA/MB del 07/12, aprobados por Roma).
# Zona segura: textos entre y 300 y 1200 (Reels tapa 14 % arriba y ~35 % abajo) y dentro del recorte 4:5 central (y 285–1635),
# así la versión de Feed 4:5 sale recortando el 9:16 sin perder nada.
import sys, os
import cv2
from PIL import ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "jornada"))
from historia import *
from marca_comun import TM, neutro_blancos, lila_a_neutro

OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
HLG = {"5325", "5326", "5327", "5333", "5353", "5359", "5361", "3375", "3453", "4530", "4531", "4625", "4627", "4631", "4641"}
CHICAS = HLG
COLOR = {"3453": "colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85",
         "4530": "colorchannelmixer=rr=1.05:gg=1.03:bb=0.92"}
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
CAVEAT = os.path.join(RAIZ, "scripts/fuentes/Caveat[wght].ttf")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
PRECIO, ANTES, DESC = "$48.750", "$65.000", "−25 %"          # ficha rocce.shop/products/founders-privee-2026, 08/12/2026
estado_d = {}


def V(n):
    p = os.path.join(OR, f"IMG_{n}.mov")
    return p if os.path.exists(p) else os.path.join(M26, f"IMG_{n}.mov")


def pre_de(n):
    p = [TM] if n in HLG else []
    if n in COLOR: p.append(COLOR[n])
    return ",".join(p)


def toma(nombre, n, t0, zoom=1.0, cx=0.5, cy=0.5, empuje=1.0, lila=False, durs=None):
    sw, sh = (1080, 1920) if n in CHICAS else (2160, 3840)

    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            cw, ch = int(sw / zoom) // 2 * 2, int(sh / zoom) // 2 * 2
            x = int(max(0, min(sw - cw, cx * sw - cw / 2))); y = int(max(0, min(sh - ch, cy * sh - ch / 2)))
            ow, oh = int(W * empuje) // 2 * 2, int(H * empuje) // 2 * 2
            estado[nombre] = Lector(V(n), t0, ow, oh, crop=f"{cw}:{ch}:{x}:{y}" if zoom != 1.0 else None,
                                    uno_a_uno=False, vf_pre=pre_de(n))
        a = estado[nombre].cuadro()
        if empuje != 1.0:
            dur = durs[nombre]
            z = 1 + (empuje - 1) * suave(min(k, dur) / max(dur, 1))
            oh_, ow_ = a.shape[:2]
            cw, ch = int(ow_ / z), int(oh_ / z)
            x0, y0 = (ow_ - cw) // 2, (oh_ - ch) // 2
            a = cv2.resize(np.ascontiguousarray(a[y0:y0 + ch, x0:x0 + cw]), (W, H), interpolation=cv2.INTER_AREA)
        a = neutro_blancos(a.copy())
        return lila_a_neutro(a) if lila else a
    return f


def desliz(a, dx):
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    b = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    L = int(abs(dx) * 0.9) | 1
    return cv2.blur(b, (L, 1)) if L > 2 else b


def latigo(f, n, d_in, d_out, cuadros=2):
    perfil = [0.30, 0.12] if cuadros == 2 else [0.24]

    def g(c, k):
        a = f(c, k)
        if d_in and k < cuadros:
            return desliz(a, -d_in * perfil[k] * W)
        if d_out and k >= n - cuadros:
            return desliz(a, d_out * perfil[::-1][k - (n - cuadros)] * W)
        return a
    return g


def destello(f, cuadros=(0.55, 0.25)):
    def g(c, k):
        a = f(c, k)
        if k < len(cuadros):
            a = (a.astype(np.float32) * (1 - cuadros[k]) + 255 * cuadros[k]).astype(np.uint8)
        return a
    return g


def oscurecer_arriba(f, y1=1150, g=0.62):
    """degradé oscuro desde arriba hasta y1 (para leer texto blanco sobre cielo, espuma o remera blanca)."""
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    m = 1 - g * np.clip(1 - yy / y1, 0, 1) ** 1.3

    def h(c, k):
        return (f(c, k).astype(np.float32) * m).astype(np.uint8)
    return h


def emoji(ch, alto):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.size[0] * alto / im.size[1]), alto), Image.LANCZOS)


def barra(texto, emo=None, size=64, alfa=0.60, max_w=900):
    """barra tipo Snapchat (su reel «😱Wtf una remera con tela de Jean😱»): franja translúcida y texto blanco centrado."""
    f = fuente("disp_b", size)
    em = emoji(emo, int(size * 1.05)) if emo else None
    gap = 12
    tw = f.getlength(texto) + ((em.size[0] + gap) if em else 0)
    while tw > max_w:
        size -= 1; f = fuente("disp_b", size)
        em = emoji(emo, int(size * 1.05)) if emo else None
        tw = f.getlength(texto) + ((em.size[0] + gap) if em else 0)
    bh = int(size * 1.85)
    img = Image.new("RGBA", (W, bh), (0, 0, 0, int(255 * alfa)))
    d = ImageDraw.Draw(img)
    asc, desc = f.getmetrics()
    x = (W - tw) / 2
    d.text((x, (bh - (asc + desc)) / 2 + 1), texto, font=f, fill=(255, 255, 255, 255))
    if em:
        img.alpha_composite(em, (int(x + f.getlength(texto) + gap), (bh - em.size[1]) // 2))
    return img


def postit(lineas, num=None, size=66, ang=-3.0, papel=(214, 232, 248), tinta=NOCHE, dx=0):
    """nota adhesiva celeste con letra manuscrita (formato «post-it», de los de mejor tasa de acierto en moda según el
    benchmark de Motion 2026). Devuelve una capa W×alto con la nota centrada y girada."""
    f = ImageFont.truetype(CAVEAT, size); f.set_variation_by_axes([700])
    fn = ImageFont.truetype(CAVEAT, int(size * 1.25)); fn.set_variation_by_axes([700])
    lh = int(size * 1.05)
    tw = max(f.getlength(l) for l in lineas)
    pad = 44
    bw = int(max(tw + 2 * pad, 520)); bh = int(pad * 1.6 + lh * len(lineas) + (lh * 1.1 if num else 0))
    nota = Image.new("RGBA", (bw, bh), papel + (255,))
    d = ImageDraw.Draw(nota)
    g = np.linspace(0, 1, bh)[:, None]                                  # leve sombra de papel abajo
    sombra = (np.clip(g - 0.75, 0, 1) * 4 * 18).astype(np.uint8)
    arr = np.array(nota); arr[..., :3] = np.clip(arr[..., :3].astype(int) - sombra[..., None], 0, 255); nota = Image.fromarray(arr)
    d = ImageDraw.Draw(nota)
    d.rectangle([0, 0, bw, 26], fill=tuple(max(0, c - 14) for c in papel) + (255,))   # franja adhesiva
    y = pad * 0.9
    if num:
        d.text((pad, y - 6), num, font=fn, fill=CEL_OSC + (255,)); y += lh * 1.1
    for l in lineas:
        d.text((pad, y), l, font=f, fill=tinta + (255,)); y += lh
    rot = nota.rotate(ang, expand=True, resample=Image.BICUBIC)
    capa = Image.new("RGBA", (W, rot.size[1] + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    a = np.array(rot)[..., 3]
    m = Image.fromarray((a * 0.45).astype(np.uint8))
    sh.paste((0, 0, 0, 255), ((W - rot.size[0]) // 2 + 10 + dx, 40), m)
    capa = Image.alpha_composite(capa, sh.filter(ImageFilter.GaussianBlur(14)))
    capa.alpha_composite(rot, ((W - rot.size[0]) // 2 + dx, 24))
    return capa


CEL_OSC = (46, 104, 168)


def logo_ficha(alto=150, radio=0.12):
    """logo oficial sobre su propio fondo #FEFEFE como ficha de esquinas redondeadas (CLAUDE.md: fondo oscuro, sin versión
    blanca). Radio ≤ 12 %: solo se recorta fondo."""
    lg = Image.open(LOGO).convert("RGBA").resize((alto, alto), Image.LANCZOS)
    m = Image.new("L", (alto, alto), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, alto - 1, alto - 1], radius=int(alto * radio), fill=255)
    lg.putalpha(m)
    return lg


def capa_centro(img_rgba, alto_capa=None):
    alto_capa = alto_capa or img_rgba.size[1]
    c = Image.new("RGBA", (W, alto_capa), (0, 0, 0, 0))
    c.alpha_composite(img_rgba, ((W - img_rgba.size[0]) // 2, (alto_capa - img_rgba.size[1]) // 2))
    return c


def texto_linea(t, fk, size, color=(255, 255, 255), esp=0, sombra=0.75, radio=12, alto=None):
    f = fuente(fk, size)
    tw = sum(f.getlength(ch) for ch in t) + esp * (len(t) - 1)
    asc, desc = f.getmetrics()
    bh = alto or int((asc + desc) * 1.25)
    img = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    x0 = (W - tw) / 2; y = (bh - (asc + desc)) / 2
    for capa_, col, dy in ((sh, (0, 0, 0, int(255 * sombra)), 3), (img, color + (255,), 0)):
        d = ImageDraw.Draw(capa_); x = x0
        for ch in t:
            d.text((x, y + dy), ch, font=f, fill=col); x += f.getlength(ch) + esp
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radio)), img), (x0, x0 + tw, y, asc)


def pastilla(t, size=40, fondo=CEL, tinta=NOCHE, esp=3):
    f = fuente("disp_xb", size)
    tw = sum(f.getlength(ch) for ch in t) + esp * (len(t) - 1)
    bw, bh = int(tw + 48), int(size * 1.6)
    img = Image.new("RGBA", (W, bh + 12), (0, 0, 0, 0))
    x0 = (W - bw) // 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, 6, x0 + bw, 6 + bh], radius=bh // 2, fill=fondo + (255,))
    x = x0 + 24
    asc, desc = f.getmetrics()
    for ch in t:
        d.text((x, 6 + (bh - (asc + desc)) / 2), ch, font=f, fill=tinta + (255,)); x += f.getlength(ch) + esp
    return img


def placa_precio(T, txt, t0, dur_fin, cta="Elegí la tuya en rocce.shop", y0=300):
    """cierre de precio por etapas (la resolución queda para el final): logo + FOUNDERS PRIVÉE 2026 + $65.000 → se tacha →
    $48.750 con −25 % → envío gratis + CTA. Todo entre y0 y ~1010."""
    lg = capa_centro(logo_ficha(132))
    txt(t0, dur_fin, lg, y=y0, x=0, entra=4, sale=False)
    s1, _ = texto_linea("FOUNDERS PRIVÉE 2026", "inter_sb", 34, CEL, esp=7, sombra=0.9)
    txt(t0, dur_fin, s1, y=y0 + 150, x=0, entra=4, sale=False)
    antes, (xa0, xa1, ya, asc) = texto_linea(ANTES, "disp_m", 66, (235, 235, 235), sombra=0.85)
    txt(t0 + 0.15, dur_fin, antes, y=y0 + 205, x=0, entra=4, sale=False)
    tach = Image.new("RGBA", antes.size, (0, 0, 0, 0))
    yl = ya + asc * 0.62
    ImageDraw.Draw(tach).rectangle([xa0 - 8, yl - 3, xa1 + 8, yl + 3], fill=(255, 255, 255, 255))
    txt(t0 + 0.65, dur_fin, tach, y=y0 + 205, x=0, entra=3, sale=False)
    pr, _ = texto_linea(PRECIO, "disp_xb", 170, (255, 255, 255), sombra=0.9, radio=16)
    txt(t0 + 0.85, dur_fin, pr, y=y0 + 290, x=0, entra=2, sale=False, pop=1.18)
    txt(t0 + 0.85, dur_fin, pastilla(DESC, 40), y=y0 + 530, x=0, entra=3, sale=False)
    eg, _ = texto_linea("Envío gratis a todo el país", "inter_sb", 50, (255, 255, 255), sombra=0.9)
    txt(t0 + 1.25, dur_fin, eg, y=y0 + 600, x=0, entra=4, sale=False)
    if cta:
        c_, _ = texto_linea(cta, "disp_b", 46, CEL, sombra=0.9)
        txt(t0 + 1.55, dur_fin, c_, y=y0 + 675, x=0, entra=4, sale=False)


# ---------- música propia (sin temas de terceros) ----------
def musica(x, dur, bpm=120, cortes=(), golpes=(), final=None, acordes=None, bajos=None, semilla=7, silencio=None):
    """beat de 4/4: bombo en negras, palma en 2 y 4, platillo en contratiempo, bajo en corcheas, colchón por compás; barrido
    en cada corte, golpe + brillo en cada «golpe» (revelaciones). silencio=(t0, t1): casi silencio antes de la revelación."""
    rng = np.random.default_rng(semilla)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
    beat = 60.0 / bpm
    acordes = acordes or [[110.0, 130.8, 164.8], [87.3, 110.0, 130.8], [130.8, 164.8, 196.0], [98.0, 123.5, 146.8]]
    bajos = bajos or [55.0, 43.65, 65.4, 49.0]
    n_b = int(dur / beat)
    for b in range(n_b):
        t = b * beat
        if t >= dur - 0.3: break
        if silencio and silencio[0] <= t < silencio[1]: continue
        golpe(x, t, 0.42 if b % 2 == 0 else 0.34, f0=50, caida=0.20)
        n = int(0.04 * SR); i = int((t + beat / 2) * SR)
        if i + n < len(x):
            r = rng.normal(0, 1, n); r = r - np.convolve(r, np.ones(6) / 6, "same")
            x[i:i + n] += r * np.exp(-np.arange(n) / SR / 0.012) * 0.06
        if b % 2 == 1:
            n = int(0.16 * SR); i = int(t * SR)
            r = rng.normal(0, 1, n); r = np.convolve(r, np.ones(3) / 3, "same") - np.convolve(r, np.ones(30) / 30, "same")
            x[i:i + n] += (r * np.exp(-np.arange(n) / SR / 0.05) * 0.16)[: len(x) - i]
        fb = bajos[(b // 4) % 4]
        for h in (0, beat / 2):
            n = int(0.22 * SR); i = int((t + h) * SR); tt = np.arange(n) / SR
            s = (np.sin(2 * np.pi * fb * tt) + 0.35 * np.sin(4 * np.pi * fb * tt)) * np.exp(-tt / 0.12) * 0.16
            x[i:i + n] += s[: len(x) - i]
    comp = 4 * beat
    for c in range(0, int(dur / comp) + 1):
        a0 = c * comp; a1 = min(dur - 0.05, a0 + comp)
        if silencio and silencio[0] <= a0 < silencio[1]: continue
        if a1 - a0 > 0.3:
            colchon(x, a0, a1, acordes[c % 4], 0.05, ataque=0.05, suelta=0.15)
    for t in cortes: barrido(x, t - 0.12, 0.24, 0.05, 600, 6000)
    for t in golpes:
        golpe(x, t, 0.34, f0=44, caida=0.6); brillo(x, t + 0.02, 0.06); barrido(x, t - 0.3, 0.32, 0.07, 300, 5000)
    if final is not None:
        golpe(x, final, 0.30, f0=40, caida=0.9); brillo(x, final + 0.02, 0.07)
        colchon(x, final, dur - 0.05, [110.0, 164.8, 220.0, 246.9, 329.6], 0.06, ataque=0.05, suelta=0.6)


def caja_reg(f):
    """«ka-ching» corto para el precio: dos tics agudos + brillo."""
    def g(x, t):
        tic(x, t, 0.10, 2600); tic(x, t + 0.07, 0.08, 3400); brillo(x, t + 0.05, 0.05, 0.9)
    return g
