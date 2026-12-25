# prod_installations.py — la station d'épuration et le centre de recyclage (emprise 2×2, 4 vues), DA illustrée (v192)
import bpy, bmesh, math, random, os
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
def pal(cle, **kw):
    c = dict(herbe='7FB450', eau='4FA6C4', eauS='7A9A62', ecume='EAF6F6', chemin='E2D8C2', fonte='3C4046', blanc='F4F4EE', jaune='F2C23E', bleuB='3E86C8', vertB='4E9E5A',
             brun='8A6244', gris='A8B0B6', carton='C89A66', plast='7FB8D8', plast2='F0D26A', alum='C4CCD2', bardage='E9DFC8', bardage2='6FA36A', rouge='D8604A')
    c.update(kw); P = B.Pal(cle, B.couleurs_derivees(c))
    for n in P['panneau'].node_tree.nodes:      # des panneaux mats : pas de reflet blanc du ciel
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Roughness'].default_value = 0.8; n.inputs['Specular IOR Level'].default_value = 0.1
    return P
def parterre(P, x, y, n=5, r=0.09):
    for k in range(n): I.boule('Fl%f%f%d' % (x, y, k), r * random.uniform(.4, .6), x + random.uniform(-r, r) * 1.6, y + random.uniform(-r, r) * 1.6, 0.13, random.choice(P['fleurs']), sub=2)
def cloture(P, S, trous=()):
    for face in range(4):
        n = 9
        for k in range(n):
            t = -S + (k + .5) * 2 * S / n
            if any(f == face and a <= t <= b for f, a, b in trous): continue
            x, y = ((S, t), (t, S), (-S, t), (t, -S))[face]; sx, sy = (0.025, 2 * S / n) if face % 2 == 0 else (2 * S / n, 0.025)
            for z in (0.16, 0.27): I.bloc('Cl%d%d%d' % (face, k, z * 100), sx, sy, 0.025, x, y, z, P['bois'], bev=0.006)
            I.cyl('Po%d%d' % (face, k), 0.028, 0.32, x + (0 if face % 2 == 0 else -S / n), y - (S / n if face % 2 == 0 else 0), 0.03, P['bois'], seg=8)
def tuyau(P, nom, pts, r=0.055, m='bleuB'):
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1]); bm = bmesh.new(); d = b - a
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r, radius2=r, depth=d.length); bmesh.ops.translate(bm, vec=(0, 0, d.length / 2), verts=bm.verts)
        bmesh.ops.transform(bm, matrix=d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=bm.verts); bmesh.ops.translate(bm, vec=a, verts=bm.verts)
        K._obj('%s%d' % (nom, i), bm, P[m], smooth=True); I.boule('%sb%d' % (nom, i), r * 1.12, *b, P[m], sub=2)

def station(P):
    I.bloc('Pelouse', 4.4, 4.4, 0.06, 0, 0, 0, P['herbe'], bev=0.03)
    I.bloc('Allee', 0.6, 4.3, 0.02, 0.05, 0, 0.055, P['chemin'], bev=0.008); I.bloc('Allee2', 2.1, 0.55, 0.02, 1.15, 0.05, 0.055, P['chemin'], bev=0.008)
    # deux clarificateurs : muret, eau, passerelle, puits central, trop-plein
    for i, (x, y, r, a) in enumerate(((1.22, -1.22, 0.8, 0.5), (1.22, 1.32, 0.74, 2.1))):
        I.cyl('Mur%d' % i, r, 0.3, x, y, 0.05, P['beton'], seg=48); I.cyl('Fond%d' % i, r - 0.09, 0.012, x, y, 0.345, P['pierre'], seg=48)
        I.cyl('Eau%d' % i, r - 0.11, 0.012, x, y, 0.352, P['eau'], seg=48)
        for k, q in enumerate((0.82, 0.55)):
            bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=48, radius=r * q)
            o = K._obj('Ride%d%d' % (i, k), bm, P['ecume']); mo = o.modifiers.new('S', 'SKIN') if False else None
            bpy.data.objects.remove(o)
        I.cyl('Centre%d' % i, 0.13, 0.2, x, y, 0.33, P['beton'], seg=20)
        c, s = math.cos(a), math.sin(a)
        I.bloc('Pass%d' % i, r * 1.05, 0.13, 0.035, x + c * r * .5, y + s * r * .5, 0.46, P['alu'], rz=a, bev=0.008)
        for q in (1, -1):
            I.bloc('Gc%d%d' % (i, q), r * 1.05, 0.016, 0.02, x + c * r * .5 - s * q * .058, y + s * r * .5 + c * q * .058, 0.62, P['jaune'], rz=a, bev=0.003)
            for k in range(4): I.bloc('Gp%d%d%d' % (i, q, k), 0.016, 0.016, 0.14, x + c * r * (.04 + k * .32) - s * q * .058, y + s * r * (.04 + k * .32) + c * q * .058, 0.49, P['jaune'], rz=a, bev=0.002)
        for k in range(5):
            t = random.uniform(0, 6.28); q = r * random.uniform(.3, .75); I.boule('Ec%d%d' % (i, k), 0.05, x + math.cos(t) * q, y + math.sin(t) * q, 0.36, P['ecume'], sx=1.6, sz=0.18, sub=2)
    # le bassin d'aération, long, avec ses bulles
    I.bloc('Aer', 1.45, 1.75, 0.3, -1.22, 1.05, 0.05, P['beton'], bev=0.03)
    for q in (1, -1):
        I.bloc('AerE%d' % q, 0.56, 1.52, 0.012, -1.22 + q * .33, 1.05, 0.345, P['eauS'], bev=0)
        for k in range(16): I.boule('Bu%d%d' % (q, k), random.uniform(.03, .06), -1.22 + q * .33 + random.uniform(-.2, .2), 1.05 + random.uniform(-.65, .65), 0.355, P['ecume'], sz=0.35, sub=2)
    I.bloc('AerP', 0.12, 1.75, 0.04, -1.22, 1.05, 0.36, P['alu'], bev=0.008)
    # le bâtiment d'exploitation : murs crème, tuiles, grande porte bleue
    x, y = -1.18, -1.12; I.bloc('Bat', 1.5, 1.35, 0.85, x, y, 0.05, P['mur'], bev=0.03); I.bloc('Soub', 1.54, 1.39, 0.14, x, y, 0.05, P['pierre'], bev=0.02)
    I.toit('Toit', x, y, 0.88, 1.5, 1.35, 0.5, P['toit'], P['toit2'], P['mur'], faite='X' if False else 'Y', debord=0.12, rangs=6, tuile=0.2)
    I.porte('Porte', '+x', x + .75, y - .3, 0.05, 0.3, 0.56, P, auvent=True); I.fenetre('F1', '+x', x + .75, y + .32, 0.4, 0.3, 0.3, P)
    for k, yy in enumerate((-.35, .35)): I.fenetre('F2%d' % k, '-y', x + yy, y - .675, 0.4, 0.28, 0.3, P); I.fenetre('F3%d' % k, '+y', x + yy, y + .675, 0.4, 0.28, 0.3, P); I.fenetre('F4%d' % k, '-x', x - .75, y + yy, 0.4, 0.28, 0.3, P)
    tuyau(P, 'Tu', [(-0.5, 1.0, 0.2), (0.12, 1.0, 0.2), (0.12, 1.32, 0.2), (0.5, 1.32, 0.2)]); tuyau(P, 'Tv', [(-0.4, -1.5, 0.2), (0.16, -1.5, 0.2), (0.16, -1.22, 0.2), (0.44, -1.22, 0.2)])
    I.cyl('Van', 0.09, 0.03, 0.12, 1.16, 0.3, P['rouge'], seg=16)
    cloture(P, 2.12, trous=((0, -.3, .4),))
    I.arbre('Ar1', -0.25, 1.86, h=1.35, r=0.36); I.arbre('Ar2', 0.42, -1.92, h=1.15, r=0.3); I.arbre('Ar3', -1.95, -0.05, h=1.1, r=0.28)
    for k, (a, b) in enumerate(((1.95, .52), (1.95, -.38), (-.3, -.3), (-.32, .0))): I.buisson('Bs%d' % k, a, b, r=0.17)
    for a, b in ((-0.3, -0.95), (0.55, 0.5), (0.55, -0.42)): parterre(P, a, b)

def balle(P, nom, x, y, z, m, a=0.0):
    I.bloc(nom, 0.34, 0.28, 0.24, x, y, z, P[m], rz=a, bev=0.035)
    for s in (-.08, .08): I.bloc(nom + 'f%d' % (s * 100), 0.016, 0.288, 0.248, x + math.cos(a) * s, y + math.sin(a) * s, z - 0.003, P['fonte'], rz=a, bev=0.004)
def benne(P, nom, x, y, m, plein):
    """Une benne ouverte, tournée vers +x, avec ce qu'elle contient."""
    bm = bmesh.new(); L, W, H, b = 0.62, 0.4, 0.34, 0.07
    v = [bm.verts.new(p) for p in ((-L/2+b, -W/2, 0), (L/2-b, -W/2, 0), (L/2-b, W/2, 0), (-L/2+b, W/2, 0), (-L/2, -W/2, H), (L/2, -W/2, H), (L/2, W/2, H), (-L/2, W/2, H))]
    for f in ((3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)): bm.faces.new([v[i] for i in f])
    bmesh.ops.translate(bm, vec=(x, y, 0.07), verts=bm.verts); K._obj(nom, bm, P[m], bev=0.02, seg=3)
    for s in (1, -1): I.bloc(nom + 'r%d' % s, L + .03, 0.035, 0.035, x, y + s * W/2, 0.39, P[m], bev=0.01); I.bloc(nom + 't%d' % s, 0.035, W + .03, 0.035, x + s * L/2, y, 0.39, P[m], bev=0.01)
    I.bloc(nom + 'v', L - .08, W - .06, 0.01, x, y, 0.408, P['fonte'], bev=0)
    for k in range(11): I.boule(nom + 'c%d' % k, random.uniform(.05, .085), x + random.uniform(-.2, .2), y + random.uniform(-.11, .11), 0.42, P[random.choice(plein)], sz=0.8, sub=1)
def recyclage(P):
    I.bloc('Dalle', 4.4, 4.4, 0.06, 0, 0, 0, P['dalle'], bev=0.03)
    for (a, b, c, d) in ((-2.0, 0, .38, 4.3), (0, 2.02, 4.3, .34)): I.bloc('He%f' % a, c, d, 0.03, a, b, 0.05, P['herbe'], bev=0.012)
    # le hall : bardage crème et vert, toit en sheds vitrés avec panneaux solaires
    x, y, sx, sy, h = -0.62, 0.42, 2.3, 2.7, 1.05
    I.bloc('Soub', sx + .05, sy + .05, 0.2, x, y, 0.05, P['pierre'], bev=0.02); I.bloc('Hall', sx, sy, h, x, y, 0.05, P['bardage'], bev=0.03)
    I.bloc('Bande', sx + .025, sy + .025, 0.2, x, y, h - 0.16, P['bardage2'], bev=0.012)
    n = 3; p = sy / n
    for i in range(n):
        yy = y - sy/2 + (i + .5) * p
        I.prisme('Shed%d' % i, [(-p/2, 0), (p/2, 0), (-p/2, .48)], sx + .06, 'X', P['bardage'], x=x, y=yy, z=h + .05)
        an = math.atan2(.48, p); L = math.hypot(.48, p)
        I.bloc('Pan%d' % i, sx + .16, L + .06, 0.05, x, yy + .012, h + .05 + .24 - .004, P['zinc'], rx=-an, bev=0.012)
        for k in range(4): I.bloc('Sol%d%d' % (i, k), 0.46, L * .74, 0.03, x - sx/2 + .3 + k * .57, yy + .028, h + .05 + .285, P['panneau'], rx=-an, bev=0.006)
        for k in range(5): I.bloc('Vit%d%d' % (i, k), 0.38, 0.02, 0.28, x - sx/2 + .25 + k * .45, yy - p/2 - .004, h + .13, P['vitre'], bev=0); 
    # trois grandes portes sur la cour (+x), et des fenêtres
    for k, yy in enumerate((-.85, 0, .85)):
        X = x + sx/2; ouvert = k == 1
        I.bloc('Cad%d' % k, 0.05, 0.72, 0.8, X + .005, y + yy, 0.05, P['cadre'], bev=0.01)
        I.bloc('Por%d' % k, 0.05, 0.62, 0.74, X + .016, y + yy, 0.05, P['fonte'] if ouvert else P['bardage2'], bev=0.006)
        if not ouvert:
            for q in range(5): I.bloc('Lam%d%d' % (k, q), 0.056, 0.62, 0.012, X + .018, y + yy, 0.17 + q * .125, P['volet_f'] if False else P['zinc'], bev=0)
    for k in range(4): I.fenetre('Fy%d' % k, '-y', x - .8 + k * .54, y - sy/2, 0.42, 0.3, 0.3, P, volets=False); I.fenetre('Fz%d' % k, '+y', x - .8 + k * .54, y + sy/2, 0.42, 0.3, 0.3, P, volets=False); I.fenetre('Fx%d' % k, '-x', x - sx/2, y - .95 + k * .63, 0.42, 0.3, 0.3, P, volets=False)
    # le tapis qui monte de la cour vers le hall, avec ce qu'on trie dessus
    for k in range(9):
        t = k / 8; I.bloc('Tap%d' % k, 0.13, 0.26, 0.04, 0.58 + t * .82, y, 0.62 - t * .42, P['fonte'], ry=.47, bev=0.006)
        if k % 2 == 0: I.boule('Tr%d' % k, 0.055, 0.58 + t * .82, y + random.uniform(-.06, .06), 0.69 - t * .42, P[random.choice(['plast', 'carton', 'plast2'])], sub=1)
    for s in (1, -1): I.bloc('TapB%d' % s, 0.98, 0.03, 0.08, 0.99, y + s * .15, 0.40, P['jaune'], ry=.47, bev=0.01); I.bloc('TapP%d' % s, 0.04, 0.04, 0.3, 0.86, y + s * .15, 0.05, P['gris'], bev=0.006)
    # les bennes de tri, alignées devant
    for k, (m, pl) in enumerate((('jaune', ['plast', 'alum', 'plast2']), ('bleuB', ['carton', 'blanc']), ('vertB', ['vertB', 'plast']), ('brun', ['brun', 'herbe']))): benne(P, 'Bn%d' % k, -1.5 + k * .82, -1.72, m, pl)
    # les balles pressées, empilées dans la cour
    for k, (a, b, z, m) in enumerate(((1.35, 1.5, .06, 'carton'), (1.72, 1.5, .06, 'carton'), (1.53, 1.5, .30, 'carton'), (1.35, 1.16, .06, 'plast'), (1.72, 1.16, .06, 'plast'), (1.53, 1.17, .30, 'plast2'))): balle(P, 'Ba%d' % k, a, b, z, m)
    # le chariot élévateur
    a, b = 1.62, -0.62; I.bloc('Ch', 0.4, 0.26, 0.17, a, b, 0.13, P['jaune'], bev=0.035); I.bloc('ChS', 0.12, 0.2, 0.12, a - .05, b, 0.29, P['fonte'], bev=0.02)
    for s in (1, -1):
        for q in (1, -1): I.cyl('ChR%d%d' % (s, q), 0.075, 0.06, a + q * .13, b + s * .12 - .03, 0.125, P['fonte'], seg=16, axis='Y'); I.bloc('ChM%d%d' % (s, q), 0.02, 0.02, 0.3, a - .02 + q * .1, b + s * .1, 0.28, P['fonte'], bev=0.004)
        I.bloc('ChF%d' % s, 0.24, 0.035, 0.018, a + .32, b + s * .07, 0.1, P['gris'], bev=0.003); I.bloc('ChV%d' % s, 0.03, 0.03, 0.5, a + .215, b + s * .08, 0.09, P['gris'], bev=0.005)
    I.bloc('ChT', 0.28, 0.26, 0.025, a - .02, b, 0.58, P['jaune'], bev=0.008); balle(P, 'BaC', a + .36, b, 0.125, 'carton', math.pi/2)
    # le panneau d'entrée et la verdure
    I.cyl('PaP', 0.025, 0.5, 2.05, 0.25, 0.05, P['gris'], seg=8); I.bloc('Pa', 0.04, 0.4, 0.3, 2.05, 0.25, 0.48, P['vertB'], bev=0.015)
    for k in range(3):
        t = k * 2.094 + .52; I.bloc('Fle%d' % k, 0.05, 0.11, 0.03, 2.055, 0.25 + math.cos(t) * .065, 0.615 + math.sin(t) * .065, P['blanc'], rx=t + 1.571, bev=0.006)
    I.arbre('Ar1', -1.98, -1.5, h=1.25, r=0.32); I.arbre('Ar2', 0.95, 2.0, h=1.2, r=0.3)
    for k, (a, b) in enumerate(((-2.0, -.6), (-2.0, .3), (-2.0, 1.2), (-1.2, 2.03), (-.3, 2.03), (1.9, 2.02))): I.buisson('Bs%d' % k, a, b, r=0.16)
def etapes():
    def e(cle, f, **c):
        def g():
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = pal(cle, **c); f(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=4, k=4, dossier=OUTD))
        return g
    return [e('station_epuration', station, mur='F4E8D0', toit='D9764C', volet='3F7FB0', porte='3F7FB0'), e('centre_recyclage', recyclage, mur='F0E6D0')]
