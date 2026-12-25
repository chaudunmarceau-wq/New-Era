# prod_styles.py (v212) — les styles de la branche Construction : ils habillent toute la ville. Tout tient sur une case (2,2 unités).
#   Façades rafraîchies : co_house, co_etage, co_bourg (les mêmes maisons, repeintes de couleurs vives)
#   Moderne : mo_imm (immeuble à grandes baies), mo_tour (tour de verre), mo_grat (gratte-ciel)
#   Végétal : ve_mais (maison en bois, toit planté), ve_imm (immeuble en bois et plantes), ve_tour (tour forêt étroite)
#   Ancien : an_mais (maison en pierre), an_imm (immeuble en pierre à mansarde), an_palais (palais habité, dôme et verrière)
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_maison as PM, prod_village as PV
from prod_ameliorations import T
from prod_logements import tronc_pyramide, plate
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
def verre(): return T('stVerre', '7FB0CC', peint=False, rugo=0.12)
def dalle(nom, s, z, m, h=0.06, x=0, y=0): I.bloc(nom, s, s, h, x, y, z, m, bev=0.015)
def baies(nom, s, z, n, w, h, P, eteint=0.45, x=0, y=0):
    """Des vitrages sur les quatre faces ; certains restent éteints la nuit."""
    v = verre()
    for f, c, L, axe in B.faces_rect(s, s):
        nx, ny = I.FACES[f]
        for i in range(n):
            t = (i + .5) / n - .5; cx, cy = x + c[0] + axe[0] * L * t, y + c[1] + axe[1] * L * t; m = v if random.random() < eteint else P['vitre']
            I.bloc('%s%s%d' % (nom, f, i), 0.03 if nx else w, w if nx else 0.03, h, cx, cy, z, m, bev=0)
# ------------------------------------------------------------------ moderne
def mo_imm(P, n=5):
    he, s = 0.6, 1.62
    I.bloc('Soc', 1.8, 1.8, 0.08, 0, 0, 0, P['beton'], bev=0.02); I.bloc('Rdc', s - .16, s - .16, 0.72, 0, 0, 0.08, P['volet'], bev=0.02); baies('Vr', s - .16, 0.16, 2, 0.5, 0.52, P, 0.2)
    I.bloc('Pt', 0.05, 0.36, 0.6, s / 2 - .07, 0.0, 0.08, P['porte'], bev=0.01); I.bloc('Mq', 0.34, 0.7, 0.05, s / 2 + .04, 0, 0.72, P['cadre'], bev=0.015)
    z0 = 0.8
    for e in range(n):
        z = z0 + e * he; dalle('Da%d' % e, s + .2, z, P['cadre']); I.bloc('No%d' % e, s, s, he - .06, 0, 0, z + .06, P['mur'], bev=0.012)
        for f, c, L, axe in B.faces_rect(s, s):
            nx, ny = I.FACES[f]
            for i, (t, w) in enumerate(((-.31, .42), (.12, .74)) if e % 2 else ((-.12, .74), (.31, .42))):
                m = verre() if random.random() < .4 else P['vitre']; I.bloc('V%d%s%d' % (e, f, i), 0.03 if nx else w, w if nx else 0.03, he - .16, c[0] + axe[0] * L * t, c[1] + axe[1] * L * t, z + .1, m, bev=0)
            t = -.02 if e % 2 else -.02; q = (.46 if e % 2 else -.46); I.bloc('P%d%s' % (e, f), 0.05 if nx else .12, .12 if nx else 0.05, he - .06, c[0] + axe[0] * L * q, c[1] + axe[1] * L * q, z + .06, P['volet'], bev=0.01)
            # un balcon vitré un étage sur deux de chaque côté
            if (e + (1 if ny else 0)) % 2 == 0:
                px, py = c[0] + nx * .16 + axe[0] * .12, c[1] + ny * .16 + axe[1] * .12
                I.bloc('B%d%s' % (e, f), .3 if nx else .9, .9 if nx else .3, .05, px, py, z, P['cadre'], bev=.012); I.bloc('G%d%s' % (e, f), .02 if nx else .88, .88 if nx else .02, .15, px + nx * .14, py + ny * .14, z + .05, P['volet'], bev=.006)
    H = z0 + n * he; dalle('Toit', s + .2, H, P['cadre'], .1); I.bloc('Tg', s - .06, s - .06, .03, 0, 0, H + .09, P['gazon'], bev=.01); I.bloc('Ed', .6, .5, .36, -.35, .3, H + .1, P['volet'], bev=.02); dalle('EdT', .66, H + .46, P['cadre'], .04, -.35, .3)
    for k in range(3): I.bloc('Pa%d' % k, .3, .42, .03, .35, -.5 + k * .48, H + .2, P['panneau'], ry=.3, bev=.006)
    for x, y in ((.92, -.7), (.92, .72), (-.6, -.95)): B.buisson('Bu%.1f%.1f' % (x, y), x, y, r=.12)
def tourv(P, paliers, he, sommet):
    I.bloc('Soc', 1.95, 1.95, 0.08, 0, 0, 0, P['beton'], bev=0.02); z = 0.08; e = 0
    I.bloc('Hall', paliers[0][0] - .14, paliers[0][0] - .14, .66, 0, 0, z, P['volet'], bev=.02); baies('Vh', paliers[0][0] - .14, z + .06, 3, .4, .5, P, 0); I.bloc('Mq', .3, .8, .05, paliers[0][0] / 2 + .05, 0, .7, P['cadre'], bev=.012); z += .66
    for q, (s, n) in enumerate(paliers):
        for i in range(n):
            I.bloc('No%d' % e, s - .05, s - .05, he, 0, 0, z, P['mur'], bev=0); dalle('Da%d' % e, s, z, P['cadre'], .045); baies('V%d_' % e, s - .05, z + .07, 4 if s > 1.2 else 3, (s - .05) / (4 if s > 1.2 else 3) - .06, he - .1, P, .5); z += he; e += 1
        for a in (1, -1):
            for b in (1, -1): I.bloc('An%d%d%d' % (q, a, b), .09, .09, n * he, a * (s / 2 - .03), b * (s / 2 - .03), z - n * he, P['volet'], bev=.012)
        dalle('Cou%d' % q, s + .06, z, P['cadre'], .09)
        if q + 1 < len(paliers):
            for k in range(5): B.buisson('Bt%d%d' % (q, k), 0, 0, r=.09); K.objets()[-1].location = (s / 2 - .06, -.5 * s + .2 + k * s * .19, z + .08)
    sommet(P, z + .09)
def mo_tour(P):
    def som(P, z): I.bloc('Tg', 1.28, 1.28, .03, 0, 0, z, P['gazon'], bev=.01); I.bloc('Ed', .7, .6, .4, -.2, .2, z, P['volet'], bev=.02); I.cyl('Ant', .02, .8, -.2, .2, z + .4, P['metal'], seg=8)
    tourv(P, ((1.62, 8), (1.38, 3)), .44, som)
def mo_grat(P):
    def som(P, z):
        tronc_pyramide('Cour', .98, .98, .3, .3, 1.0, z, P['zinc']); I.cyl('Fle', .05, 1.2, 0, 0, z + .95, P['cadre'], seg=12, r2=.01); I.boule('Feu', .05, 0, 0, z + 2.15, T('stFeu', 'E0483C', peint=False, nuit='FF6A4A'), sub=2)
    tourv(P, ((1.68, 9), (1.4, 6), (1.08, 4)), .42, som)
# ------------------------------------------------------------------ végétal
def bardage(nom, sx, sy, z, h, P, pas=.11):
    for f, c, L, axe in B.faces_rect(sx, sy):
        nx, ny = I.FACES[f]
        for k in range(int(L / pas)): t = -L / 2 + pas / 2 + k * pas; I.bloc('%s%s%d' % (nom, f, k), .025 if nx else .02, .02 if nx else .025, h, c[0] + axe[0] * t + nx * .008, c[1] + axe[1] * t + ny * .008, z, P['boisF'], bev=0)
def ve_mais(P):
    sx, sy, hm, ht = 1.5, 1.8, 1.0, .62
    I.bloc('Soc', sx + .1, sy + .1, .14, 0, 0, 0, P['pierre'], bev=.03); I.bloc('Mur', sx, sy, hm, 0, 0, .14, P['bois'], bev=.02); bardage('Ba', sx, sy, .16, hm - .04, P)
    z0 = .14 + hm; I.prisme('Pi', [(-sx / 2, 0), (sx / 2, 0), (0, ht)], sy - .02, 'Y', P['bois'], x=0, y=0, z=z0); d = sx / 2 + .16; pe = math.atan2(ht, sx / 2); lp = math.hypot(d, ht * d / (sx / 2))
    for s in (1, -1):     # les deux pans, plantés d'herbe et de touffes
        cz = z0 + ht * (1 - d / 2 / (sx / 2)); I.bloc('Pl%d' % s, lp, sy + .3, .07, s * d / 2, 0, cz, P['boisF'], ry=s * pe, bev=.015); I.bloc('He%d' % s, lp - .05, sy + .24, .1, s * d / 2, 0, cz + .05, P['gazon'], ry=s * pe, bev=.04)
        for k in range(9):
            t = random.uniform(.18, .92); y = random.uniform(-.85, .85); nm = 'To%d%d' % (s, k); I.buisson(nm, 0, 0, r=random.uniform(.07, .12), tons=I.TONS_ARBRE if k % 3 else I.TONS_BUIS, n=90)
            for o in list(K.objets()):
                if o.name.startswith(nm): o.location = (s * d * t, y, z0 + ht * (1 - d * t / (sx / 2)) + .1)
    I.bloc('Fa', .12, sy + .3, .08, 0, 0, z0 + ht + .05, P['boisF'], bev=.02)
    I.fenetre('Ba1', '+x', sx / 2, -.35, .3, .62, .66, P, volets=False, croisillon=False); I.porte('Po', '+x', sx / 2, .45, .14, .34, .7, P, auvent=False)
    I.fenetre('G', '-y', 0, -sy / 2, .4, .7, .56, P, volets=False, croisillon=False); I.fenetre('Gh', '-y', 0, -sy / 2, 1.24, .36, .26, P, volets=False, croisillon=False)
    I.fenetre('H', '+y', 0, sy / 2, .45, .5, .46, P, volets=False); I.fenetre('Hh', '+y', 0, sy / 2, 1.24, .36, .26, P, volets=False, croisillon=False)
    for y in (-.45, .45): I.fenetre('A%.1f' % y, '-x', -sx / 2, y, .45, .4, .46, P, volets=False)
    for k, (x, y) in enumerate(((.88, -.75), (.9, .05), (-.4, -1.02), (.5, -1.0))): B.buisson('Bu%d' % k, x, y, r=.12)
    I.bloc('Jar', .16, .5, .12, .86, -.35, 0, P['boisF'], bev=.02); [I.boule('Fl%d' % k, .045, .86, -.53 + k * .09, .16, random.choice(P['fleurs']), sub=2) for k in range(5)]
def plantes(nom, s, z, e, P, N=11):
    for k in range(N):
        if (e * 5 + k * 3) % 5 == 0: continue
        a = k * 2 * math.pi / N + e * .37; ux, uy = math.cos(a), math.sin(a); m = max(abs(ux), abs(uy)); nm = '%s%d_%d_' % (nom, e, k)
        if (e * 3 + k) % 7: I.buisson(nm, ux / m * s * .47, uy / m * s * .47, r=.1 + .035 * ((e + k) % 3), tons=I.TONS_ARBRE if (e + k) % 2 else I.TONS_BUIS, n=100)
        else: I.arbre(nm, ux / m * s * .45, uy / m * s * .45, h=.5, r=.19)
        for o in list(K.objets()):
            if o.name.startswith(nm): o.location.z += z
def vegetal(P, n, he, s, balc):
    I.bloc('Soc', 1.9, 1.9, .07, 0, 0, 0, P['pierre'], bev=.02); I.bloc('Rdc', s, s, .7, 0, 0, .07, P['mur'], bev=.02); baies('Vr', s, .16, 2, .46, .48, P, .1); I.bloc('Pt', .05, .34, .58, s / 2 + .01, 0, .07, P['porte'], bev=.01); z0 = .77
    for e in range(n):
        z = z0 + e * he; dx = .07 * (1 if e % 2 else -1); I.bloc('No%d' % e, s, s, he, 0, 0, z, P['bois'] if (e % 3) else P['mur'], bev=.01); baies('V%d_' % e, s, z + .11, 3, .34, he - .2, P, .4); I.bloc('Ba%d' % e, balc, balc, .06, dx, -dx, z - .02, P['cadre'], bev=.02); plantes('Ve', balc, z + .03, e, P)
    H = z0 + n * he; I.bloc('To', balc, balc, .1, 0, 0, H, P['cadre'], bev=.02); I.bloc('Tg', balc - .1, balc - .1, .04, 0, 0, H + .08, P['gazon'], bev=.02)
    for k, (x, y, h) in enumerate(((-.4, .35, .95), (.4, -.3, .8), (.35, .5, .6), (-.45, -.45, .65))):
        nm = 'At%d_' % k; I.arbre(nm, x, y, h=h, r=.3)
        for o in list(K.objets()):
            if o.name.startswith(nm): o.location.z += H + .1
    for k, (x, y) in enumerate(((1.0, -.7), (1.0, .7), (-.6, -1.0))): B.buisson('Bu%d' % k, x, y, r=.13)
def ve_imm(P, n=4): vegetal(P, n, .6, 1.5, 1.82)
def ve_tour(P): vegetal(P, 10, .5, 1.36, 1.72)
# ------------------------------------------------------------------ ancien
def pierres(nom, sx, sy, z, h, P, rang=.15):
    """Des pierres de taille apparentes, de trois tons."""
    M = [P['pierre'], T('stPi2', 'BFB19A'), T('stPi3', 'E0D5BF')]
    for f, c, L, axe in B.faces_rect(sx, sy):
        nx, ny = I.FACES[f]
        for r in range(int(h / rang)):
            t = -L / 2 + (.12 if r % 2 else 0)
            while t < L / 2 - .05:
                w = min(random.uniform(.18, .34), L / 2 - t)
                if random.random() < .62: I.bloc('%s%s%d_%.2f' % (nom, f, r, t), .035 if nx else w - .025, w - .025 if nx else .035, rang - .025, c[0] + axe[0] * (t + w / 2), c[1] + axe[1] * (t + w / 2), z + r * rang + .01, random.choice(M), bev=.012)
                t += w
def an_mais(P):
    sx, sy, hm, ht = 1.46, 1.78, 1.12, 1.05
    I.bloc('Soc', sx + .14, sy + .14, .14, 0, 0, 0, P['pierre'], bev=.03); I.bloc('Mur', sx, sy, hm, 0, 0, .14, P['mur'], bev=.02); pierres('Pi', sx, sy, .16, hm, P)
    z0 = .14 + hm; I.toit('Toit', 0, 0, z0, sx, sy, ht, P['toit'], P['toit2'], P['mur'], faite='Y', debord=.12, rangs=9, tuile=.17); B.cheminee('Ch', -.3, .55, z0 + .35, z0 + ht + .28, P, l=.26); B.cheminee('Ch2', -.3, -.6, z0 + .35, z0 + ht + .2, P, l=.22)
    for y in (-.42, .42):      # deux lucarnes de pierre
        I.bloc('Lu%.1f' % y, .34, .36, .4, .47, y, z0 + .12, P['pierre'], bev=.02); I.prisme('LuT%.1f' % y, [(-.24, 0), (.24, 0), (0, .24)], .42, 'X', P['toit'], x=.47, y=y, z=z0 + .52); I.fenetre('LuF%.1f' % y, '+x', .64, y, z0 + .19, .19, .25, P, volets=False)
    I.porte('Po', '+x', sx / 2, 0, .14, .36, .72, P, auvent=False); I.bloc('Li', .1, .56, .1, sx / 2 + .03, 0, .9, P['pierre'], bev=.03)
    for y in (-.56, .56): I.fenetre('F%.1f' % y, '+x', sx / 2, y, .46, .26, .5, P, jardiniere=True)
    for f, s in (('-y', -1), ('+y', 1)):
        for x in (-.34, .34): I.fenetre('G%s%.1f' % (f, x), f, x, s * sy / 2, .46, .26, .5, P)
        I.fenetre('Gh%s' % f, f, 0, s * sy / 2, z0 + .2, .26, .36, P, volets=False)
    for y in (-.5, .1, .6): I.fenetre('A%.1f' % y, '-x', -sx / 2, y, .46, .24, .46, P)
    nm = 'Li_'; [I.buisson('%s%d' % (nm, k), .8, -.86 + .03 * k, r=.1, n=90) for k in range(2)]; I.pot('P1', .92, .3, P); I.pot('P2', .92, -.28, P)
def pierre_imm(P, n, he=.56, S=1.78):
    h0 = .78; I.bloc('Soc', S + .08, S + .08, .07, 0, 0, 0, P['pierre'], bev=.02); I.bloc('Rdc', S, S, h0, 0, 0, .07, P['pierre'], bev=.02); z1 = .07 + h0; H = z1 + n * he; I.bloc('Corps', S, S, n * he, 0, 0, z1, P['mur'], bev=.02)
    for f, c, L, axe in B.faces_rect(S, S):
        nx, ny = I.FACES[f]
        for i in range(3):
            t = (i + .5) / 3 - .5; x, y = c[0] + axe[0] * L * t, c[1] + axe[1] * L * t
            if f == '+x' and i == 1: I.porte('Po', f, x, y, .07, .36, .64, P, auvent=False); continue
            I.fenetre('V%s%d' % (f, i), f, x, y, .16, .42, .48, P, volets=False, croisillon=False)
            if f in ('+x', '-y'): B.store('S%s%d' % (f, i), f, x, y, .68, .48, P, m=P['volet'], prof=.2)
        for e in range(n):
            z = z1 + e * he + .09; B.rangee('E%d%s' % (e, f), f, c, L, axe, 4, z, .2, .38, P, volets=False)
            if e in (1, n - 1): B.balcon_fer('BF%d%s' % (e, f), f, c[0], c[1], z - .03, L - .1, P, prof=.13)
        I.bloc('Co%s' % f, .1 if nx else L + .1, L + .1 if nx else .1, .09, c[0] + nx * .03, c[1] + ny * .03, H - .04, P['pierre'], bev=.02); I.bloc('Bd%s' % f, .06 if nx else L + .05, L + .05 if nx else .06, .06, c[0] + nx * .02, c[1] + ny * .02, z1 - .03, P['pierre'], bev=.012)
    return H, S
def mansarde(P, H, S):
    tronc_pyramide('Man', S, S, S - .42, S - .42, .5, H + .04, P['zinc']); tronc_pyramide('Ter', S - .42, S - .42, S - .9, S - .9, .16, H + .54, P['zinc'])
    for f, c, L, axe in B.faces_rect(S, S):
        nx, ny = I.FACES[f]
        for i in range(3):
            t = ((i + .5) / 3 - .5) * .84; x, y = c[0] - nx * .12 + axe[0] * L * t, c[1] - ny * .12 + axe[1] * L * t; I.bloc('Lu%s%d' % (f, i), .2 if nx else .24, .24 if nx else .2, .3, x, y, H + .08, P['mur'], bev=.015); I.prisme('LT%s%d' % (f, i), [(-.16, 0), (.16, 0), (0, .12)], .24, 'X' if nx else 'Y', P['zinc'], x=x, y=y, z=H + .38); I.fenetre('LF%s%d' % (f, i), f, x + nx * .1, y + ny * .1, H + .13, .12, .18, P, volets=False)
def an_imm(P, n=4):
    H, S = pierre_imm(P, n); mansarde(P, H, S)
    for x, y in ((-.45, -.4), (-.45, .5), (.4, .5)): B.cheminee('Ch%.1f%.1f' % (x, y), x, y, H + .4, H + 1.0, P, l=.2)
def an_palais(P):
    H, S = pierre_imm(P, 4); cu = P['volet']
    # une grande verrière sur le toit, un dôme de cuivre à l'angle
    I.bloc('Ter', S, S, .08, 0, 0, H + .03, P['pierre'], bev=.02); I.prisme('Ver', [(-.55, 0), (.55, 0), (.55, .3), (0, .72), (-.55, .3)], 1.1, 'Y', P['vitre'], x=-.22, y=.28, z=H + .1)
    for k in range(6): I.prisme('VeN%d' % k, [(-.57, 0), (.57, 0), (.57, .31), (0, .75), (-.57, .31)], .035, 'Y', P['cadre'], x=-.22, y=-.26 + k * .216, z=H + .1)
    I.bloc('VeF', .05, 1.14, .05, -.22, .28, H + .82, P['cadre'], bev=.01)
    x, y = S / 2 - .22, -S / 2 + .22; I.cyl('Tou', .36, H - .5, x, y, .5, P['mur'], seg=36); 
    for e in range(4):
        z = .85 + e * .56 + .1; I.cyl('TB%d' % e, .385, .05, x, y, z - .08, P['pierre'], seg=36)
        for a in (-1.35, -.785, -.2): I.bloc('TV%d%.1f' % (e, a), .03, .17, .36, x + math.cos(a) * .355, y + math.sin(a) * .355, z, P['vitre'], rz=a, bev=0)
    I.cyl('Tam', .39, .22, x, y, H, P['pierre'], seg=36); I.boule('Dom', .38, x, y, H + .22, cu, sz=1.25, sub=4); I.cyl('Lan', .08, .2, x, y, H + .66, P['pierre'], seg=14); I.cyl('Fle', .05, .3, x, y, H + .86, cu, seg=12, r2=.005)
    for a, b in ((.5, .75), (-.72, -.72)): I.pot('Pt%.1f' % a, a, b, P, r=.09); [setattr(o, 'location', (o.location.x, o.location.y, o.location.z + H + .1)) for o in list(K.objets()) if o.name.startswith('Pt%.1f' % a)]
# ------------------------------------------------------------------ façades rafraîchies
VIF = [dict(mur='F3C56B', toit='C9603E', volet='4E8068', porte='3F6A56'), dict(mur='A9CFE2', toit='B9573A', volet='FBF7EC', porte='3E6E92'), dict(mur='F0A896', toit='6A7486', volet='FBF7EC', porte='8A3E3A'), dict(mur='BCD69E', toit='B0593E', volet='FBF7EC', porte='4E7A46')]
def co(t):
    def f(pi):
        q = VIF[pi]; g = lambda h, v: I._hex([c * v for c in I._rgb(h)])
        if t == 'house': PM.maison(PM.palette(dict(mur=q['mur'], mur2=g(q['mur'], .94), volet=q['volet'], volet_f=g(q['volet'], .82), toit=q['toit'], toit2=g(q['toit'], .87), porte=q['porte'], porte_f=g(q['porte'], .85))))
        else: (PV.etage if t == 'etage' else PV.bourg)(B.Pal('co%s%d' % (t, pi), B.couleurs_derivees(q)), False)
    return f
MOD = [dict(mur='F4F2EC', volet='B5814E', porte='3A3A40', cadre='FBFAF6'), dict(mur='D6DADD', volet='4A525C', porte='D06A3E', cadre='F2F4F5'), dict(mur='EFE0C6', volet='C06A48', porte='3F6A56', cadre='FBF6EA')]
GLA = [dict(mur='5F8FB0', volet='E8EDF0', cadre='F4F7F8', porte='3A3A40', zinc='B8C6D0'), dict(mur='4E7E86', volet='C9A66A', cadre='F1E9D8', porte='5A4030', zinc='D0B070')]
VEG = [dict(mur='F1ECDD', bois='C0935E', boisF='8E6238', porte='4E7A46'), dict(mur='E2E6D6', bois='8E6A48', boisF='63452C', porte='C8643C'), dict(mur='F4EAD6', bois='D8AE74', boisF='A67844', porte='3F6E8A')]
ANC = [dict(mur='E2D3B4', pierre='CDBE9F', toit='56627A', volet='7E3A34', porte='5A3A28'), dict(mur='DCC8A8', pierre='C6B08C', toit='7A5648', volet='4E6E5A', porte='3E5A4A'), dict(mur='D8D2C4', pierre='BEB6A6', toit='46525E', volet='41618A', porte='34506E')]
PAL = [dict(mur='F0E3C8', pierre='DECFAE', volet='5FA38E', porte='4A3A30', toit='5FA38E'), dict(mur='F3E8D8', pierre='E2D2BC', volet='C9A24A', porte='5A2E3A', toit='C9A24A')]
HAU = [dict(mur='F2E6CC', pierre='E2D4B6', volet='3F6A56', porte='3A3A40', zinc='7C8896'), dict(mur='F0DCC4', pierre='DCC6A2', volet='8A2E3A', porte='5A3A28', zinc='8A94A0'), dict(mur='F4ECDC', pierre='E6DCC8', volet='2F4A6E', porte='2F4A6E', zinc='6E7A88')]
TYPES = [('mo_im3', lambda P: mo_imm(P, 3), MOD, 4), ('ve_im2', lambda P: ve_imm(P, 2), VEG, 4), ('an_im3', lambda P: an_imm(P, 2), HAU, 4), ('mo_imm', mo_imm, MOD, 4), ('mo_tour', mo_tour, GLA, 3), ('mo_grat', mo_grat, GLA, 3), ('ve_mais', ve_mais, VEG, 4), ('ve_imm', ve_imm, VEG[:2], 4), ('ve_tour', ve_tour, VEG[:1], 3), ('an_mais', an_mais, ANC, 4), ('an_imm', an_imm, HAU, 4), ('an_palais', an_palais, PAL, 4)]
def etapes(quoi='', essai=False):
    Q = [q for q in quoi.split(',') if q]; out = []
    for cle, f, pals, k in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pals=pals, k=k):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(pals[0])); f(P); bpy.context.view_layer.update()
            return list(B.rendre(cle, P, pals[:1] if essai else pals, n_vues=1 if essai else 4, k=k, dossier=OUTD))
        out.append(e)
    for t in ('house', 'etage', 'bourg'):
        for pi in range(1 if essai else 4):
            if Q and 'co_' + t not in Q: continue
            def e(t=t, pi=pi):
                I.scene(); random.seed(11); K.debut('COL_co'); co(t)(pi); bpy.context.view_layer.update(); return list(I.rendre_vues('co_' + t, n_vues=1 if essai else 4, k=4, pal=pi, dossier=OUTD))
            out.append(e)
    return out
