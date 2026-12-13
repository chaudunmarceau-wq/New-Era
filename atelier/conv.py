# conv.py — fait tourner d'anciens scripts de sprites en DA illustrée (voir ne_illustre.activer)
import bpy, os, sys, importlib, time, urllib.request
D = os.path.expanduser('~/Documents/NewEra/atelier')
RAW = 'https://raw.githubusercontent.com/chaudunmarceau-wq/New-Era/%s/atelier/%s.py'
def charger(sha, noms):
    for nom in noms:
        open(os.path.join(D, nom + '.py'), 'wb').write(urllib.request.urlopen(RAW % (sha, nom)).read())
def lancer(scripts, quoi=''):
    if D not in sys.path: sys.path.insert(0, D)
    import ne_atelier, ne_kit, ne_illustre
    for m in (ne_atelier, ne_kit, ne_illustre): importlib.reload(m)
    ne_illustre.activer()
    os.environ['NE_QUOI'] = quoi
    res = {}; t = time.time()
    for sc in scripts:
        code = open(os.path.join(D, sc + '.py')).read().replace('importlib.reload(A); importlib.reload(K)', '')
        code = code.replace('bpy.ops.wm.save_mainfile()', 'pass')
        ns = {'__name__': 'conv'}
        exec(compile(code, sc + '.py', 'exec'), ns)
        for k in ('res', 'out', 'RES'):
            if isinstance(ns.get(k), dict): res.update(ns[k])
    ne_illustre.desactiver()
    return {'t': round(time.time() - t, 1), 'cles': sorted(k for k in res if not k.endswith('_n'))}
