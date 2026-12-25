# prod_fleurs.py (v202) — fl_bac : jardinière de trottoir ; fl_vasque : grande vasque de place ; fl_mur : jardinière basse devant une maison.
# palette 0 : géraniums rouges et roses (du printemps à l'automne) ; palette 1 : cyclamens, bruyères et pensées de l'hiver.
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_commerces as C
from prod_ameliorations import T, ton
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
TONS = [('4E9A46', '6CB455', ['E23B3B', 'F0556A', 'FF8FA8', 'D62F55']), ('4B7F5A', '6E9C74', ['C64FA0', 'F3D9F2', '8A5BC4', 'F7F3FF'])]
def touffe(n, x, y, z, rx, ry, h, w, dens=1.0):
    V, V2, F = TONS[w]; mv, mv2 = T('fv%d' % w, V), T('fw%d' % w, V2); mf = [T('ff%d%d' % (w, i), c) for i, c in enumerate(F)]
    k = int(26 * dens)
    for i in range(k):
        a, r = i * 2.4, math.sqrt((i + .5) / k); I.boule('%sV%d' % (n, i), 0.075, x + math.cos(a) * r * rx, y + math.sin(a) * r * ry, z + h * .35 * (1 - r * r), mv if i % 3 else mv2, sz=0.8, sub=2)
    for i in range(int(k * 1.5)):
        a, r = i * 2.4 + .9, math.sqrt((i + .5) / (k * 1.5)); I.boule('%sF%d' % (n, i), 0.05 + 0.018 * ((i * 7) % 3), x + math.cos(a) * r * rx * 1.05, y + math.sin(a) * r * ry * 1.05, z + h * (.55 + .45 * (1 - r * r)) + ((i * 5) % 4) * .012, mf[(i * 3 + i // 4) % 4], sz=0.85, sub=2)
def bac(w):
    def f(P):
        b, bf, t = T('bacb', 'A9764A'), T('bacf', '7E5433'), T('terre', '5A4030')
        I.bloc('Ba', 0.95, 0.36, 0.3, 0, 0, 0.03, b, bev=0.02); I.bloc('Bt', 0.87, 0.28, 0.02, 0, 0, 0.33, t, bev=0)
        for z in (0.05, 0.27): I.bloc('Bl%.2f' % z, 0.99, 0.4, 0.05, 0, 0, z, bf, bev=0.01)
        touffe('To', 0, 0, 0.36, 0.45, 0.17, 0.26, w, 1.1)
    return f
def vasque(w):
    def f(P):
        p, pf = T('pierre', 'DDD5C2'), T('pierreF', 'B9AF9A')
        I.cyl('Pi', 0.34, 0.1, 0, 0, 0, pf, seg=28); I.cyl('Pj', 0.16, 0.22, 0, 0, 0.1, p, seg=24); I.cyl('Va', 0.24, 0.24, 0, 0, 0.3, p, seg=32, r2=0.5); I.cyl('Vb', 0.52, 0.06, 0, 0, 0.53, pf, seg=32)
        touffe('To', 0, 0, 0.6, 0.46, 0.46, 0.4, w, 2.0)
    return f
def mur(w):
    def f(P):
        I.bloc('Ba', 0.62, 0.2, 0.15, 0, 0, 0.02, T('bacg', '8A5A3A'), bev=0.015); touffe('To', 0, 0, 0.19, 0.31, 0.11, 0.18, w, 0.75)
    return f
L = [('fl_bac', bac, 5, 2), ('fl_vasque', vasque, 5, 1), ('fl_mur', mur, 5, 2)]
def etapes():
    out = []
    for cle, g, k, n in L:
        for w in (0, 1):
            def e(cle=cle, g=g, k=k, n=n, w=w):
                I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(C.cpal())); g(w)(P); bpy.context.view_layer.update()
                return list(I.rendre_vues(cle, n_vues=n, k=k, pal=w, dossier=OUTD))
            out.append(e)
    return out
