# Tres historias de IG para la comunidad de @rocce.ar (14/12/2026): «hoy → cerca → mañana».
# Pedido de Gianluca (14/12 20:30 UTC): historias atrapantes para sus ≈65 seguidores, que refuercen los valores de
# Roccé día a día con preguntas y stickers interactivos («¿hiciste lo que tenías que hacer hoy?»).
# Formato (el mismo que liberó Roma el 11/12, correlativas_v02.py de la rama jask0b): video real en mano, texto
# nativo de IG («Clásica con fondo»), un sticker nativo por historia que Gianluca agrega en la app.
#   H1 ¿LO HICISTE?  disciplina · ENCUESTA «¿hiciste hoy lo que tenías que hacer?»  sí, todo ✅ / todavía no ⏳
#   H2 CERCA         el casi    · DESLIZADOR «¿qué tan cerca estás de lo que querés?» 🔥  (la remera dice so f★cking close.)
#   H3 MAÑANA        acción     · PREGUNTA «¿qué tenés que hacer mañana sí o sí?» + «mañana te escribo…» (se resuelve mañana)
# Uso: python3 historias.py CARPETA_SALIDA [H1|H2|H3 ...]  [VER=v01]
import os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG = os.path.join(REPO, "ORIGINALES")
W, H, FPS = 1080, 1920, 30
VER = os.environ.get("VER", "v01")
F_TXT = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
F_GUIA = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
BLANCO = ((255, 255, 255, 255), (0, 0, 0, 255))      # fondo, letra
NEGRO = ((0, 0, 0, 255), (255, 255, 255, 255))

# IMG_3453 (negra, macro): corrección de CLAUDE.md (negra carbón, estampado gris claro).
NEGRA_3453 = "colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85"
# IMG_3375 (blanca, macro, luz interior cálida): la tela medía (233,202,175) a 1,5 s → balance medido sobre la tela.
BLANCA_3375 = os.environ.get("WB3375", "colorchannelmixer=rr=0.975:gg=1.115:bb=1.29")

# tramo: (archivo, desde, hasta, hdr, color)
# bloque: (renglones, estilo, y_arriba, desde, hasta|None)
# sticker: (tipo, texto_guía, y0, y1, x0, x1)
HISTORIAS = {
    "H1": dict(
        nombre="LO_HICISTE",
        # 7857 desde 1,30 s: antes hay una posible voz (0,3–1,2 s, CAMPANA_ACTUAL) y la persona entra de costado.
        # La cabeza llega hasta y≈190 y el estampado termina en y≈1020: textos y encuesta van abajo (tela lisa,
        # manos y pantalón), nunca sobre ROCCÉ ni la cursiva. v01 → v02: la cursiva baja hasta y≈1145 (0,0 y 5,5 s) y
        # el texto en 1150 la tocaba: textos desde 1240 y encuesta en 1420–1700.
        tramos=[(f"{ORIG}/IMG_7857.mov", 1.30, 7.00, False, None)],
        bloques=[(["antes de que termine el día,"], BLANCO, 1240, 0.0, None),
                 (["una sola pregunta."], NEGRO, 1312, 0.8, None)],
        sticker=[("ENCUESTA", "¿hiciste hoy lo que tenías que hacer?", 1420, 1700, 150, 930,
                  "sí, todo ✅  /  todavía no ⏳")],
        audio="loudnorm=I=-16:TP=-1.5:LRA=11",
    ),
    "H2": dict(
        nombre="CERCA",
        # v03 (Roma, aprobación 1: v01/v02 rechazadas): con 3453 la frase se leía entera en el cuadro 0 y repetía las
        # tomas de V1. Ahora IMG_4627 (blanca sola en la roca, mar picado; HLG): las olas crecen detrás y la grande
        # rompe a 4,1 s sin llegar a la remera: el «so f★cking close.» hecho imagen, resuelto tarde.
        # El tramo se prepara antes con lila_tramo.py (la blanca HLG sale lila; solo lo casi neutro con B ≥ R va a gris):
        #   python3 scripts/comunidad_1412/lila_tramo.py ORIGINALES/IMG_4627.mov 7.4 12.8 TRABAJO/c1412/hist/tramo_4627_7.4_12.8_lila.mkv
        # Arriba de la remera (y 520–664) hay roca en todos los cuadros; la cursiva termina en y ≤ 1150 y el ruedo
        # empieza en y ≥ 1560: el deslizador va sobre la tela lisa (1290–1530), nunca sobre el estampado ni la ola.
        tramos=[(os.path.join(REPO, "TRABAJO/c1412/hist/tramo_4627_7.4_12.8_lila.mkv"), 0.60, 5.40, False, None)],   # antes de 0,6 s la manga izquierda toca el borde
        bloques=[(["hay días que quedás a nada."], BLANCO, 520, 0.0, None),
                 (["mañana, un poco más cerca."], NEGRO, 592, 3.85, None)],
        sticker=[("DESLIZADOR", "¿qué tan cerca estás de lo que querés?", 1290, 1530, 150, 930, "emoji 🔥")],
        audio="loudnorm=I=-16:TP=-1.5:LRA=11",
    ),
    "H3": dict(
        nombre="MANANA",
        # 8002: cielo y médano arriba en toda la toma (la remera empieza en y≥770); 8004: médano arriba, remera abajo.
        tramos=[(f"{ORIG}/IMG_8002.mov", 0.00, 3.60, False, None),
                (f"{ORIG}/IMG_8004.mov", 0.95, 3.25, False, None)],   # v02: termina con el estampado completo (3,1–3,3 s)
        # v03 (Roma): el segundo renglón pisaba el borde de la remera a ≈3,3 s → bloque 58 px más arriba y la zona del
        # sticker 215–510 (medido: ≥ 60 px libres hasta la É entre 2,8 y 3,6 s).
        bloques=[(["mañana te escribo"], NEGRO, 532, 0.0, None),
                 (["y te pregunto si lo hiciste."], NEGRO, 604, 1.2, None)],
        sticker=[("PREGUNTA", "¿qué tenés que hacer mañana sí o sí?", 215, 510, 170, 910, "")],
        audio="loudnorm=I=-20:TP=-1.5:LRA=11",
    ),
}


def capa_bloque(renglones, estilo, y0, size=52):
    """Renglones con fondo redondeado al estilo «Clásica con fondo» de IG, centrados, en su propia capa."""
    ft = ImageFont.truetype(F_TXT, size)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lh = int(size * 1.42); padx, rad = 24, 16
    fondo, letra = estilo; y = y0; cajas = []
    for t in renglones:
        tw = ft.getlength(t); x0 = (W - tw) / 2 - padx; x1 = (W + tw) / 2 + padx
        d.rounded_rectangle((x0, y, x1, y + lh), radius=rad, fill=fondo)
        d.text((W / 2, y + lh / 2), t, font=ft, fill=letra, anchor="mm")
        cajas.append((t, int(x0), int(y), int(x1), int(y + lh)))
        y += lh - 2
    return img, cajas


def tramo_cmd(i, path, ss, to, hdr, color=None):
    vf = (HLG + "," if hdr else "") + (f"format=gbrp,{color}," if color else "") + \
         f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    return ["-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", path], f"[{i}:v]{vf},setpts=PTS-STARTPTS[v{i}];" \
           f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}];"


def render(clave, salida_dir):
    h = HISTORIAS[clave]
    base = os.path.join(salida_dir, f"ROCCE_HISTORIA_1412_{clave[1]}_{h['nombre']}_{VER}")
    args, fc = [], ""
    for i, t in enumerate(h["tramos"]):
        a, f = tramo_cmd(i, *t); args += a; fc += f
    n = len(h["tramos"]); dur = sum((t[2] - t[1]) for t in h["tramos"])
    fc += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[c0][ca];"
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
           "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "19",
           "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    for p in pngs: os.remove(p)
    guia(mp4, h, cajas, base + "_GUIA_STICKER.jpg")
    return mp4, cajas


def guia(mp4, h, cajas, out):
    """Último cuadro con la zona del sticker marcada (referencia para subir; no se publica)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout)
    tmp = out + ".png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * 0.5:.2f}", "-i", mp4, "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGBA"); os.remove(tmp)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fg = ImageFont.truetype(F_GUIA, 34); fs = ImageFont.truetype(F_GUIA, 30)
    for tipo, txt, y0, y1, x0, x1, extra in h["sticker"]:
        d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(255, 255, 255, 165), outline=(255, 214, 0, 255), width=5)
        cy = (y0 + y1) / 2
        d.text(((x0 + x1) / 2, cy - 40), tipo, font=fg, fill=(0, 0, 0, 255), anchor="mm")
        d.text(((x0 + x1) / 2, cy + 4), txt, font=fs, fill=(0, 0, 0, 255), anchor="mm")
        if extra:
            d.text(((x0 + x1) / 2, cy + 46), extra.replace("✅", "(tilde)").replace("⏳", "(reloj)").replace("🔥", "(fuego)"),
                   font=fs, fill=(0, 0, 0, 255), anchor="mm")
    d.rectangle((0, 0, W, 200), fill=(255, 0, 0, 60)); d.rectangle((0, 1720, W, H), fill=(255, 0, 0, 60))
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
