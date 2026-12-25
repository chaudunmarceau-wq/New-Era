# prod_normes.py (v207) — ce qu'on voit dans la ville quand une norme est prise.
#   no_affiche p0 : économiser l'eau (bleu, une goutte) · p1 : moins de déchets (vert, un tri) — 2 vues, au bord du trottoir
#   no_cuve : récupérateur d'eau de pluie · no_corbeille : corbeilles de tri de rue · no_brun : conteneur à compost · no_borne : borne du réseau d'eau neuf
#   v_policevelo : police à vélo · v_btri / v_borg / v_binc : camions qui emmènent nos déchets à la région
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_gens as G, prod_commerces as C, prod_transports as TR
from prod_ameliorations import T, tuyau
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
def goutte(r, n=28):
    return [(math.sin(t) * math.sin(t / 2) ** 1.4 * r * 1.25, math.cos(t) * r * 1.3) for t in (i * 2 * math.pi / n for i in range(n))]
def affiche(w):
    def f(P):
        bois, bl, fo = T('noBois', '8A5E3A'), T('noBl', 'FBF8EE'), (T('noBleu', '2F86C9'), T('noVert', '3F9E57'))[w]
        for s in (1, -1): I.bloc('Po%d' % s, 0.09, 0.09, 1.55, 0, s * .52, 0, bois, bev=0.015); I.bloc('Pc%d' % s, 0.14, 0.14, 0.06, 0, s * .52, 1.55, bois, bev=0.015)
        I.bloc('Ca', 0.1, 1.06, 0.92, 0, 0, 0.55, bl, bev=0.02); I.bloc('Toi', 0.26, 1.24, 0.07, 0, 0, 1.5, bois, bev=0.02)
        for s in (1, -1):
            I.bloc('Fo%d' % s, 0.012, 0.94, 0.8, s * .054, 0, 0.61, fo, bev=0.01)
            if w == 0: I.prisme('Go%d' % s, [(x, z + 1.0) for x, z in goutte(.24)], 0.014, 'X', bl, x=s * .063, y=0, z=0)
            else:
                for k in range(3):       # trois flèches qui tournent
                    a = k * 2.094 + .5; p = lambda t, r: (math.cos(t) * r, math.sin(t) * r + 1.02); pts = [p(a + j * .25, .25) for j in range(6)] + [p(a + 1.55, .31)] + [p(a + 1.85, .2)] + [p(a + 1.4, .1)] + [p(a + j * .25, .15) for j in range(5, -1, -1)]
                    I.prisme('Fl%d%d' % (s, k), pts, 0.014, 'X', bl, x=s * .063, y=0, z=0)
                I.bloc('Li%d' % s, 0.014, 0.6, 0.05, s * .063, 0, 0.65, bl, bev=0)
    return f
def cuve(P):
    v, vf, m = T('noCuve', '4E9A5E'), T('noCuveF', '3A7A48'), T('noMet', 'B8C0C6', rugo=.3)
    I.bloc('So', 0.5, 0.5, 0.12, 0, 0, 0, T('noSoc', 'B9B2A2'), bev=0.02); I.cyl('Cu', 0.23, 0.62, 0, 0, 0.12, v, seg=28)
    for z in (0.2, 0.42, 0.64): I.cyl('An%.1f' % z, 0.245, 0.04, 0, 0, z, vf, seg=28)
    I.cyl('Co', 0.25, 0.05, 0, 0, 0.74, vf, seg=28); I.cyl('Ro', 0.03, 0.12, 0.2, -0.05, 0.26, m, seg=10, axis='X'); tuyau('De', [(-.05, .02, .78), (-.05, .02, 1.25), (-.22, .02, 1.4)], 0.035, m)
def corbeille(P):
    g = T('noGris', '5C666E')
    for k, (c, cf) in enumerate((('F2C733', 'D2A51F'), ('3F9E57', '2F7E44'))):
        y = -.23 + k * .46; I.cyl('Pi%d' % k, 0.05, 0.14, 0, y, 0, g, seg=12); I.cyl('Cu%d' % k, 0.17, 0.5, 0, y, 0.12, T('noC%d' % k, c), seg=26, r2=0.2); I.cyl('An%d' % k, 0.215, 0.06, 0, y, 0.6, T('noD%d' % k, cf), seg=26); I.cyl('Tr%d' % k, 0.15, 0.02, 0, y, 0.655, T('noNoir', '2C3036'), seg=24)
    I.bloc('Ba', 0.05, 0.94, 0.05, -.2, 0, 0.45, g, bev=0.01)
    for s in (1, -1): I.bloc('Pq%d' % s, 0.05, 0.05, 0.5, -.2, s * .45, 0, g, bev=0.01)
def brun(P):
    b, bf, n = T('noBrun', '9A6236'), T('noBrunF', '774823'), T('noNoir', '2C3036')
    I.bloc('Co', 0.52, 0.78, 0.6, 0, 0, 0.1, b, bev=0.04); I.bloc('Cv', 0.58, 0.84, 0.09, 0, 0, 0.7, bf, bev=0.03)
    for x in (.18, -.18):
        for y in (.28, -.28): I.cyl('Ro%.1f%.1f' % (x, y), 0.06, 0.05, x, y - .025, 0.06, n, seg=14, axis='Y')
    I.prisme('Fe', [(0, -.16), (.13, -.02), (.12, .13), (0, .2), (-.12, .13), (-.13, -.02)], 0.014, 'X', T('noFeu', '9CCB5A'), x=.267, y=0, z=.42); I.bloc('Ne', 0.018, 0.018, 0.34, .272, 0, .25, bf, bev=0)
def borne(P):
    b, bf, bl = T('noBorne', '2F86C9', rugo=.35), T('noBorneF', '1F649C'), T('noBl', 'FBF8EE')
    I.cyl('So', 0.17, 0.07, 0, 0, 0, bf, seg=24); I.cyl('Co', 0.11, 0.5, 0, 0, 0.06, b, seg=24); I.cyl('An', 0.14, 0.06, 0, 0, 0.5, bf, seg=24); I.boule('Te', 0.13, 0, 0, 0.58, b, sz=.8, sub=3); I.cyl('Bl', 0.114, 0.07, 0, 0, 0.36, bl, seg=24)
    for s in (1, -1): I.cyl('Pr%d' % s, 0.055, 0.09, 0, s * .1 - (.09 if s < 0 else 0), 0.27, bf, seg=16, axis='Y')
    I.cyl('Pf', 0.065, 0.1, 0.09, 0, 0.27, bf, seg=16, axis='X')
def camera(P):
    g, w, n, b = T('noMat', '59636C'), T('noBl', 'FBF8EE'), T('noNoir', '2C3036'), T('noBleu', '2F86C9')
    I.cyl('So', 0.13, 0.08, 0, 0, 0, g, seg=18); I.cyl('Ma', 0.045, 1.95, 0, 0, 0.05, g, seg=14); I.bloc('Br', 0.07, 0.62, 0.06, 0, 0, 1.92, g, bev=0.015)
    for s in (1, -1):
        y = s * .3; I.cyl('Pi%d' % s, 0.03, 0.1, 0, y, 1.84, g, seg=10); I.bloc('Ca%d' % s, 0.42, 0.19, 0.18, 0.06, y, 1.66, w, bev=0.03); I.bloc('Vi%d' % s, 0.5, 0.23, 0.035, 0.09, y, 1.84, w, bev=0.01)
        I.cyl('Ob%d' % s, 0.07, 0.03, 0.265, y, 1.75, n, seg=18, axis='X'); I.bloc('Bl%d' % s, 0.1, 0.195, 0.185, -0.08, y, 1.658, b, bev=0.01)
    I.bloc('Pa', 0.03, 0.34, 0.34, 0.06, 0, 1.12, b, bev=0.02); I.bloc('Pb', 0.012, 0.17, 0.11, 0.08, -.02, 1.24, w, bev=0.01); I.prisme('Pc', [(.05, 1.295), (.12, 1.34), (.12, 1.24)], 0.012, 'X', w, x=.08, y=0, z=0)
def policevelo(P):
    bl, bf = T('noPol', '24427E'), T('noPolF', 'F4F6F8'); TR.velo_seul(P, bf); TR.cycliste(P, bl, bl)
    I.cyl('Bri', 0.1, 0.022, 0.05, 0, 0.765, bf, seg=22); I.bloc('Sac', 0.17, 0.24, 0.13, -0.22, 0, 0.27, bl, bev=0.02); I.bloc('Ban', 0.175, 0.245, 0.035, -0.22, 0, 0.32, bf, bev=0)
    G.boudin('Gil', (-0.035, -0.001, 0.52), (-0.03, 0.001, 0.56), 0.098, 0.098, bf)
def camion(c, cf, tag):
    def f(P):
        vrai = I.mat
        def mat(n, h, *a, **k):
            if n in ('ben_vert', 'ben_vertF'): return vrai('%s_%s' % (n, tag), c if n == 'ben_vert' else cf, *a, **k)
            return vrai(n, h, *a, **k)
        I.mat = mat
        try: G.benne()
        finally: I.mat = vrai
    return f
VEH = [('policevelo', policevelo), ('btri', camion('F2C733', 'D2A51F', 'tri')), ('borg', camion('9A6236', '774823', 'org')), ('binc', camion('E0703A', 'B8542A', 'inc'))]
OBJ = [('no_camera', camera, 0, 2), ('no_affiche', affiche(0), 0, 2), ('no_affiche', affiche(1), 1, 2), ('no_cuve', cuve, 0, 1), ('no_corbeille', corbeille, 0, 2), ('no_brun', brun, 0, 2), ('no_borne', borne, 0, 1)]
def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]; out = []
    for t, f in VEH:
        if Q and t not in Q: continue
        def e(t=t, f=f):
            I.scene(); random.seed(3); K.debut('COL_veh'); f(TR.tons()); bpy.context.view_layer.update(); I.filtre(True); r = G.vues('v_' + t, 6); I.filtre(False); return list(r)
        out.append(e)
    for cle, f, w, n in OBJ:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, w=w, n=n):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(C.cpal())); f(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=n, k=5, pal=w, dossier=OUTD))
        out.append(e)
    return out
