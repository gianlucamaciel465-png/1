# Recetas · 4 reels desde la inspo del 11/12/2026

Versiones liberadas por Roma (doble aprobación, 12/12): R1 «Flash en el mar» v02, R2 «Perchero» v01, R3 «Ruleta Costa Azzurra» v02 y R4 «Cómo se hace» v03. Sin publicar. Los MP4 no se versionan porque el repo es público; están en la carpeta del proyecto piezas/INSPO_2026-12-11.

Las rutas son las de trabajo de la sesión: /tmp/w/r1..r4, /tmp/w/ref_hf (fotos de producto), /tmp/w/fonts (EB Garamond, Inter Tight) y el venv /tmp/rb con opencv-python-headless. Las generaciones de Higgsfield (imágenes, Kling, Seedance, música) están en IDS_higgsfield.md.

- comun/enc.sh: entrega para iPhone. H.264 High nivel 4.0, VBV 20M/25M, yuv420p BT.709, AAC 48 kHz, faststart, sin metadatos. Uso: `generador | enc.sh FPS AUDIO "AF" GRANO DUR SALIDA`.
- comun/destellos.py: destellos por segundo (WCAG). La v2 detecta extremos con histéresis; la v1 se salteaba las mesetas.
- r1_flash:
  - fix_sombra.py: borra el óvalo gris de la sombra sobre la espuma (seamlessClone).
  - fix_negra.py: ROCCÉ de la negra tono sobre tono.
  - build_r1.py y mix_r1.sh.
- r2_perchero: build_r2.py, mapa cuadro a cuadro de la referencia con su audio.
- r3_ruleta:
  - cards.py: tarjetas con la paleta del álbum.
  - seq.py, opt2.py y evalcyc.py: orden de la rueda por luminancia para pasar destellos.
  - build_r3.py y mix_r3.py.
- r4_como_se_hace:
  - prompt_v1.txt: prompt de Seedance 2.5.
  - fix_pecho.py: estampado real del pecho con seguimiento ECC. La matriz W de ECC ya lleva del cuadro 0 al cuadro i: no invertirla.
  - fix_m2.py: etiqueta gris carbón y menos transparencia.
  - fix_i.py y fix_l.py: cursivas en el celeste real.
  - fix_k.py: cara de la placa en celeste pálido, sin teñir la espuma.
  - stretch_m.py: perchero de 29 a 34 cuadros con flujo DIS.
  - build_r4.py: orden v03, con la mano sobre ROCCÉ como giro.
  - sfx_fc.txt y mix_r4.sh.

## R3 v04 (12/12): «Viene con tu compra.» + tarjetas de estudio
Orden: `r3_ruleta/real/mask.py` → `real/grade.py` (puesta IMG_7857 6,0 s) → `real/macro_frente.py` (macro real retocado; con /tmp/rb/bin/python) → bajar g0/g1/g2/g5 de Higgsfield a /tmp/w/r3/hf/ (IDs en IDS_higgsfield.md) → `pecho/pecho_real.py` (borra el pecho de la IA con clonado de Poisson y pone el estampado real en la posición medida; `pecho/medir.py` deja medidas.json) → `cards.py` → `build_r3.py` (rueda de `cyc_v04.json`, semilla 3 de `opt2.py`) | enc.sh. `negra_estrella.py` quedó reemplazado por pecho_real.py.
