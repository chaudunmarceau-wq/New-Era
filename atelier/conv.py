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

# --- en tâche de fond (le client n'attend pas) : une étape par minuterie, l'état dans illustre/etat.json
import json
ETAT = os.path.join(D, 'illustre', 'etat.json')
def _etat(**kw):
    os.makedirs(os.path.dirname(ETAT), exist_ok=True)
    try: e = json.load(open(ETAT))
    except Exception: e = {}
    e.update(kw); json.dump(e, open(ETAT, 'w'))
def fond(etapes):
    """etapes : liste de fonctions sans argument (chacune rend un lot) ; exécutées l'une après l'autre.
    La file est partagée (bpy.app.driver_namespace) : un nouvel appel ajoute à la suite d'un lot en cours."""
    ns = bpy.app.driver_namespace
    file = ns.setdefault('NE_FILE', [])
    file.extend(etapes)
    if ns.get('NE_TOURNE'):
        try: e = json.load(open(ETAT))
        except Exception: e = {}
        _etat(total=e.get('total', 0) + len(etapes), fini=False); return
    ns['NE_TOURNE'] = True
    _etat(debut=time.time(), fait=0, total=len(file), fini=False, erreur='')
    def tic():
        f = ns['NE_FILE']
        if not f:
            ns['NE_TOURNE'] = False; _etat(fini=True, fin=time.time()); return None
        g = f.pop(0)
        try: r = g(); _etat(fait=json.load(open(ETAT))['fait'] + 1, dernier=str(r)[:400])
        except Exception as ex:
            import traceback; _etat(erreur=json.load(open(ETAT)).get('erreur', '') + traceback.format_exc()[-1200:])
        return 0.2
    bpy.app.timers.register(tic, first_interval=0.5)
def fond_scripts(scripts, quoi=''):
    fond([(lambda s=s: lancer([s], quoi)) for s in scripts])
