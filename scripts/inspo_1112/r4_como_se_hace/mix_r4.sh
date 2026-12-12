#!/bin/bash
# $1 = dB de los efectos de Seedance debajo de la música; $2 = ganancia final dB
cd /tmp/w/r4
ffmpeg -v error -y -i ref4_audio.wav -i sfx_cut.wav -filter_complex "\
[0:a]aresample=48000,apad=whole_dur=13.375,atrim=0:13.375,afade=t=out:st=12.95:d=0.425[m];\
[1:a]volume=$1dB,atrim=0:13.375[s];\
[m][s]amix=inputs=2:normalize=0:duration=first,volume=$2dB,alimiter=limit=0.86:level=false[o]" -map "[o]" -ar 48000 -ac 2 mix.wav
ffmpeg -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
