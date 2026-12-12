# Orden cíclico (rueda de una tragamonedas): la parte rápida repite el mismo ciclo, como la referencia.
import numpy as np, json, random, sys
sys.path.insert(0, '/tmp/w/r3')
from seq import DUR, flashes
L = {k: np.array(v) for k, v in json.load(open('/tmp/w/r3/lum.json')).items()}
HOLD = 42
TAIL = ['cancha', 'tijera', 'red', 'aguja', 'tee_espalda', 'tagline', 'tee_frente', 'puesta', 'macro', 'placa']
FAST_N = 43
POOL = [k for k in L if k != 'placa_in']
MUST = {'cancha', 'red', 'sombrillas', 'raqueta', 'linea', 'tee_frente', 'tee_espalda', 'placa', 'tagline', 'pal_cla', 'pal_osc', 'big_osc', 'big_cla', 'negra', 'macro', 'tijera', 'aguja'}

def fast_from(cyc):
    i = cyc.index('cancha')
    c = cyc[i:] + cyc[:i]
    return [c[k % len(c)] for k in range(FAST_N)]

def series(seq):
    rows = []
    for name, d in zip(seq, DUR[:-1] + [HOLD]):
        rows += [L[name]] * d
    return np.array(rows)

def total_trans(a):
    # suma de transiciones de todas las regiones (criterio secundario, para suavizar)
    from seq import REG
    tot = 0
    for r in range(a.shape[1]):
        s = a[:, r]; ext = [0]; cand = 0; dirn = 0
        for k in range(1, len(s)):
            if dirn >= 0 and s[k] >= s[cand]:
                cand = k; dirn = dirn or (1 if s[k] - s[ext[-1]] > 0.01 else 0)
            elif dirn <= 0 and s[k] <= s[cand]:
                cand = k; dirn = dirn or (-1 if s[ext[-1]] - s[k] > 0.01 else 0)
            if dirn == 1 and s[cand] - s[k] > 0.01: ext.append(cand); cand = k; dirn = -1
            elif dirn == -1 and s[k] - s[cand] > 0.01: ext.append(cand); cand = k; dirn = 1
        ext.append(cand)
        tot += sum(1 for x, y in zip(ext[:-1], ext[1:]) if abs(s[y] - s[x]) >= 0.1 and min(s[x], s[y]) < 0.8)
    return tot

def cost(cyc):
    seq = fast_from(cyc) + TAIL
    a = series(seq)
    f = flashes(a)[0]
    return f * 100 + total_trans(a[:130]), f

random.seed(int(sys.argv[1]))
cyc = sorted(POOL, key=lambda k: L[k][0]); cyc = cyc[::2] + cyc[1::2][::-1]
c, f = cost(cyc); best = (c, f, cyc[:])
print('inicio', c, f, flush=True)
T = 40.0
for it in range(int(sys.argv[2])):
    cand = cyc[:]
    r = random.random()
    if r < 0.6:
        i, j = random.sample(range(len(cand)), 2); cand[i], cand[j] = cand[j], cand[i]
    elif r < 0.8:  # mover un bloque
        i = random.randrange(len(cand)); x = cand.pop(i); cand.insert(random.randrange(len(cand) + 1), x)
    elif r < 0.9 and len(cand) > 14:
        opts = [k for k in cand if k not in MUST]
        if not opts: continue
        cand.remove(random.choice(opts))
    else:
        opts = [k for k in POOL if k not in cand]
        if not opts: continue
        cand.insert(random.randrange(len(cand) + 1), random.choice(opts))
    cc, ff = cost(cand)
    if cc <= c or random.random() < np.exp((c - cc) / T):
        cyc, c, f = cand, cc, ff
        if c < best[0]: best = (c, f, cyc[:]); print(it, 'mejor', c, f, len(cyc), flush=True)
    T = max(0.5, T * 0.9995)
print('FINAL', best[0], best[1], best[2])
json.dump(best[2], open(f'/tmp/w/r3/cyc2_{sys.argv[1]}.json', 'w'))
