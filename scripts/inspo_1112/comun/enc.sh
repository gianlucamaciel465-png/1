#!/bin/bash
# Codificación común de entrega (iPhone): H.264 High nivel 4.0 con VBV dentro del nivel, yuv420p, BT.709, AAC 48 kHz, faststart.
# uso: <generador> | enc.sh FPS AUDIO "FILTRO_AUDIO" GRANO DURACION SALIDA
FPS=$1; AUD=$2; AF=$3; GR=$4; DUR=$5; OUT=$6
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r $FPS -i - -i "$AUD" -map 0:v -map 1:a \
 -vf "noise=c0s=$GR:c0f=t+u,format=yuv420p" -c:v libx264 -profile:v high -level 4.0 -preset slow -crf 16 \
 -maxrate 20M -bufsize 25M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
 -af "$AF" -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart -map_metadata -1 -t $DUR "$OUT"
