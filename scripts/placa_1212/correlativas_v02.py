# Tres historias correlativas de IG para @rocce.ar (11/12/2026) · v02.
# v02 (dictamen de Roma v01): textos con tiempo de entrada (la revelación no se lee antes de verse), encuesta de H1
# en la mitad izquierda (tapaba la cabeza), H2 con un solo renglón abajo, H3 con la placa al final y un solo sticker.
# v03 (dictamen de Roma v02, solo H3): la placa cambiaba de color en el corte 5359→5361; la blanca de 5361 se
#   neutraliza solo donde es lila (lila_tramo.py) y la placa queda como en la toma. H1 y H2 siguen en v02.
# v05 (12/12, solo H3): el texto final pasa a «viene con tu compra.» (una placa por compra, no por remera).
# v04 (solo H3): lila_tramo.py deja lo cálido (B < R): los ladrillos de IMG_5361 ya no pasan a gris.
# Formato adoptado de TwoHip / Rotten Future / Juan Trim / Lauti Cardozo: video real en mano, texto nativo
# de Instagram (renglones con fondo, «Clásica con fondo»), un sticker nativo por historia que se agrega en la app.
# Uso: python3 correlativas_v02.py CARPETA_SALIDA [H1|H2|H3 ...]
#   Deja ROCCE_HISTORIA_0N_<nombre>_v02.mp4 (1080×1920, H.264 High 4.0, AAC 48 kHz) y una guía JPG con la
#   zona de cada sticker. Las tomas salen del repo (ORIGINALES/) y de /mnt/project-files/material_gianluca/.
import os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG = os.path.join(REPO, "ORIGINALES")
MAT = "/mnt/project-files/material_gianluca/2026-11-26"
W, H, FPS = 1080, 1920, 30
F_TXT = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
F_GUIA = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")

WB_ROCAS = "colorchannelmixer=rr=1.02:bb=0.975"   # la blanca medía B−R +13 en 7884: se lleva a ≈ +4

BLANCO = ((255, 255, 255, 255), (0, 0, 0, 255))      # fondo, letra
NEGRO = ((0, 0, 0, 255), (255, 255, 255, 255))

# Cada historia: tramos de video (archivo, desde, hasta, HDR), textos (bloques de renglones con estilo y Y de arriba),
# sticker (zona y texto para la guía) y ganancia de audio.
HISTORIAS = {
    "H1": dict(
        nombre="FABRICA",
        tramos=[(f"{ORIG}/IMG_7887.mov", 0.0, 110 / 30, False, WB_ROCAS), (f"{ORIG}/IMG_7884.mov", 0.30, 0.30 + 135 / 30, False, WB_ROCAS)],
        bloques=[(["tengo 19 y laburo en la fábrica", "de ladrillos de mi familia."], BLANCO, 300, 0, None),
                 (["en paralelo, armo Roccé."], NEGRO, 452, 0, None)],
        sticker=[("ENCUESTA", "¿me bancás?  ·  obvio / mostrame más", 550, 770, 80, 620)],
        audio="loudnorm=I=-16:TP=-1.5:LRA=11",
    ),
    "H2": dict(
        nombre="PRIMERA",
        tramos=[(f"{MAT}/IMG_5325.mov", 9.95, 9.95 + 183 / 30, True, "colorchannelmixer=rr=0.97:gg=1.03:bb=0.965")],
        # la blanca salía lila (G 12–16 por debajo de R y B en toda la tela): balance de blancos medido sobre la tela
        # la cursiva y las letras recorren todo el cuadro; la única franja libre es 1560–1633, salvo el barrido
        # de 2,9–3,4 s (la cursiva baja hasta 1677): los textos no están en pantalla en ese tramo. Sin sticker.
        bloques=[(["la primera remera de Roccé."], NEGRO, 1560, 0, 2.8),
                 (["y no viene sola…"], NEGRO, 1560, 4.0, None)],
        sticker=[],
        audio="volume=6dB",
    ),
    "H3": dict(
        nombre="PLACA",
        # placa en la mano (entra en foco a los 5,2 s) + la placa sobre la blanca (IMG_5361, en foco desde 1,2 s)
        tramos=[(f"{MAT}/IMG_5359.mov", 2.40, 2.40 + 193 / 30, True), (f"{MAT}/IMG_5361.mov", 1.20, 1.20 + 51 / 30, True, "LILA")],
        # IMG_5361: la blanca medía B−R +15/+17 y G 11 por debajo (lila). v02 usaba un balance global
        # (rr 1,015 / gg 1,04 / bb 0,955) que dejaba la placa verde agua contra la celeste de 5359 (Roma v02).
        # v03: solo lo lila y casi neutro pasa a gris (lila_tramo.py); placa y cursiva quedan como en la toma.
        ver="v05",   # v05 (12/12): «viene con tu compra.» — Gianluca: «Con dos remeras sale 1 placa»
        # La placa sube hasta y 738 (4,6–5,1 s) y en IMG_5361 baja hasta 1787: la pregunta va arriba (libre en las
        # dos tomas) y los textos abajo mientras la placa está en la mano, y entre la pregunta y la placa después.
        bloques=[(["esto es para los que están", "construyendo algo."], NEGRO, 1520, 0, 193 / 30),
                 (["viene con tu compra."], BLANCO, 880, 193 / 30, None)],
        sticker=[("PREGUNTA", "¿qué estás construyendo vos?", 290, 600, 170, 910)],
        audio="volume=6dB",
    ),
}


def capa_bloque(renglones, estilo, y0, size=52):
    """Un bloque de renglones con fondo redondeado al estilo «Clásica con fondo» de IG, centrado, en su propia capa."""
    ft = ImageFont.truetype(F_TXT, size)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lh = int(size * 1.42); padx, rad = 24, 16
    fondo, letra = estilo; y = y0; cajas = []
    if True:
        for t in renglones:
            tw = ft.getlength(t); x0 = (W - tw) / 2 - padx; x1 = (W + tw) / 2 + padx
            d.rounded_rectangle((x0, y, x1, y + lh), radius=rad, fill=fondo)
            d.text((W / 2, y + lh / 2), t, font=ft, fill=letra, anchor="mm")
            cajas.append((t, int(x0), int(y), int(x1), int(y + lh)))
            y += lh - 2                                  # renglones del mismo bloque se tocan, como en IG
    return img, cajas


def tramo_cmd(i, path, ss, to, hdr, color=None):
    vf = (HLG + "," if hdr else "") + (f"format=gbrp,{color}," if color else "") + f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    return ["-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", path], f"[{i}:v]{vf},setpts=PTS-STARTPTS[v{i}];" \
           f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}];"


def render(clave, salida_dir):
    h = HISTORIAS[clave]
    base = os.path.join(salida_dir, f"ROCCE_HISTORIA_0{clave[1]}_{h['nombre']}_{h.get('ver', 'v02')}")
    args, fc = [], ""
    tramos = []
    for t in h["tramos"]:
        if len(t) > 4 and t[4] == "LILA":                # tramo previo con la tela lila llevada a gris
            mkv = os.path.join(salida_dir, "_" + os.path.basename(t[0]).rsplit(".", 1)[0] + "_lila.mkv")
            if not os.path.exists(mkv):
                subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lila_tramo.py"),
                                t[0], f"{t[1]:.6f}", f"{t[2]:.6f}", mkv], check=True)
            t = (mkv, 0.0, t[2] - t[1], False)
        tramos.append(t)
    for i, t in enumerate(tramos):
        a, f = tramo_cmd(i, *t); args += a; fc += f
    n = len(tramos)
    dur = sum((t[2] - t[1]) for t in tramos)
    cat_v = "".join(f"[v{i}][a{i}]" for i in range(n))
    fc += f"{cat_v}concat=n={n}:v=1:a=1[c0][ca];"
    cajas, pngs = [], []
    for k, (renglones, estilo, y0, t0, t1) in enumerate(h["bloques"]):
        img, cj = capa_bloque(renglones, estilo, y0)
        png = f"{base}_b{k}.png"; img.save(png); pngs.append(png)
        t1 = dur if t1 is None else t1
        cajas += [dict(texto=c[0], x0=c[1], y0=c[2], x1=c[3], y1=c[4], desde=round(t0, 3), hasta=round(t1, 3)) for c in cj]
        args += ["-loop", "1", "-i", png]
        fc += f"[c{k}][{n + k}:v]overlay=0:0:shortest=1:enable='gte(t,{t0:.3f})*lt(t,{(t1 if t1 < dur else dur + 1):.3f})'[c{k + 1}];"
    fc += f"[c{len(pngs)}]format=yuv420p[vo];"
    fc += f"[ca]{h['audio']},afade=t=in:d=0.06,afade=t=out:st={dur - 0.25:.3f}:d=0.25,aresample=48000[ao]"
    mp4 = base + ".mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]",
           "-t", f"{dur:.3f}", "-map_metadata", "-1", "-map_chapters", "-1",
           "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "17",
           "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    for p in pngs: os.remove(p)
    guia(mp4, h, cajas, base + "_GUIA_STICKERS.jpg")
    return mp4, cajas


def guia(mp4, h, cajas, out):
    """Cuadro del medio con las zonas de sticker marcadas (solo referencia para subir)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout)
    tmp = out + ".png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * 0.85:.2f}", "-i", mp4, "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGBA"); os.remove(tmp)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fg = ImageFont.truetype(F_GUIA, 34); fs = ImageFont.truetype(F_GUIA, 28)
    for tipo, txt, y0, y1, x0, x1 in h["sticker"]:
        d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(255, 255, 255, 150), outline=(255, 214, 0, 255), width=5)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 22), tipo, font=fg, fill=(0, 0, 0, 255), anchor="mm")
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 22), txt.replace("🔥", "(fuego)"), font=fs, fill=(0, 0, 0, 255), anchor="mm")
    # zonas que tapa la interfaz de IG
    d.rectangle((0, 0, W, 230), fill=(255, 0, 0, 60)); d.rectangle((0, 1700, W, H), fill=(255, 0, 0, 60))
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=86)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    claves = sys.argv[2:] or list(HISTORIAS)
    jp = os.path.join(out, "control_textos.json")
    info = json.load(open(jp)) if os.path.exists(jp) else {}
    for c in claves:
        mp4, cajas = render(c, out)
        info[c] = dict(archivo=os.path.basename(mp4), textos=cajas, sticker=HISTORIAS[c]["sticker"])
        print(mp4)
    with open(jp, "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
