#!/bin/bash
# Mezcla de Ref 1 v02: la música arranca en 2,833 s de la pista (su hit de 13,0 s cae en 10,167 s), ambiente apagado mientras el tiempo está congelado,
# flash en cada corte, carga del flash antes de tres cortes, golpe de pelota y ola cuando el tiempo vuelve.
S=/tmp/w/r1/sfx; G=${1:-0}
ffmpeg -v error -y \
 -i $S/mus_a.mp3 -i $S/amb.mp3 -i $S/flash.mp3 -i $S/charge.mp3 -i $S/tennis.mp3 -i $S/wave.mp3 \
 -filter_complex "
 [0:a]aresample=48000,aformat=channel_layouts=stereo,acompressor=threshold=-34dB:ratio=3:attack=20:release=400:makeup=8,volume='if(between(t,12.35,12.55),1-(t-12.35)/0.2,if(between(t,12.55,12.98),0,1))':eval=frame,atrim=2.8333:17,asetpts=PTS-STARTPTS,afade=t=in:d=0.12[mus];
 [1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=10:24.1667,asetpts=PTS-STARTPTS,asplit=2[am1][am2];
 [am1]lowpass=f=650,volume=-6dB,volume='if(lt(t,10.147),1,0)':eval=frame[amb_m];
 [am2]volume=-9dB,volume='if(lt(t,10.147),0,1)':eval=frame[amb_f];
 [2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-6dB,asplit=6[f0][f1][f2][f3][f4][f5];
 [f0]atrim=0.10,asetpts=PTS-STARTPTS[g0];
 [f1]adelay=1650|1650[g1]; [f2]adelay=3400|3400[g2]; [f3]adelay=5150|5150[g3]; [f4]adelay=6900|6900[g4]; [f5]adelay=9775|9775[g5];
 [3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0.15:1.6,asetpts=PTS-STARTPTS,volume=-4dB,asplit=3[c1][c2][c3];
 [c1]adelay=600|600[h1]; [c2]adelay=3950|3950[h2]; [c3]adelay=8425|8425[h3];
 [4:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:0.4,asetpts=PTS-STARTPTS,volume=-3dB,adelay=10187|10187[ten];
 [5:a]aresample=48000,aformat=channel_layouts=stereo,atrim=51.3:55.3,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=3.0:d=1.0,volume=-5dB,adelay=10167|10167[wav];
 [mus][amb_m][amb_f][g0][g1][g2][g3][g4][g5][h1][h2][h3][ten][wav]amix=inputs=14:normalize=0:duration=first,atrim=0:14.1667,volume=${G}dB,alimiter=limit=0.84:level=false:attack=2:release=60[out]" \
 -map "[out]" -c:a pcm_s16le -ar 48000 /tmp/w/r1/mix.wav
