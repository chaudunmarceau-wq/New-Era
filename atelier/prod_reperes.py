# prod_reperes.py (v195) — les bâtiments qu'on doit reconnaître d'un coup d'œil.
#   Bâtiments publics : toit vert-de-gris (aucune maison n'en a), beffroi à horloge, nom écrit en façade.
#   Commerces : une couleur de façade par métier, et une grande enseigne en volume sur le toit, visible des quatre côtés.
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B
import prod_commerces as C, prod_civique as V
from prod_logements import tronc_pyramide
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
CUIVRE = '4FA08A'
M = lambda n, h: I.mat('rep_' + n, h, peint=False)

def texte(nom, t, x, y, z, h, m, larg=None):
    """Un mot en relief, lisible depuis +x."""
    cu = bpy.data.curves.new(nom, 'FONT'); cu.body = t; cu.size = h; cu.extrude = 0.012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = 0.012
    tmp = bpy.data.objects.new(nom + '_t', cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
    b = I.bloc(nom + '_ref', 0.01, 0.01, 0.01, x - 0.05, y, z, m, bev=0); ref = b or bpy.data.objects[nom + '_ref']
    o = bpy.data.objects.new(nom, me); me.materials.clear(); me.materials.append(m)
    for c in ref.users_collection: c.objects.link(o)
    if ref.parent: o.parent = ref.parent
    w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices); s = min(1, larg / w) if larg else 1
    o.scale = (s, s, 1); o.rotation_euler = (math.pi / 2, 0, math.pi / 2); o.location = (x, y, z)

def beffroi(nom, x, y, z, P, l=0.62, h=0.95, fl=0.62):
    I.bloc(nom, l, l, h, x, y, z, P['mur'], bev=0.025); I.bloc(nom + 'C', l + 0.12, l + 0.12, 0.08, x, y, z + h, P['pierre'], bev=0.02)
    for s in (1, -1):
        for ax in 'XY':
            dx, dy = (s * l / 2, 0) if ax == 'X' else (0, s * l / 2)
            I.cyl('%sO%s%d' % (nom, ax, s), l * 0.42, 0.05, x + dx, y + dy, z + h * 0.6, P['enseigne'], seg=28, axis=ax)
            I.cyl('%sH%s%d' % (nom, ax, s), l * 0.35, 0.08, x + dx, y + dy, z + h * 0.6, P['cadre'], seg=28, axis=ax)
            e_ = 0.09 if s > 0 else -0.05; ex, ey = (e_, 0) if ax == 'X' else (0, e_)
            f = lambda a, b: (0.02, a) if ax == 'X' else (a, 0.02)
            I.bloc('%sA%s%d' % (nom, ax, s), *f(0.03, 0), l * 0.26, x + dx + ex, y + dy + ey, z + h * 0.6, P['metal'], bev=0)
            q = l * 0.1; I.bloc('%sB%s%d' % (nom, ax, s), *f(l * 0.2, 0), 0.03, x + dx + ex + (0 if ax == 'X' else q), y + dy + ey + (q if ax == 'X' else 0), z + h * 0.6 - 0.015, P['metal'], bev=0)
    tronc_pyramide(nom + 'T', l + 0.22, l + 0.22, 0.04, 0.04, fl, z + h + 0.08, P['toit'], x=x, y=y)
    I.boule(nom + 'P', 0.055, x, y, z + h + fl + 0.1, P['or'], sub=2)

def ecole(P):
    C.plaque(4.3, 4.3, P)
    I.bloc('Cour', 1.95, 2.75, 0.02, 1.08, -0.72, 0.05, P['cour'], bev=0.01)
    zt = C.corps('Corps', 1.7, 3.7, -1.15, 0.2, 0.05, 2, 0.75, P, fen=0.34, hf=0.42, pas=0.55)
    I.bloc('Bas', 1.76, 3.76, 0.2, -1.15, 0.2, 0.05, P['brique'], bev=0.02); I.bloc('Fil', 1.75, 3.75, 0.09, -1.15, 0.2, 0.76, P['brique'], bev=0.015)
    for x in (-1.99, -0.31):
        for y in (-1.64, 2.04): I.bloc('Ch%.1f%.1f' % (x, y), 0.17, 0.17, 1.5, x, y, 0.05, P['brique'], bev=0.02)
    I.toit('Toit', -1.15, 0.2, zt, 1.7, 3.7, 0.7, P['toit'], P['toit2'], P['mur'], faite='Y', debord=0.14, rangs=6, tuile=0.22)
    beffroi('Bef', -1.15, 0.2, zt + 0.42, P)
    zt2 = C.corps('Aile', 2.0, 1.2, 0.5, 1.45, 0.05, 1, 0.8, P, fen=0.34, hf=0.42, pas=0.55)
    I.toit('Toit2', 0.5, 1.45, zt2, 2.0, 1.2, 0.5, P['toit'], P['toit2'], P['mur'], faite='X', debord=0.12, rangs=5, tuile=0.22)
    I.porte('Porte', '+x', -0.3, -0.25, 0.05, 0.42, 0.62, P, auvent=False)
    I.bloc('EnsF', 0.06, 1.75, 0.4, -0.27, -0.25, 0.74, P['enseigne'], bev=0.015); texte('EcoleT', 'ÉCOLE', -0.23, -0.25, 0.94, 0.42, P['cadre'], 1.55)
    # la cour : une marelle, un toboggan, des ballons
    for k in range(6): I.bloc('Mar%d' % k, 0.24, 0.24, 0.012, 0.62 + (0.13 if k in (1, 4) else 0), -1.86 + k * 0.25, 0.07, M('m%d' % (k % 3), ('F4D24A', '4FA6D8', 'F6F2E8')[k % 3]), bev=0)
    r, j, b = M('r', 'E2473C'), M('j', 'F4C832'), M('b', '3F8FD0')
    I.bloc('TobP', 0.36, 0.36, 0.05, 1.5, -0.35, 0.55, j, bev=0.01)
    for a in (-1, 1):
        for c in (-1, 1): I.cyl('TobJ%d%d' % (a, c), 0.025, 0.85, 1.5 + a * 0.16, -0.35 + c * 0.16, 0.05, b, seg=8)
    tronc_pyramide('TobT', 0.5, 0.5, 0.05, 0.05, 0.26, 0.88, r, x=1.5, y=-0.35)
    I.bloc('TobG', 0.26, 0.8, 0.04, 1.5, -0.86, 0.31, r, rx=0.6, bev=0.01)
    I.boule('Bal1', 0.08, 1.0, -0.9, 0.14, r, sub=2); I.boule('Bal2', 0.07, 1.75, -1.6, 0.13, j, sub=2)
    I.arbre('Arb', 1.7, -1.8, h=1.3, r=0.34)
    # la barrière en crayons de couleur
    coul = [r, j, b, M('v', '5FB04A')]
    for k in range(10):
        y = -2.02 + k * 0.29
        if abs(y + 0.3) < 0.2: continue
        I.cyl('Cr%d' % k, 0.045, 0.38, 2.08, y, 0.05, coul[k % 4], seg=8); I.cyl('CrP%d' % k, 0.045, 0.1, 2.08, y, 0.43, P['bois'], seg=8, r2=0.005)
    C.drapeau('Mat', 1.95, 1.95, P, h=1.9)

def mairie(P):
    C.mairie(P)
    beffroi('Bef', -0.5, 0, 2.35, P, l=0.78, h=1.05, fl=0.85)
    I.bloc('EnsF', 0.05, 1.5, 0.3, 1.99, 0, 1.36, P['enseigne'], bev=0.012); texte('MairieT', 'MAIRIE', 2.03, 0, 1.51, 0.33, P['cadre'], 1.3)

def scolaire(mot, n):
    def f(P):
        V.college(P, n=n); S = 6.6
        I.bloc('EnsF', 0.06, 2.3, 0.5, -S / 2 + 2.66, -0.6, 1.0, P['enseigne'], bev=0.015); texte('MotT', mot, -S / 2 + 2.71, -0.6, 1.25, 0.5, P['cadre'], 2.0)
        beffroi('Bef', -S / 2 + 1.2, 0.0, 0.05 + n * 0.8 + 0.4, P, l=0.8, h=1.1, fl=0.7)
    return f

def commissariat(P):
    C.commissariat(P)
    I.bloc('EnsF', 0.06, 1.8, 0.34, 0.46, 0.2, 0.8, P['enseigne'], bev=0.012); texte('PolT', 'POLICE', 0.5, 0.2, 0.97, 0.36, P['cadre'], 1.5)
    I.bloc('GyrS', 0.5, 0.3, 0.08, -0.8, 0.2, 2.36, P['cadre'], bev=0.02); I.cyl('GyrB', 0.13, 0.24, -0.8, 0.2, 2.43, P['gyro'], seg=16)

# ------------------------------------------------------------------ les enseignes en volume (posées sur le faîtage)
Z0 = 2.2
def mat_(P, h=0.24): I.cyl('EnMat', 0.04, h + 0.2, 0.12, -0.2, Z0 - 0.2, P['metal'], seg=8)
X, Y = 0.12, -0.2
def e_pain(P):
    o = M('pain', 'DE9B42'); f = M('painf', 'F6D79A'); z = Z0 + 0.32
    I.boule('Pain', 0.26, X, Y, z, o, sx=0.85, sy=1.75, sz=0.8, sub=3)
    for k in range(4): I.boule('En%d' % k, 0.1, X, Y - 0.28 + k * 0.185, z + 0.165 - abs(k - 1.5) * 0.028, f, sx=1.7, sy=0.36, sz=0.5, sub=2)
def e_croix(P):
    v, b = M('croix', '1FAE4E'), M('croixb', 'FFFFFF'); z = Z0 + 0.42
    for n, m, L, e in (('V', v, 0.84, 0.21),):
        I.bloc('Cz' + n, e, e, L, X, Y, z - L / 2, m, bev=0.02); I.bloc('Cx' + n, L, e - .004, e - .004, X, Y, z - e / 2, m, bev=0.02); I.bloc('Cy' + n, e - .008, L, e - .008, X, Y, z - e / 2, m, bev=0.02)
def e_tasse(P):
    b, r, c = M('tasse', 'FFFFFF'), M('tasser', 'C8372E'), M('cafe', '4A2A1A'); z = Z0 + 0.05
    I.cyl('Souc', 0.36, 0.05, X, Y, z, r, seg=28); I.cyl('Tas', 0.17, 0.4, X, Y, z + 0.05, b, seg=28, r2=0.28); I.cyl('TasB', 0.232, 0.09, X, Y, z + 0.22, r, seg=28, r2=0.258)
    I.cyl('Caf', 0.245, 0.02, X, Y, z + 0.44, c, seg=28)
    for k in range(9):
        a = -1.4 + k * 0.35; I.boule('Anse%d' % k, 0.045, X, Y + 0.24 + math.cos(a) * 0.15, z + 0.27 + math.sin(a) * 0.13, b, sub=2)
def e_jambon(P):
    r, g, o = M('jambon', 'D9524A'), M('gras', 'F8DDD0'), M('os', 'FFF8EA'); z = Z0 + 0.34
    I.boule('Jam', 0.3, X, Y - 0.1, z, r, sx=0.85, sy=1.2, sz=1.0, sub=3); I.boule('JamG', 0.3, X, Y - 0.17, z, g, sx=0.89, sy=1.08, sz=0.86, sub=3); I.boule('JamR', 0.3, X, Y - 0.26, z, r, sx=0.78, sy=0.93, sz=0.74, sub=3)
    I.cyl('Os', 0.06, 0.34, X, Y + 0.2, z, o, seg=12, axis='Y')
    for s in (1, -1): I.boule('Os%d' % s, 0.085, X, Y + 0.52, z + s * 0.06, o, sub=2)
def e_pomme(P):
    r, v = M('pomme', 'E03A30'), M('feuillep', '55AE3A'); z = Z0 + 0.33
    for s in (1, -1):
        for t in (1, -1): I.boule('Po%d%d' % (s, t), 0.25, X + s * 0.07, Y + t * 0.07, z, r, sz=1.08, sub=3)
    I.cyl('Queue', 0.03, 0.2, X, Y, z + 0.2, P['boisF'], seg=8); I.boule('Feu', 0.15, X + 0.02, Y + 0.14, z + 0.35, v, sx=0.6, sy=1.2, sz=0.35, sub=2)
def e_poisson(P):
    b, c, w = M('poisson', '3E8ED0'), M('poissonc', 'BFE2F6'), M('oeil', '20242C'); z = Z0 + 0.32
    I.boule('Poi', 0.27, X, Y - 0.05, z, b, sx=0.62, sy=1.55, sz=0.95, sub=3); I.boule('PoiV', 0.25, X, Y - 0.07, z - 0.05, c, sx=0.63, sy=1.45, sz=0.85, sub=3)
    I.prisme('Queue', [(0, 0), (0.3, 0.24), (0.3, -0.24)], 0.08, 'X', b, x=X, y=Y + 0.3, z=z)
    for s in (1, -1): I.boule('Oe%d' % s, 0.045, X + s * 0.12, Y - 0.29, z + 0.07, w, sub=2)
def e_livres(P):
    for k, (h, a, l) in enumerate((('C8443A', 0.15, 0.62), ('3F7FC0', -0.12, 0.56), ('EDB53A', 0.25, 0.5))):
        z = Z0 + 0.04 + k * 0.17; m = M('liv%d' % k, h)
        I.bloc('LiP%d' % k, 0.4, l - 0.05, 0.11, X, Y, z + 0.025, P['cadre'], rz=a, bev=0.005); I.bloc('LiA%d' % k, 0.45, l, 0.03, X, Y, z, m, rz=a, bev=0.008); I.bloc('LiB%d' % k, 0.45, l, 0.03, X, Y, z + 0.13, m, rz=a, bev=0.008)
def e_fleur(P):
    p, c = M('petale', 'F0608E'), M('coeur', 'F8D23A'); z = Z0 + 0.4
    for k in range(7):
        a = k * 2 * math.pi / 7; I.boule('Pe%d' % k, 0.15, X, Y + math.cos(a) * 0.24, z + math.sin(a) * 0.24, p, sx=0.7, sub=2)
    for s in (1, -1): I.boule('Coe%d' % s, 0.15, X + s * 0.05, Y, z, c, sx=0.75, sub=2)
def e_panier(P):
    z = Z0 + 0.04; o = M('osier', 'B98046')
    I.cyl('Pan', 0.25, 0.28, X, Y, z, o, seg=24, r2=0.34); I.cyl('PanB', 0.36, 0.05, X, Y, z + 0.26, P['boisF'], seg=24)
    for k in range(13):
        a = math.pi * k / 12; I.boule('An%d' % k, 0.035, X, Y + math.cos(a) * 0.32, z + 0.29 + math.sin(a) * 0.3, o, sub=1)
    for k, h in enumerate(('E03A30', 'F2962E', '7FB43E', 'F2CF3A', 'E03A30')):
        a = k * 1.257; I.boule('Art%d' % k, 0.11, X + math.cos(a) * 0.17, Y + math.sin(a) * 0.17, z + 0.35, M('art%d' % (k % 4), h), sub=2)
def commerce(props, ens):
    def f(P):
        C.boutique(props)(P); mat_(P); ens(P)
    return f

sp = C.shop_pal
def teinte(h, f=0.88): return I._hex([c * f for c in I._rgb(h)])
def pc(mur, **kw): return sp(mur=mur, base=teinte(mur), **kw)
pub = lambda **kw: C.cpal(toit=CUIVRE, **kw)
SCO = {k: V.C2[k] for k in ('sport',)}
TYPES = [
    ('ecole', ecole, [pub(mur='FFCB80', enseigne='2F6FB4', cour='E3A878', brique='C4583E', porte='C4402F')]),
    ('mairie', mairie, [pub(mur='FBE6C4', mur2='F2D4A4', enseigne='2F4F8A')]),
    ('college', scolaire('COLLÈGE', 2), [pub(mur='F3C08C', enseigne='C4502E', cour='E6C9A0', **SCO)]),
    ('lycee', scolaire('LYCÉE', 3), [pub(mur='DE9A84', enseigne='7A2E3E', cour='E6C9A0', **SCO)]),
    ('universite', V.universite, [dict(V.C2, toit=CUIVRE, zinc='3F8F7A')]),
    ('commissariat', commissariat, [pub(mur='DCE8F4', enseigne='1F3F8A', volet='2F5AA8')]),
    ('boulangerie', commerce(C.p_boulangerie, e_pain), [pc('FFC67C', volet='C98A2E', enseigne='8A5226', devanture='7A4A26')]),
    ('cafe', commerce(C.p_cafe, e_tasse), [pc('B98A66', volet='C8372E', enseigne='4A2A1A', devanture='5A3422')]),
    ('pharmacie', commerce(C.p_pharmacie, e_croix), [pc('F8FCF8', volet='1FAE4E', enseigne='14803A', devanture='BFE8CC')]),
    ('boucherie', commerce(C.p_boucherie, e_jambon), [pc('D9685C', volet='A8201E', enseigne='7A1616', devanture='7A1616')]),
    ('primeur', commerce(None, e_pomme), [pc('A6D27A', volet='3F8A2A', enseigne='2F6A20', devanture='2F6A20')]),
    ('poissonnerie', commerce(C.p_poisson, e_poisson), [pc('8CC0E8', volet='2A62B0', enseigne='1F4486', devanture='1F4486')]),
    ('librairie', commerce(C.p_livres, e_livres), [pc('B49AD0', volet='5A3E86', enseigne='463070', devanture='463070')]),
    ('fleuriste', commerce(C.p_fleuriste, e_fleur), [pc('F6B4C8', volet='D8487A', enseigne='A83260', devanture='A83260')]),
    ('shop', commerce(None, e_panier), [pc('F2A860', volet='C8602A', enseigne='8A3E1A', devanture='8A3E1A'), pc('F2A860', volet='2F8A5A', enseigne='1F5A3A', devanture='1F5A3A'), pc('F2A860', volet='C2392E', enseigne='7A1E1A', devanture='7A1E1A')]),
]
def etapes(quoi=''):
    Q = [q for q in quoi.split(',') if q]; out = []
    for cle, f, pals in TYPES:
        if Q and cle not in Q: continue
        def e(cle=cle, f=f, pals=pals):
            I.scene(); random.seed(5); K.debut('COL_' + cle)
            P = B.Pal(cle, B.couleurs_derivees(pals[0]))
            if cle == 'primeur': C.p_etal(C._fruits())(P, 1.6, 1.8)
            f(P); bpy.context.view_layer.update()
            return list(B.rendre(cle, P, pals, n_vues=4, k=4 if cle not in ('ecole', 'mairie', 'college', 'lycee', 'universite', 'commissariat') else 3, dossier=OUTD))
        out.append(e)
    return out
