# prod_village.py — les maisons simples du village (v193) : crépi, tuiles, volets ; pas de colombages ni de cubes.
#   house      : la petite maison (une palette de plus)          fr_etage : la maison à étage
#   fr_bourg   : la maison de bourg avec son garage              chacune en 4 palettes × 4 vues, + la variante à panneaux
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_maison as PM
from prod_logements import lucarne
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
PALS = [dict(mur='F4EDDC', toit='C9694A', volet='7C94A6', porte='5E7484'), dict(mur='EBDCBE', toit='B0593E', volet='8A6A4C', porte='6E5038'),
        dict(mur='F0E9E0', toit='6A7282', volet='F6F2E8', porte='7A4238'), dict(mur='E9D0B4', toit='A8664A', volet='6E8C6A', porte='4E6A52')]
def solaires(P, n, x0, larg, z0, h, y0, pas, dec=0.0):
    """Des panneaux posés sur le pan +x d'un toit au faîtage selon y."""
    pente = math.atan2(h, larg / 2)
    for i in range(n):
        for j in range(2):
            d = larg / 2 * (0.68 - j * 0.4); zz = z0 + h * (1 - d / (larg / 2)) + 0.035
            I.bloc('Pan%d%d' % (i, j), 0.3, pas * 0.92, 0.035, x0 + d, y0 + i * pas, zz, P['panneau'], ry=pente, bev=0.008)
            I.bloc('PanC%d%d' % (i, j), 0.32, pas * 0.96, 0.025, x0 + d, y0 + i * pas, zz - 0.012, P['alu'], ry=pente, bev=0.006)
def angles(P, sx, sy, z, h, x=0, y=0):
    for a in (1, -1):
        for b in (1, -1): I.bloc('An%d%d%.1f' % (a, b, y), 0.1, 0.1, h, x + a * (sx / 2 - 0.02), y + b * (sy / 2 - 0.02), z, P['pierre'], bev=0.018)
def etage(P, sol):
    sx, sy = 1.42, 1.72
    I.bloc('Socle', sx + .14, sy + .14, 0.16, 0, 0, 0, P['pierre'], bev=0.035); I.bloc('Murs', sx, sy, 1.62, 0, 0, 0.16, P['mur'], bev=0.03)
    I.bloc('Band', sx + .035, sy + .035, 0.05, 0, 0, 0.95, P['mur2'], bev=0.012); I.bloc('Corn', sx + .06, sy + .06, 0.06, 0, 0, 1.74, P['mur2'], bev=0.015); angles(P, sx, sy, 0.16, 1.58)
    I.toit('Toit', 0, 0, 1.79, sx, sy, 0.62, P['toit'], P['toit2'], P['mur2'], faite='Y', debord=0.13, rangs=6, tuile=0.2)
    B.cheminee('Chem', -0.33, 0.48, 1.95, 2.56, P)
    I.porte('Porte', '+x', sx / 2, 0, 0.16, 0.32, 0.6, P)
    for y in (-0.55, 0.55): I.fenetre('R%.1f' % y, '+x', sx / 2, y, 0.42, 0.26, 0.38, P, jardiniere=(y < 0))
    for y in (-0.55, 0, 0.55): I.fenetre('E%.1f' % y, '+x', sx / 2, y, 1.16, 0.24, 0.36, P)
    for s, f in ((-1, '-y'), (1, '+y')):
        for x in (-0.36, 0.36):
            I.fenetre('G%d%.1f' % (s, x), f, x, s * sy / 2, 0.42, 0.24, 0.38, P); I.fenetre('Ge%d%.1f' % (s, x), f, x, s * sy / 2, 1.16, 0.24, 0.36, P)
        I.fenetre('Oe%d' % s, f, 0, s * sy / 2, 1.9, 0.17, 0.19, P, volets=False)
    for y in (-0.45, 0.45): I.fenetre('B%.1f' % y, '-x', -sx / 2, y, 0.42, 0.26, 0.38, P); I.fenetre('Be%.1f' % y, '-x', -sx / 2, y, 1.16, 0.24, 0.36, P)
    I.pot('Pot', 0.9, 0.3, P)
    if sol: solaires(P, 3, 0, sx, 1.79, 0.62, -0.46, 0.46)
def bourg(P, sol):
    # le corps de logis, un étage sous les combles, et le garage à côté
    sx, sy, y = 1.44, 1.3, -0.33
    I.bloc('Socle', sx + .14, 2.02, 0.12, 0, 0, 0, P['pierre'], bev=0.03); I.bloc('Murs', sx, sy, 1.12, 0, y, 0.12, P['mur'], bev=0.03)
    I.bloc('Corn', sx + .05, sy + .04, 0.05, 0, y, 1.2, P['mur2'], bev=0.012); angles(P, sx, sy, 0.12, 1.08, 0, y)
    I.toit('Toit', 0, y, 1.23, sx, sy, 0.84, P['toit'], P['toit2'], P['mur2'], faite='Y', debord=0.12, rangs=7, tuile=0.2)
    B.cheminee('Chem', -0.3, -0.72, 1.5, 2.2, P); lucarne('Luc', '+x', 0.5, y, 1.36, P, w=0.32, h=0.3)
    I.bloc('Gar', 1.2, 0.68, 0.74, -0.06, 0.65, 0.1, P['mur'], bev=0.025)
    I.toit('ToitG', -0.06, 0.65, 0.84, 1.2, 0.68, 0.42, P['toit'], P['toit2'], P['mur2'], faite='Y', debord=0.1, rangs=5, tuile=0.2)
    I.bloc('PG', 0.04, 0.5, 0.5, 0.545, 0.65, 0.12, P['volet'], bev=0.01)
    for k in range(4): I.bloc('PGl%d' % k, 0.05, 0.48, 0.012, 0.548, 0.65, 0.22 + k * 0.11, P['volet_f'], bev=0)
    I.bloc('Alle', 0.42, 0.5, 0.03, 0.82, 0.65, 0.0, P['pierre'], bev=0.01)
    I.porte('Porte', '+x', sx / 2, y + 0.38, 0.12, 0.3, 0.62, P); I.fenetre('F1', '+x', sx / 2, y - 0.28, 0.42, 0.36, 0.4, P, jardiniere=True)
    for x in (-0.36, 0.34): I.fenetre('G%.1f' % x, '-y', x, y - sy / 2, 0.42, 0.28, 0.4, P)
    I.fenetre('Gh', '-y', 0, y - sy / 2, 1.34, 0.24, 0.3, P); I.fenetre('Hh', '+y', 0, y + sy / 2, 1.4, 0.22, 0.26, P, volets=False)
    I.fenetre('Gg', '+y', -0.06, 0.99, 0.4, 0.26, 0.24, P, volets=False)
    for k in (-0.62, 0.0): I.fenetre('B%.1f' % k, '-x', -sx / 2, k, 0.42, 0.28, 0.4, P)
    B.buisson('Bu', 0.86, -0.92, r=0.12)
    if sol: solaires(P, 1, 0, sx, 1.23, 0.84, y - 0.42, 0.4); 
    if sol:
        pente = math.atan2(0.42, 0.6)
        for j in range(2): I.bloc('PanG%d' % j, 0.34, 0.28, 0.03, 0.26, 0.5 + j * 0.3, 0.84 + 0.42 * (1 - 0.32 / 0.6) + 0.04, P['panneau'], ry=pente, bev=0.008)
def etapes(quoi=('fr_etage', 'fr_bourg', 'house'), pals=range(4), sols=(False, True)):
    L = []
    def e(t, pi, s):
        def g():
            I.scene(); random.seed(11); K.debut('COL_' + t); cle = t + ('_s' if s else '')
            if t == 'house':
                q = PALS[1]; f = lambda h, v: I._hex([c * v for c in I._rgb(h)])
                P = PM.palette(dict(mur=q['mur'], mur2=f(q['mur'], .94), volet=q['volet'], volet_f=f(q['volet'], .82), toit=q['toit'], toit2=f(q['toit'], .87), porte=q['porte'], porte_f=f(q['porte'], .85))); PM.maison(P, solaire=s)
            else: P = B.Pal('%s%d' % (cle, pi), B.couleurs_derivees(PALS[pi])); (etage if t == 'fr_etage' else bourg)(P, s)
            bpy.context.view_layer.update(); return list(I.rendre_vues(cle, n_vues=4, k=4, pal=pi, dossier=OUTD))
        return g
    for t in quoi:
        for pi in ([3] if t == 'house' else pals):
            for s in sols: L.append(e(t, pi, s))
    return L
