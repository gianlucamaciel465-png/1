# «Viene con tu compra.» (12/12/2026)

Gianluca, 12/12 07:34 UTC: «Con dos remeras sale 1 placa» → una placa por compra. Tres piezas decían «Viene con cada remera.» y se corrigieron solo en esa línea (montaje, tiempos, posiciones y audio sin cambios):

- **Ruleta R3 v04** (inspo 11/12): `scripts/inspo_1112/r3_ruleta/` (commit e511e7e).
- **Álbum 03 «En todo» v06**: `album_03_v06.py ORIGEN_v05.mp4 SALIDA.mp4`. Toma los cuadros decodificados del máster v05 y re-renderiza el cierre desde k = 16 (antes la línea tiene alfa 0) con `comun_album.cierre` + `grano` de la rama `claude/project-thread-n34ym7` (extraer `scripts/album`, `scripts/fomo`, `scripts/fuentes` y `TRABAJO/ads2/rcs-placa.jpg` en /tmp/w/alb). El audio es el flujo AAC de la v05 copiado. Correr con un Python que tenga OpenCV. **Ojo:** en esa rama `comun_album.py` sigue con `LINEAS[3] = "Viene con cada remera."`; si se vuelve a renderizar con `en_todo.py`, cambiar antes esa línea por «Viene con tu compra.».
- **Historia H3 v05** («Desde la fábrica»): `correlativas_v02.py CARPETA H3` (copia de la receta de `claude/project-thread-jask0b` con `ver="v05"` y el texto final «viene con tu compra.»; necesita `lila_tramo.py` de esa rama al lado).
