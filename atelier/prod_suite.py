# prod_suite.py (v198) — su_tour : tour forêt ; su_flot (3 palettes) : maison du quartier flottant ; su_ferme : ferme verticale.
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_gens as G
import prod_commerces as C, prod_recherche as R
from prod_ameliorations import ton, T, tuyau
from prod_reperes import CUIVRE
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')

def tour_foret(P):
    Q = ton(); C.plaque(4.3, 4.3, P, 'gazon'); I.bloc('Al', 1.0, 4.3, 0.02, 1.45, 0, 0.05, P['dalle'], bev=0)
    n, he = 11, 0.58
    for t, (cx, cy, nb, s) in enumerate(((-0.55, -0.55, n, 2.0), (0.75, 1.15, 7, 1.45))):
        z = 0.05
        for e in range(nb):
            d = 0.16 * (1 if e % 2 else -1); I.bloc('No%d_%d' % (t, e), s * .8, s * .8, he, cx, cy, z, P['mur'], bev=0.01)
            for f, c, L, axe in B.faces_rect(s * .8, s * .8): B.rangee('F%d_%d%s' % (t, e, f), f, c, L, axe, 3 if t == 0 else 2, z + .1, 0.36, 0.36, P, ox=cx, oy=cy, volets=False, croisillon=False)
            if e:         # des balcons décalés, chacun son jardin
                I.bloc('Ba%d_%d' % (t, e), s, s, 0.06, cx + d * .6, cy - d * .6, z - .03, Q['bl'], bev=0.015)
                N = 14 if t == 0 else 11
                for k in range(N):      # des jardinières tout autour, un petit arbre de temps en temps
                    if (e * 5 + k * 3) % 7 == 0: continue
                    a = k * 2 * math.pi / N + e * .31; ux, uy = math.cos(a), math.sin(a); m = max(abs(ux), abs(uy)); px, py = cx + d * .6 + ux / m * s * .455, cy - d * .6 + uy / m * s * .455
                    nm = 'Ve%d_%d_%d_' % (t, e, k)
                    if (e * 3 + k) % 6: I.buisson(nm, px, py, r=0.15 + 0.05 * ((e + k) % 3), tons=I.TONS_ARBRE if (e + k) % 2 else I.TONS_BUIS, n=110)
                    else: I.arbre(nm, px, py, h=0.6, r=0.24)
                    for o in list(K.objets()):
                        if o.name.startswith(nm): o.location.z += z
            z += he
        I.bloc('To%d' % t, s * .95, s * .95, 0.07, cx, cy, z, Q['bl'], bev=0.015); I.bloc('Tg%d' % t, s * .88, s * .88, 0.05, cx, cy, z + .06, P['gazon'], bev=0.01)
        for k in range(3 if t == 0 else 2):
            nm = 'At%d_%d_' % (t, k); I.arbre(nm, cx - .45 * s * .6 + k * .45 * s * .6, cy + (.2 if k % 2 else -.2) * s, h=0.95, r=0.33)
            for o in list(K.objets()):
                if o.name.startswith(nm): o.location.z += z + .08
    for i, (x, y) in enumerate(((1.75, -1.6), (-1.75, 1.7), (1.8, -0.4))): I.arbre('As%d' % i, x, y, h=1.4, r=0.4)

def flottante(P):
    """Une maison sur son ponton : elle monte et descend avec la rivière."""
    Q = ton(); mou = R.M('mousse', 'F4FBFF')
    I.bloc('Fl', 1.95, 1.95, 0.2, 0, 0, -0.02, Q['gr'], bev=0.06); I.bloc('Po', 2.0, 2.0, 0.06, 0, 0, 0.17, P['bois'], bev=0.015)
    for k in range(9): I.bloc('Li%d' % k, 2.0, 0.012, 0.064, 0, -0.88 + k * .22, 0.17, P['boisF'], bev=0)
    I.bloc('Ma', 1.2, 1.35, 0.78, -0.25, 0.1, 0.23, P['mur'], bev=0.03); I.bloc('Et', 0.95, 0.85, 0.62, -0.35, 0.3, 1.0, P['volet'], bev=0.03)
    I.bloc('T1', 1.3, 1.45, 0.06, -0.25, 0.1, 0.99, Q['bl'], bev=0.015); I.bloc('T2', 1.05, 0.95, 0.07, -0.35, 0.3, 1.6, P['toit'], bev=0.02); I.bloc('Tg', 0.42, 0.5, 0.04, 0.12, -0.32, 1.04, P['gazon'], bev=0.01)
    for k in range(2): I.bloc('Pv%d' % k, 0.4, 0.6, 0.03, -0.56 + k * .44, 0.3, 1.7, Q['pv'], ry=-0.12, bev=0.005)
    I.fenetre('Bv', '+x', 0.35, 0.3, 0.32, 0.62, 0.52, P, volets=False, croisillon=False); I.porte('Pt', '+x', 0.35, -0.32, 0.23, 0.27, 0.56, P, auvent=False)
    I.fenetre('Ev', '+x', 0.125, 0.3, 1.1, 0.55, 0.38, P, volets=False, croisillon=False); I.fenetre('Gv', '-y', -0.25, -0.575, 0.36, 0.5, 0.42, P, volets=False, croisillon=False); I.fenetre('Hv', '+y', -0.25, 0.775, 0.36, 0.5, 0.42, P, volets=False, croisillon=False); I.fenetre('Kv', '-x', -0.85, 0.1, 0.36, 0.55, 0.42, P, volets=False, croisillon=False)
    for x, y in ((0.92, -0.92), (0.92, 0.92), (-0.92, -0.92)): I.cyl('Pi%.1f%.1f' % (x, y), 0.045, 0.75, x, y, 0.0, P['boisF'], seg=10); I.cyl('Pj%.1f%.1f' % (x, y), 0.05, 0.06, x, y, 0.75, Q['bl'], seg=10)
    B.buisson('Bu', 0.72, 0.72, r=0.13); I.pot('Pot', 0.55, -0.05, P)
    I.cyl('Bo', 0.12, 0.05, 0.97, 0.2, 0.42, Q['or_'], seg=20, axis='X'); I.cyl('Bp', 0.055, 0.06, 0.97, 0.2, 0.42, Q['bl'], seg=16, axis='X')
    for k in range(12): a = k * math.pi / 6; I.boule('Mo%d' % k, 0.09, math.cos(a) * 1.02 / max(abs(math.cos(a)), abs(math.sin(a))), math.sin(a) * 1.02 / max(abs(math.cos(a)), abs(math.sin(a))), 0.0, mou, sz=0.3, sub=2)

def ferme(P):
    """Des étages de salades sous verre, éclairées en rose, une serre au sommet."""
    Q = ton(); C.plaque(4.3, 4.3, P); ros = T('rose', 'F07AC8', peint=False, nuit='FF8AD8'); sal = T('salade', '7CC24A'); sal2 = T('salade2', 'B4DB5E'); tom = T('tomate', 'E2503C')
    n, he, sx, sy = 6, 0.66, 2.3, 2.7; x0, y0 = -0.55, 0.1
    I.bloc('Rd', sx + .1, sy + .1, 0.75, x0, y0, 0.05, P['mur'], bev=0.03); I.porte('Pt', '+x', x0 + sx / 2 + .05, y0 - .7, 0.05, 0.42, 0.62, P, auvent=False); I.fenetre('Vt', '+x', x0 + sx / 2 + .05, y0 + .45, 0.18, 1.1, 0.46, P, volets=False, croisillon=False)
    z = 0.8
    for e in range(n):
        I.bloc('Pl%d' % e, sx + .12, sy + .12, 0.07, x0, y0, z, Q['bl'], bev=0.015); I.bloc('Co%d' % e, sx * .45, sy * .45, he, x0, y0, z, Q['bl'], bev=0); I.bloc('Ro%d' % e, sx * .97, sy * .97, 0.025, x0, y0, z + he - .03, ros, bev=0)
        for f, c, L, axe in B.faces_rect(sx * .86, sy * .86):
            nx, ny = I.FACES[f]
            for r in range(2):
                zz = z + .1 + r * .25; I.bloc('Ba%d%s%d' % (e, f, r), 0.2 if nx else L, L if nx else 0.2, 0.06, x0 + c[0], y0 + c[1], zz, Q['bl'], bev=0.01)
                k = int(L / .24)
                for i in range(k): t = (i + .5) / k - .5; I.boule('Sa%d%s%d%d' % (e, f, r, i), 0.1, x0 + c[0] + axe[0] * L * t + nx * .03, y0 + c[1] + axe[1] * L * t + ny * .03, zz + .1, (sal, sal2, sal, tom)[(i + e * 2 + r) % 4], sz=0.8, sub=2)
        for sxx in (1, -1):
            for syy in (1, -1): I.bloc('Mo%d%d%d' % (e, sxx, syy), 0.07, 0.07, he, x0 + sxx * sx / 2, y0 + syy * sy / 2, z, Q['ve'], bev=0)
        z += he
    I.bloc('Pt2', sx + .12, sy + .12, 0.08, x0, y0, z, Q['bl'], bev=0.015); I.bloc('Se', sx * .8, sy * .8, 0.4, x0, y0, z + .08, Q['vi'], bev=0.02); I.prisme('Sf', [(-sx * .4, 0), (sx * .4, 0), (0, 0.45)], sy * .8, 'Y', Q['vi'], x=x0, y=y0, z=z + .48)
    for k in range(5): y = y0 - sy * .4 + k * sy * .2; tuyau('Sg%d' % k, [(x0 - sx * .4, y, z + .1), (x0 - sx * .4, y, z + .48), (x0, y, z + .93), (x0 + sx * .4, y, z + .48), (x0 + sx * .4, y, z + .1)], 0.025, Q['bl'])
    I.cyl('Ci', 0.3, 1.5, 1.5, 1.55, 0.05, Q['bl'], seg=26); I.cyl('Cj', 0.31, 0.2, 1.5, 1.55, 0.9, Q['bu'], seg=26); I.boule('Ck', 0.3, 1.5, 1.55, 1.55, Q['bl'], sz=0.5, sub=3); tuyau('Cl', [(1.5, 1.55, 1.2), (x0 + sx / 2, 1.0, 1.4)], 0.05, Q['bu'])
    for k in range(3): I.bloc('Cg%d' % k, 0.36, 0.3, 0.2, 1.35, -1.5 + k * .42, 0.05, P['bois'], bev=0.01); [I.boule('Ch%d%d' % (k, j), 0.08, 1.25 + (j % 2) * .16, -1.58 + k * .42 + (j // 2) * .15, 0.28, (tom, sal, sal2)[k], sub=2) for j in range(4)]

pub = lambda **kw: C.cpal(toit=CUIVRE, **kw)
TYPES = [('su_tour', tour_foret, [pub(mur='E4DAC8', cadre='F4F4F0')], 3, 4), ('su_flot', flottante, [C.cpal(mur='F6F3EA', volet='3F88B8', toit='4A5868'), C.cpal(mur='F2D9A8', volet='C8583E', toit='5A6070'), C.cpal(mur='E6EEE2', volet='4E9A6C', toit='4E5E58')], 4, 4), ('su_ferme', ferme, [pub(mur='F4EBD8')], 3, 4)]
def etapes(quoi='', nv=None):
    Q = [q for q in quoi.split(',') if q]; out = []
    for cle, f, pals, k, n in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pals=pals, k=k, n=n):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(pals[0])); f(P); bpy.context.view_layer.update()
            return list(B.rendre(cle, P, pals if not nv else pals[:1], n_vues=nv or n, k=k, dossier=OUTD))
        out.append(e)
    return out
