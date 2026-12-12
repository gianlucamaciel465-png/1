# Audio R3: referencia Dd1S7zouDPK (0–8,02 s) + ecos del último golpe (desde 7,36 s) para sostener la placa hasta 8,833 s.
import numpy as np, subprocess, sys
sr = 48000; DUR = 8.833
g = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'ref3_audio.wav', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-']), np.float32).reshape(-1, 2).copy()
N = int(DUR * sr)
out = np.zeros((N, 2), np.float32)
e = int(8.02 * sr); main = x[:e].copy()
f = int(0.05 * sr); main[-f:] *= np.linspace(1, 0, f)[:, None]
out[:e] += main
s0 = int(7.36 * sr); seg = x[s0:e].copy(); seg[:int(0.01 * sr)] *= np.linspace(0, 1, int(0.01 * sr))[:, None]
# paso bajo suave para los ecos (como un recinto)
k = np.exp(-np.arange(64) / 9.0); k /= k.sum()
segl = np.stack([np.convolve(seg[:, c], k, mode='same') for c in range(2)], 1)
for dly, a in [(0.24, 0.42), (0.48, 0.28), (0.72, 0.18), (0.96, 0.11), (1.20, 0.06)]:
    i0 = s0 + int(dly * sr); i1 = min(N, i0 + len(segl))
    if i0 < N: out[i0:i1] += a * segl[:i1 - i0]
fo0 = int(8.43 * sr); out[fo0:] *= np.linspace(1, 0, N - fo0)[:, None]
out *= 10 ** (g / 20)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.87:level=false', '-c:a', 'pcm_s16le', 'mix.wav'], input=out.tobytes(), check=True)
