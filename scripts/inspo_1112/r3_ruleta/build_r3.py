# R3 «Ruleta Costa Azzurra»: tiempos exactos de la referencia Dd1S7zouDPK (53 tarjetas, 30 fps) con la
# rueda ordenada por luminancia (pasa el control de destellos) y la cola lenta fija que cae en la placa.
# Escribe cuadros RGB crudos 1080x1920 a stdout.
import sys, json, numpy as np
sys.path.insert(0, '/tmp/w/r3')
import cards
DUR = [2] * 25 + [3] * 9 + [4] * 5 + [5, 5, 6, 6, 7, 7, 8, 9, 10, 12, 14, 17, 20]
HOLD = 42                                        # placa final (la referencia: 18 cuadros)
WHEEL = json.load(open('/tmp/w/r3/cyc_v04.json'))  # v04: rueda reoptimizada con las tarjetas nuevas (opt2.py semilla 3, 12000 it.: 2,0 destellos/s simulados; sin 'detras', que es un recorte viejo)
TAIL = ['cancha', 'tijera', 'red', 'aguja', 'tee_espalda', 'tagline', 'tee_frente', 'puesta', 'macro']  # v02: tijera y aguja = esfuerzo (Roma 12/12)
i = WHEEL.index('cancha'); wheel = WHEEL[i:] + WHEEL[:i]
SEQ = [wheel[k % len(wheel)] for k in range(43)] + TAIL
assert len(SEQ) == len(DUR) == 52
cache = {}
def static(n):
    if n not in cache: cache[n] = np.asarray(cards.STATIC[n]()).astype(np.uint8)
    return cache[n]
out = sys.stdout.buffer
for n, d in zip(SEQ, DUR):
    for k in range(d):
        if n in ('big_osc', 'big_cla'):
            fr = np.asarray(cards.ANIM[n](k)).astype(np.uint8)
        else:
            fr = static(n)
        out.write(fr.tobytes())
for k in range(HOLD):
    fr = np.asarray(cards.ANIM['placa_in'](k)).astype(np.uint8) if k < 6 else static('placa')
    out.write(fr.tobytes())
tot = sum(DUR) + HOLD
print('cuadros', tot, 'seg %.3f' % (tot / 30), 'placa desde', sum(DUR), file=sys.stderr)
print(' '.join(SEQ), file=sys.stderr)
