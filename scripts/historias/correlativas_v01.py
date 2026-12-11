# Tres historias correlativas de IG para @rocce.ar (11/12/2026).
# Formato adoptado de TwoHip / Rotten Future / Juan Trim / Lauti Cardozo: video real en mano, texto nativo
# de Instagram (renglones con fondo, «Clásica con fondo»), un sticker nativo por historia que se agrega en la app.
# Uso: python3 correlativas_v01.py CARPETA_SALIDA [H1|H2|H3 ...]
#   Deja ROCCE_HISTORIA_0N_<nombre>_v01.mp4 (1080×1920, H.264 High 4.0, AAC 48 kHz) y una guía JPG con la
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
        bloques=[(["tengo 19 y laburo en la fábrica", "de ladrillos de mi familia."], BLANCO, 300),
                 (["en paralelo, armo Roccé."], NEGRO, None)],
        sticker=[("ENCUESTA", "¿me bancás?  ·  obvio / mostrame más", 550, 770)],
        audio="loudnorm=I=-16:TP=-1.5:LRA=11",
    ),
    "H2": dict(
        nombre="PRIMERA",
        tramos=[(f"{MAT}/IMG_5325.mov", 9.95, 9.95 + 183 / 30, True, "colorchannelmixer=rr=0.97:gg=1.03:bb=0.965")],
        # la blanca salía lila (G 12–16 por debajo de R y B en toda la tela): balance de blancos medido sobre la tela
        bloques=[(["la primera remera de Roccé."], NEGRO, 300),
                 (["letras de denim", "con costura a la vista."], BLANCO, None),
                 (["y no viene sola…"], NEGRO, 1250)],
        sticker=[("DESLIZADOR", "¿qué tal la ves?  ·  emoji 🔥", 1345, 1525)],
        audio="volume=6dB",
    ),
    "H3": dict(
        nombre="PLACA",
        tramos=[(f"{MAT}/IMG_5359.mov", 2.40, 2.40 + 193 / 30, True)],
        bloques=[(["viene con su placa Founders Privée."], BLANCO, 300),
                 (["para los que están", "construyendo algo."], NEGRO, None)],
        sticker=[("ENLACE (opcional)", "rocce.shop", 548, 638),
                 ("PREGUNTA", "¿qué estás construyendo vos?", 1410, 1670)],
        audio="volume=6dB",
    ),
}


def capa_texto(bloques, size=52):
    """Renglones con fondo redondeado al estilo «Clásica con fondo» de IG, centrados."""
    ft = ImageFont.truetype(F_TXT, size)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    asc, desc = ft.getmetrics()
    lh = int(size * 1.42); padx, rad = 24, 16
    y = None; cajas = []
    for renglones, (fondo, letra), y0 in bloques:
        y = y0 if y0 is not None else y + 10          # bloque siguiente pegado al anterior, con un respiro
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
    base = os.path.join(salida_dir, f"ROCCE_HISTORIA_0{clave[1]}_{h['nombre']}_v01")
    capa, cajas = capa_texto(h["bloques"])
    capa_png = base + "_texto.png"; capa.save(capa_png)
    args, fc = [], ""
    for i, t in enumerate(h["tramos"]):
        a, f = tramo_cmd(i, *t); args += a; fc += f
    n = len(h["tramos"])
    args += ["-loop", "1", "-i", capa_png]
    cat_v = "".join(f"[v{i}][a{i}]" for i in range(n))
    dur = sum((t[2] - t[1]) for t in h["tramos"])
    fc += f"{cat_v}concat=n={n}:v=1:a=1[cv][ca];"
    fc += f"[cv][{n}:v]overlay=0:0:shortest=1,format=yuv420p[vo];"
    fc += f"[ca]{h['audio']},afade=t=in:d=0.06,afade=t=out:st={dur - 0.25:.3f}:d=0.25,aresample=48000[ao]"
    mp4 = base + ".mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]",
           "-t", f"{dur:.3f}", "-map_metadata", "-1", "-map_chapters", "-1",
           "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "17",
           "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    os.remove(capa_png)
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
    for tipo, txt, y0, y1 in h["sticker"]:
        x0, x1 = 170, W - 170
        d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(255, 255, 255, 150), outline=(255, 214, 0, 255), width=5)
        d.text((W / 2, (y0 + y1) / 2 - 22), tipo, font=fg, fill=(0, 0, 0, 255), anchor="mm")
        d.text((W / 2, (y0 + y1) / 2 + 22), txt.replace("🔥", "(fuego)"), font=fs, fill=(0, 0, 0, 255), anchor="mm")
    # zonas que tapa la interfaz de IG
    d.rectangle((0, 0, W, 230), fill=(255, 0, 0, 60)); d.rectangle((0, 1700, W, H), fill=(255, 0, 0, 60))
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=86)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    claves = sys.argv[2:] or list(HISTORIAS)
    info = {}
    for c in claves:
        mp4, cajas = render(c, out)
        info[c] = dict(archivo=os.path.basename(mp4), textos=cajas, sticker=HISTORIAS[c]["sticker"])
        print(mp4)
    with open(os.path.join(out, "control_textos.json"), "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
