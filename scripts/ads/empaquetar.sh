#!/bin/bash
# Copias de entrega de los videos de Meta Ads: 9:16 y 4:5 (recorte central y 285–1635), H.264 High nivel 4.0, AAC.
# Uso: scripts/ads/empaquetar.sh MASTER.mp4 CARPETA NOMBRE_BASE
set -e
src="$1"; dst="$2"; base="$3"; ver="${4:-v01}"
mkdir -p "$dst"
enc="-c:v libx264 -profile:v high -level:v 4.0 -preset slow -crf 20 -maxrate 12M -bufsize 16M -pix_fmt yuv420p \
 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -af alimiter=limit=0.79:level=false:attack=1:release=50 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart -map_metadata -1"
ffmpeg -v error -y -i "$src" $enc "$dst/${base}_9x16_${ver}.mp4"
ffmpeg -v error -y -i "$src" -vf "crop=1080:1350:0:285" $enc "$dst/${base}_4x5_${ver}.mp4"
for f in "$dst/${base}_9x16_${ver}.mp4" "$dst/${base}_4x5_${ver}.mp4"; do
  ffmpeg -v error -i "$f" -f null - && echo "OK $(basename $f) $(du -h "$f" | cut -f1) $(ffprobe -v error -show_entries stream=codec_name,width,height,level:format=duration -of csv=p=0 "$f" | tr '\n' ' ')"
done
