import sys, json
sys.argv = ['x', '0', '0']
exec(open('/tmp/w/r3/opt2.py').read().split("random.seed")[0])
base = json.load(open('/tmp/w/r3/cyc_1.json'))
cands = {}
for ti in range(len(base) + 1):
    for ai in range(len(base) + 2):
        c = base[:]; c.insert(ti, 'tijera'); c.insert(ai, 'aguja')
        cands[(ti, ai)] = cost(c)
best = sorted(cands.items(), key=lambda kv: kv[1][0])[:5]
for (ti, ai), (cc, ff) in best:
    c = base[:]; c.insert(ti, 'tijera'); c.insert(ai, 'aguja'); print(cc, ff, c)
c = base[:]; print('sin agregar', cost(c))
b = best[0][0]; c = base[:]; c.insert(b[0], 'tijera'); c.insert(b[1], 'aguja')
json.dump(c, open('/tmp/w/r3/cyc3.json', 'w'))
