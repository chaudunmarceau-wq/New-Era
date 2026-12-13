# ne_bati.py — briques de construction des bâtiments illustrés (matières par rôle, recolorables par palette)
import bpy, math, random
import ne_atelier as A, ne_kit as K, ne_illustre as I

# ------------------------------------------------------------------ matières par rôle
ROLES_FIXES = dict(cadre='FBF7EE', vitre='9CCCE0', pierre='CFC5B2', bois='A87650', boisF='6E4E36', metal='5A5048', pot='C8724A',
                   feuille='5E9A48', cheminee='D8CDBB', panneau='2C4A78', alu='D8DEE4', zinc='8C98A6', ferronnerie='3A3A40',
                   gazon='7FB450', dalle='D8D2C4', beton='C9C4BA', store='E8DDC8', vitrine='A8D2E2', terre='9A6A44')
FLEURS = ['F2708E', 'F6D45A', 'FFFFFF']
DEFAUTS = dict(mur='F2E8D4', toit='DE7A4E', volet='4F8FBF', porte='3F7A56')

class Pal(dict):
    """Les matières d'un bâtiment, par rôle. P['mur'] etc. ; P.recolorer({...}) change les couleurs sans reconstruire."""
    def __init__(self, cle, couleurs):
        super().__init__()
        self.cle = cle
        tout = dict(ROLES_FIXES); tout.update(DEFAUTS); tout.update(couleurs)
        tout = couleurs_derivees(tout)
        for r, h in tout.items():
            nuit = 'FFD37A' if r in ('vitre', 'vitrine') else None
            self[r] = _mat('%s_%s' % (cle, r), h, nuit=nuit, peint=r not in ('vitre', 'vitrine', 'cadre', 'panneau', 'alu'),
                           rugo=0.15 if r in ('vitre', 'vitrine') else (0.3 if r in ('panneau', 'zinc') else 0.72),
                           patine=r in ('mur', 'mur2', 'pierre', 'cheminee', 'beton'))
        self['fleurs'] = [_mat('%s_fl%d' % (cle, i), h, peint=False) for i, h in enumerate(FLEURS)]
    def recolorer(self, couleurs):
        for r, h in couleurs.items():
            if r in self and not isinstance(self[r], list): _recolor(self[r], h)

def _mat(nom, hexc, nuit=None, peint=True, rugo=0.72, patine=False):
    name = 'BAT_' + nom
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = I.mat('tmp', hexc, nuit=nuit, peint=peint, rugo=rugo, patine=patine).copy(); m.name = name
    bpy.data.materials.remove(bpy.data.materials['ILL_tmp_%s' % hexc])
    m['ne_base'] = hexc; m['ne_nuit'] = nuit or ''
    return m

def _recolor(m, hexc):
    c = (*A.srgb(hexc), 1)
    for n in m.node_tree.nodes:
        if n.type == 'HUE_SAT': n.inputs['Color'].default_value = c
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked: n.inputs['Base Color'].default_value = c
    m.diffuse_color = c; m['ne_base'] = hexc

def couleurs_derivees(c):
    """Complète une palette : mur2, toit2, volet_f, porte_f tirés des couleurs de base si absents."""
    c = dict(c)
    fonce = lambda h, f=0.85: I._hex([v * f for v in I._rgb(h)])
    if 'mur' in c and 'mur2' not in c: c['mur2'] = fonce(c['mur'], 0.94)
    if 'toit' in c and 'toit2' not in c: c['toit2'] = fonce(c['toit'], 0.86)
    if 'volet' in c and 'volet_f' not in c: c['volet_f'] = fonce(c['volet'], 0.8)
    if 'porte' in c and 'porte_f' not in c: c['porte_f'] = fonce(c['porte'], 0.85)
    return c

# ------------------------------------------------------------------ éléments
def faces_rect(sx, sy):
    """Les quatre faces d'un volume centré : (nom de face, point central, longueur, axe de répartition)."""
    return [('+x', (sx / 2, 0), sy, (0, 1)), ('-x', (-sx / 2, 0), sy, (0, 1)), ('+y', (0, sy / 2), sx, (1, 0)), ('-y', (0, -sy / 2), sx, (1, 0))]

def rangee(nom, face, c, L, axe, n, z, w, h, P, ox=0.0, oy=0.0, **kw):
    for i in range(n):
        t = (i + 0.5) / n - 0.5
        I.fenetre('%s%d' % (nom, i), face, ox + c[0] + axe[0] * L * t, oy + c[1] + axe[1] * L * t, z, w, h, P, **kw)

def toit_plat(nom, sx, sy, z, P, vert=True, acro=0.12, ox=0.0, oy=0.0):
    I.bloc(nom + '_dalle', sx, sy, 0.06, ox, oy, z, P['beton'], bev=0.02)
    for s in (1, -1):
        I.bloc(nom + '_ax%d' % s, 0.08, sy, acro, ox + s * (sx / 2 - 0.04), oy, z, P['mur2'], bev=0.02)
        I.bloc(nom + '_ay%d' % s, sx, 0.08, acro, ox, oy + s * (sy / 2 - 0.04), z, P['mur2'], bev=0.02)
    if vert:
        I.bloc(nom + '_vert', sx - 0.2, sy - 0.2, 0.05, ox, oy, z + 0.04, P['gazon'], bev=0.02)

def panneaux(nom, x0, y0, z, nx, ny, P, rx=0.0, ry=0.0, inclin=0.3, pas=0.36):
    for i in range(nx):
        for j in range(ny):
            x = x0 + (i - (nx - 1) / 2) * pas; y = y0 + (j - (ny - 1) / 2) * pas * 1.3
            I.bloc('%s%d%d' % (nom, i, j), 0.32, 0.44, 0.03, x, y, z + 0.06, P['panneau'], ry=-inclin, bev=0.006)
            I.bloc('%sp%d%d' % (nom, i, j), 0.05, 0.3, 0.07, x + 0.1, y, z, P['alu'], bev=0.006)

def balcon_fer(nom, face, x, y, z, w, P, prof=0.16):
    p, tl = I._surface(face, x, y)
    cx, cy = p(0, prof / 2); sx, sy = tl(w, prof)
    I.bloc(nom + '_dal', sx, sy, 0.035, cx, cy, z, P['pierre'], bev=0.01)
    cx, cy = p(0, prof - 0.01); sx, sy = tl(w, 0.02)
    I.bloc(nom + '_gc', sx, sy, 0.025, cx, cy, z + 0.2, P['ferronnerie'], bev=0)
    for k in range(max(3, int(w / 0.07))):
        cx, cy = p(-w / 2 + 0.02 + k * (w - 0.04) / (max(3, int(w / 0.07)) - 1), prof - 0.01)
        I.bloc(nom + '_b%d' % k, 0.012, 0.012, 0.2, cx, cy, z + 0.03, P['ferronnerie'], bev=0)

def store(nom, face, x, y, z, w, P, m=None, prof=0.28):
    """Un store banne à rayures (alternance de deux matières)."""
    nx, ny = I.FACES[face]; p, tl = I._surface(face, x, y)
    n = max(4, int(w / 0.09))
    for k in range(n):
        dl = -w / 2 + (k + 0.5) * w / n
        cx, cy = p(dl, prof / 2); sx, sy = tl(w / n, prof)
        I.bloc('%s_%d' % (nom, k), sx, sy, 0.03, cx, cy, z, (m or P['volet']) if k % 2 == 0 else P['store'],
               rx=(-0.35 * ny), ry=(0.35 * nx), bev=0.004)

def cheminee(nom, x, y, z0, z1, P, l=0.24):
    I.bloc(nom, l, l, z1 - z0, x, y, z0, P['cheminee'], bev=0.025)
    I.bloc(nom + 'C', l + 0.06, l + 0.06, 0.06, x, y, z1 - 0.06, P['pierre'], bev=0.015)
    I.cyl(nom + 'P', 0.05, 0.08, x, y, z1 - 0.01, P['pot'], seg=10)

def buisson(nom, x, y, r=0.16):
    I.buisson(nom, x, y, r=r, n=int(380 * (r / 0.2) ** 2) + 60)

# ------------------------------------------------------------------ rendu de toutes les palettes
def rendre(cle, P, palettes, n_vues=4, k=4, dossier=None, apres=None):
    """Rend la géométrie courante (collection ouverte par K.debut) pour chaque palette ; apres(pi) peut ajouter
    des variantes (ex. panneaux) et les rendre lui-même."""
    out = {}
    for pi, c in enumerate(palettes):
        P.recolorer(couleurs_derivees(c))
        bpy.context.view_layer.update()
        out.update(I.rendre_vues(cle, n_vues=n_vues, k=k, pal=pi, dossier=dossier))
    return out
