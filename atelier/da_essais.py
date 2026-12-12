# da_essais.py — essais de direction artistique (12/12) : la même scène (une maison, la mairie, un bout de
# carte : herbe, chemin pavé, arbres, haie, clôture, fleurs) rendue dans trois styles, pour que Marceau choisisse.
#   peint    : dessin peint à la main, formes rondes et généreuses, couleurs chaudes, ombres colorées (esprit « jeu mobile peint »)
#   toon     : cel-shading net, deux ou trois tons, contour épais, couleurs franches (esprit « dessin animé »)
#   aquarelle: lavis doux, teintes poudrées, grain de papier, lumière dorée (esprit « aquarelle d'aventure »)
import bpy, bmesh, os, sys, math, random
from mathutils import Vector, Euler
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
STYLE = os.environ.get('NE_STYLE', 'peint')
OUTD = os.path.join(AT, 'rendus', 'da')
os.makedirs(OUTD, exist_ok=True)
A.scene()
T = A.T

# ------------------------------------------------------------------ matières, selon le style
def _n(nt, t): return nt.nodes.new(t)
def matiere(nom, hexc, grain=0.1, nuit=None, emit=None):
    name = 'DA_%s_%s' % (STYLE, nom)
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = _n(nt, 'ShaderNodeOutputMaterial'); em = _n(nt, 'ShaderNodeEmission')
    L.new(em.outputs[0], out.inputs[0])
    m['ne_base'] = hexc; m['ne_nuit'] = nuit or ''; m.diffuse_color = (*A.srgb(hexc), 1)
    if emit:
        em.inputs[0].default_value = (*A.srgb(emit), 1); em.inputs[1].default_value = 2.0; return m
    base = _n(nt, 'ShaderNodeRGB'); base.outputs[0].default_value = (*A.srgb(hexc), 1)
    df = _n(nt, 'ShaderNodeBsdfDiffuse'); s2r = _n(nt, 'ShaderNodeShaderToRGB'); bw = _n(nt, 'ShaderNodeRGBToBW')
    L.new(df.outputs[0], s2r.inputs[0]); L.new(s2r.outputs[0], bw.inputs[0])
    cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements
    tc = _n(nt, 'ShaderNodeTexCoord'); geo = _n(nt, 'ShaderNodeNewGeometry')
    def mul(a, b, fac=1.0, mode='MULTIPLY'):
        mx = _n(nt, 'ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = mode; mx.inputs[0].default_value = fac
        L.new(a, mx.inputs[6]); L.new(b, mx.inputs[7]); return mx.outputs[2]
    if STYLE == 'toon':
        # trois tons nets : ombre bleutée, mi-teinte, lumière
        cr.color_ramp.interpolation = 'CONSTANT'
        E[0].position, E[0].color = 0.0, (0.52, 0.56, 0.78, 1)
        E[1].position, E[1].color = 0.42, (1.0, 1.0, 1.0, 1)
        e = E.new(0.2); e.color = (0.78, 0.8, 0.92, 1)
        L.new(bw.outputs[0], cr.inputs[0])
        c = mul(base.outputs[0], cr.outputs[0])
        # un léger reflet en haut des volumes
        sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
        rim = _n(nt, 'ShaderNodeMapRange'); rim.inputs[1].default_value = 0.85; rim.inputs[2].default_value = 0.95; rim.inputs[3].default_value = 1.0; rim.inputs[4].default_value = 1.08
        rim.clamp = True; L.new(sep.outputs[2], rim.inputs[0])
        rimc = _n(nt, 'ShaderNodeCombineColor'); [L.new(rim.outputs[0], rimc.inputs[i]) for i in range(3)]
        c = mul(c, rimc.outputs[0])
    elif STYLE == 'aquarelle':
        # lavis : rampe très douce, ombres lavande, lumière dorée, grandes taches et grain de papier
        cr.color_ramp.interpolation = 'EASE'
        E[0].position, E[0].color = 0.0, (0.58, 0.58, 0.80, 1)
        E[1].position, E[1].color = 0.6, (1.05, 0.98, 0.86, 1)
        L.new(bw.outputs[0], cr.inputs[0])
        nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs[3].default_value = 0.86; mr.inputs[4].default_value = 1.1; L.new(nz.outputs['Fac'], mr.inputs[0])
        papier = _n(nt, 'ShaderNodeTexNoise'); papier.inputs['Scale'].default_value = 60; papier.inputs['Detail'].default_value = 8
        L.new(tc.outputs['Object'], papier.inputs['Vector'])
        pm = _n(nt, 'ShaderNodeMapRange'); pm.inputs[3].default_value = 0.95; pm.inputs[4].default_value = 1.03; L.new(papier.outputs['Fac'], pm.inputs[0])
        hs = _n(nt, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.95; L.new(base.outputs[0], hs.inputs['Color'])
        c = mul(hs.outputs[0], cr.outputs[0])
        mrc = _n(nt, 'ShaderNodeCombineColor'); [L.new(mr.outputs[0], mrc.inputs[i]) for i in range(3)]
        pmc = _n(nt, 'ShaderNodeCombineColor'); [L.new(pm.outputs[0], pmc.inputs[i]) for i in range(3)]
        c = mul(c, mrc.outputs[0]); c = mul(c, pmc.outputs[0])
        # un voile clair sur tout, comme un papier qui respire
        voile = _n(nt, 'ShaderNodeRGB'); voile.outputs[0].default_value = (1.0, 0.97, 0.9, 1)
        c = mul(c, voile.outputs[0], 0.04, 'MIX')
    else:
        # peint : rampe chaude/froide, coups de pinceau marqués, dégradé de bas en haut, occlusion colorée
        cr.color_ramp.interpolation = 'EASE'
        E[0].position, E[0].color = 0.0, (0.56, 0.62, 0.86, 1)
        E[1].position, E[1].color = 0.55, (1.14, 1.06, 0.92, 1)
        e = E.new(0.28); e.color = (0.86, 0.82, 0.98, 1)
        L.new(bw.outputs[0], cr.inputs[0])
        mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6, 6, 18); L.new(tc.outputs['Object'], mp.inputs[0])
        nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 8; nz.inputs['Distortion'].default_value = 1.2
        L.new(mp.outputs[0], nz.inputs['Vector'])
        mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = 0.3; mr.inputs[2].default_value = 0.7
        mr.inputs[3].default_value = 1 - grain * 1.6; mr.inputs[4].default_value = 1 + grain * 1.6; L.new(nz.outputs['Fac'], mr.inputs[0])
        hs = _n(nt, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.12
        L.new(base.outputs[0], hs.inputs['Color']); L.new(mr.outputs[0], hs.inputs['Value'])
        c = mul(hs.outputs[0], cr.outputs[0])
        # le bas des volumes un peu plus sombre (la lumière vient du ciel)
        sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
        hz = _n(nt, 'ShaderNodeMapRange'); hz.inputs[1].default_value = 0.0; hz.inputs[2].default_value = 1.6
        hz.inputs[3].default_value = 0.78; hz.inputs[4].default_value = 1.06; hz.clamp = True; L.new(sep.outputs[2], hz.inputs[0])
        hzc = _n(nt, 'ShaderNodeCombineColor'); [L.new(hz.outputs[0], hzc.inputs[i]) for i in range(3)]
        c = mul(c, hzc.outputs[0])
        ao = _n(nt, 'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.5
        aor = _n(nt, 'ShaderNodeValToRGB'); aE = aor.color_ramp.elements
        aE[0].position, aE[0].color = 0.25, (0.55, 0.5, 0.75, 1); aE[1].position, aE[1].color = 0.9, (1, 1, 1, 1)
        L.new(ao.outputs['AO'], aor.inputs[0])
        c = mul(c, aor.outputs[0])
    L.new(c, em.inputs[0])
    return m

PAL = {
    'peint':     dict(herbe='79C04A', herbe2='9BD45A', terre='C9A26A', pave='D8C7A6', pave2='BFAA88', mur='F4E3C3', mur2='EAD2A8', pierre='B9AE9C',
                      tuile='D2603A', tuile2='B84A2E', ardoise='5B6A8A', bois='9C6A3E', boisF='6E4628', volet='4F93C9', porte='B5452F',
                      feuille='4FA048', feuille2='7CC24E', tronc='7A5232', fleur1='F25C7A', fleur2='FFD34E', fleur3='FFFFFF', vitre='8EC9E8', cadre='FFFFFF',
                      drapeau='3C7BD9', or_='F0C24A', haie='3F8F3E', eau='6CC4E8'),
    'toon':      dict(herbe='5DBB3C', herbe2='7ED04A', terre='D9B070', pave='E6D6B0', pave2='C9B48C', mur='FFF1D6', mur2='F4DDB0', pierre='C8BDA8',
                      tuile='E2582E', tuile2='C4401E', ardoise='4A64A8', bois='B0703A', boisF='7A4A22', volet='2F9BE0', porte='D2412A',
                      feuille='3FB04A', feuille2='66CC4A', tronc='8A5A30', fleur1='FF4F7A', fleur2='FFE040', fleur3='FFFFFF', vitre='7FD4F4', cadre='FFFFFF',
                      drapeau='2F7AF0', or_='FFD040', haie='2F9A40', eau='5FD0F0'),
    'aquarelle': dict(herbe='8FB878', herbe2='A9C98A', terre='C8B08A', pave='DCD0B8', pave2='C2B49A', mur='EFE4CF', mur2='E2D2B4', pierre='B8B0A2',
                      tuile='C9785A', tuile2='B0624A', ardoise='6E7E98', bois='9A7A5A', boisF='6E5640', volet='7FA2B8', porte='A8665A',
                      feuille='6E9E62', feuille2='8DB874', tronc='7A6248', fleur1='E88A9A', fleur2='EED27A', fleur3='FAF6EE', vitre='A8C8D8', cadre='F4EFE6',
                      drapeau='6E92C8', or_='D8BE7A', haie='5E8E56', eau='8EC0D0'),
}[STYLE]
M = {k: matiere(k, v, grain=0.14 if k in ('herbe', 'herbe2', 'feuille', 'feuille2', 'haie') else 0.09,
                nuit=('FFD37A' if k == 'vitre' else None)) for k, v in PAL.items()}

# ------------------------------------------------------------------ outils : des blocs posés, tournés, arrondis
random.seed(4)
def bloc(nom, sx, sy, sz, x, y, z, m, rx=0, ry=0, rz=0, bev=0.0, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector(((1 if v.co.x > 0 else -1) * sx / 2, (1 if v.co.y > 0 else -1) * sy / 2, sz if v.co.z > 0 else 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K._obj(nom, bm, M[m] if isinstance(m, str) else m, bev=bev, seg=seg)
    o.location = (x, y, z); o.rotation_euler = Euler((rx, ry, rz)); return o
def boule(nom, r, x, y, z, m, sx=1, sy=1, sz=1, sub=3):
    return K.sphere(nom, r, x, y, z, M[m] if isinstance(m, str) else m, sx=sx, sy=sy, sz=sz, sub=sub)
def cyl(nom, r, h, x, y, z, m, seg=16, r2=None, axis='Z'):
    return K.cyl(nom, r, h, x, y, z, M[m] if isinstance(m, str) else m, seg=seg, r2=r2, axis=axis)

def toit(nom, cx, cy, z0, larg, prof, h, mt, mt2, faite='Y', debord=0.14, rangs=7):
    """Toit à deux pans avec ses rangées de tuiles qui se chevauchent, son faîtage et ses rives."""
    demi = larg / 2 + debord; pente = math.atan2(h, larg / 2); lp = math.hypot(demi, h * demi / (larg / 2)); L_ = prof + 2 * debord
    for s in (1, -1):
        for i in range(rangs):
            t = (i + 0.5) / rangs; d = demi * (1 - t)
            zz = z0 + h * (1 - d / (larg / 2)) - 0.02 + i * 0.004
            ep = lp / rangs * 1.18
            m = mt if (i % 2 == 0) else mt2
            if faite == 'Y':
                bloc('%s_r%d_%d' % (nom, s, i), ep, L_, 0.07, cx + s * d, cy, zz - 0.035, m, ry=s * pente, bev=0.02)
            else:
                bloc('%s_r%d_%d' % (nom, s, i), L_, ep, 0.07, cx, cy + s * d, zz - 0.035, m, rx=-s * pente, bev=0.02)
    # le faîtage
    if faite == 'Y': cyl(nom + '_faite', 0.07, L_, cx, cy - L_ / 2, z0 + h - 0.01, mt2, seg=10, axis='Y')
    else: cyl(nom + '_faite', 0.07, L_, cx - L_ / 2, cy, z0 + h - 0.01, mt2, seg=10, axis='X')
    # le pignon plein sous le toit
    if faite == 'Y':
        K.prisme(nom + '_pignon', [(-larg / 2, 0), (larg / 2, 0), (0, h)], prof - 0.02, 'Y', M['mur2'], x=cx, y=cy, z=z0)
    else:
        K.prisme(nom + '_pignon', [(-larg / 2, 0), (larg / 2, 0), (0, h)], prof - 0.02, 'X', M['mur2'], x=cx, y=cy, z=z0)

def fenetre(nom, x, y, z, w, h, face='+x', volets=True, jardiniere=False):
    """Une fenêtre complète : encadrement, appui, croisillons, volets, et parfois une jardinière fleurie."""
    nx, ny = {'+x': (1, 0), '-y': (0, -1), '-x': (-1, 0), '+y': (0, 1)}[face]
    def p(dl, dn): return (x + nx * dn + (0 if nx else dl), y + ny * dn + (dl if nx else 0))
    def b(n, sl, sn, sz, dl, dn, zz, m, bev=0.01):
        cx, cy = p(dl, dn); return bloc(nom + n, sn if nx else sl, sl if nx else sn, sz, cx, cy, zz, m, bev=bev)
    b('_cadre', w + 0.08, 0.05, h + 0.08, 0, 0.01, z - 0.04, 'cadre')
    b('_vitre', w, 0.05, h, 0, 0.025, z, 'vitre', bev=0)
    b('_crV', 0.03, 0.06, h, 0, 0.03, z, 'cadre', bev=0); b('_crH', w, 0.06, 0.03, 0, 0.03, z + h * 0.55, 'cadre', bev=0)
    b('_appui', w + 0.16, 0.1, 0.04, 0, 0.05, z - 0.06, 'pierre')
    b('_linteau', w + 0.14, 0.07, 0.06, 0, 0.03, z + h + 0.03, 'pierre')
    if volets:
        for s in (1, -1):
            b('_volet%d' % s, w * 0.52, 0.04, h + 0.04, s * (w * 0.5 + w * 0.29), 0.02, z - 0.02, 'volet')
            for k in range(3): b('_lame%d%d' % (s, k), w * 0.5, 0.05, 0.015, s * (w * 0.5 + w * 0.29), 0.03, z + h * (0.2 + 0.3 * k), 'boisF', bev=0)
    if jardiniere:
        b('_jard', w + 0.1, 0.12, 0.08, 0, 0.1, z - 0.15, 'bois')
        for k in range(6):
            cx, cy = p(-w / 2 + (k + 0.5) * w / 6, 0.13)
            boule(nom + '_f%d' % k, 0.045, cx, cy, z - 0.05, random.choice(['fleur1', 'fleur1', 'fleur2', 'feuille2']), sub=2)

def arbre(nom, x, y, h=1.6, r=0.6):
    """Un arbre généreux : tronc qui s'évase, houppier en grappes de boules."""
    cyl(nom + '_t', 0.11, h * 0.5, x, y, 0.0, 'tronc', seg=10, r2=0.07)
    cyl(nom + '_pied', 0.17, 0.1, x, y, 0.0, 'tronc', seg=10, r2=0.11)
    for i in range(7):
        a = i / 7 * 6.283 + random.random(); rr = r * random.uniform(0.5, 0.68)
        boule(nom + '_h%d' % i, rr, x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, h * 0.55 + random.uniform(0, 0.25), random.choice(['feuille', 'feuille2']), sub=2)
    boule(nom + '_hc', r * 0.75, x, y, h * 0.78, 'feuille2', sub=3)
def buisson(nom, x, y, r=0.22, fleurs=True):
    for i in range(3): boule(nom + '%d' % i, r * random.uniform(0.7, 1), x + random.uniform(-r, r) * 0.5, y + random.uniform(-r, r) * 0.5, r * 0.6, random.choice(['feuille', 'haie']), sub=2)
    if fleurs:
        for i in range(5): boule(nom + 'f%d' % i, 0.04, x + random.uniform(-r, r), y + random.uniform(-r, r), r * 1.05, random.choice(['fleur1', 'fleur2', 'fleur3']), sub=1)

# ------------------------------------------------------------------ la scène : un bout de carte de 3×3 cases
K.debut('COL_DA_' + STYLE)
S = 3 * T; H = S / 2
bloc('Sol', S, S, 0.12, 0, 0, -0.12, 'herbe', bev=0.05)
bloc('SolBord', S + 0.06, S + 0.06, 0.3, 0, 0, -0.42, 'terre', bev=0.05)
for i in range(26):   # des touffes et taches d'herbe plus claires
    boule('Touffe%d' % i, random.uniform(0.08, 0.16), random.uniform(-H + 0.2, H - 0.2), random.uniform(-H + 0.2, H - 0.2), 0.0, 'herbe2', sz=0.35, sub=2)
# le chemin pavé qui mène à la mairie, pierre par pierre
for i in range(9):
    for j in range(3):
        bloc('Pave%d_%d' % (i, j), 0.3, 0.27, 0.05, 2.6 - i * 0.34 + (j % 2) * 0.05, -2.45 + j * 0.3, -0.02, random.choice(['pave', 'pave', 'pave2']), rz=random.uniform(-0.08, 0.08), bev=0.03)
for i in range(6):
    for j in range(3):
        bloc('PaveB%d_%d' % (i, j), 0.27, 0.3, 0.05, -0.15 + j * 0.3, -2.1 + i * 0.32, -0.02, random.choice(['pave', 'pave2']), rz=random.uniform(-0.08, 0.08), bev=0.03)

# --- la mairie (au fond, 2×2 cases), façade vers +x
MX, MY = -1.0, 0.9
bloc('M_Socle', 2.9, 3.4, 0.25, MX, MY, 0.0, 'pierre', bev=0.04)
bloc('M_Corps', 2.6, 3.2, 1.55, MX, MY, 0.25, 'mur', bev=0.03)
bloc('M_Bandeau', 2.66, 3.26, 0.1, MX, MY, 1.0, 'pierre', bev=0.02)
bloc('M_Corniche', 2.74, 3.34, 0.12, MX, MY, 1.78, 'pierre', bev=0.03)
for yy in (-1.55, 1.55):
    for xx in (-1.25, 1.25): bloc('M_Chaine%.1f%.1f' % (xx, yy), 0.18, 0.18, 1.55, MX + xx, MY + yy, 0.25, 'pierre', bev=0.02)
toit('M_Toit', MX, MY, 1.9, 2.6, 3.2, 1.0, M['ardoise'], M['ardoise'], faite='Y', rangs=8)
# l'avant-corps central, son fronton, l'horloge, le balcon
bloc('M_Avant', 0.35, 1.2, 1.85, MX + 1.45, MY, 0.25, 'mur2', bev=0.03)
K.prisme('M_Fronton', [(-0.7, 0), (0.7, 0), (0, 0.55)], 0.4, 'X', M['pierre'], x=MX + 1.45, y=MY, z=2.1)
cyl('M_Horloge', 0.22, 0.06, MX + 1.66, MY, 2.35, 'cadre', seg=24, axis='X'); cyl('M_HorlogeC', 0.25, 0.04, MX + 1.64, MY, 2.35, 'or_', seg=24, axis='X')
bloc('M_Aig1', 0.02, 0.02, 0.15, MX + 1.7, MY, 2.33, 'boisF', bev=0); bloc('M_Aig2', 0.02, 0.12, 0.02, MX + 1.7, MY + 0.05, 2.35, 'boisF', bev=0)
bloc('M_Balcon', 0.3, 1.0, 0.06, MX + 1.72, MY, 1.08, 'pierre', bev=0.02)
for k in range(7): cyl('M_Bal%d' % k, 0.02, 0.26, MX + 1.84, MY - 0.45 + k * 0.15, 1.14, 'boisF', seg=6)
bloc('M_BalMain', 0.04, 1.0, 0.04, MX + 1.84, MY, 1.4, 'boisF', bev=0)
fenetre('M_FB', MX + 1.62, MY, 1.15, 0.36, 0.55, '+x', volets=False)
bloc('M_Porte', 0.08, 0.55, 0.8, MX + 1.62, MY, 0.25, 'porte', bev=0.02)
K.prisme('M_PorteArc', [(-0.32, 0), (0.32, 0), (0, 0.18)], 0.1, 'X', M['pierre'], x=MX + 1.64, y=MY, z=1.04)
for k in range(3): bloc('M_Marche%d' % k, 0.3 - k * 0.08, 1.0 - k * 0.15, 0.08, MX + 1.95 - k * 0.06, MY, k * 0.08, 'pierre', bev=0.02)
for yy in (-1.05, -0.65, 0.65, 1.05):
    fenetre('M_Fr%.2f' % yy, MX + 1.31, MY + (yy * 1.25), 0.5, 0.3, 0.42, '+x', volets=False)
    fenetre('M_Fh%.2f' % yy, MX + 1.31, MY + (yy * 1.25), 1.25, 0.3, 0.4, '+x', volets=True, jardiniere=True)
for xx in (-0.7, 0.0, 0.7):
    fenetre('M_Gr%.1f' % xx, MX + xx, MY - 1.61, 0.5, 0.3, 0.42, '-y', volets=True)
    fenetre('M_Gh%.1f' % xx, MX + xx, MY - 1.61, 1.25, 0.3, 0.4, '-y', volets=True, jardiniere=True)
# le campanile et le drapeau
bloc('M_Clocheton', 0.4, 0.4, 0.45, MX, MY, 2.55, 'mur2', bev=0.02); K.prisme('M_ClochToit', [(-0.28, 0), (0.28, 0), (0, 0.35)], 0.56, 'Y', M['ardoise'], x=MX, y=MY, z=3.0)
cyl('M_Mat', 0.025, 1.0, MX + 1.9, MY + 0.75, 0.0, 'cadre', seg=8); bloc('M_Drapeau', 0.02, 0.42, 0.28, MX + 1.9, MY + 0.97, 0.68, 'drapeau', bev=0)
# --- la maison (devant, à gauche), façade vers -y, maison de bourg à colombages
HX, HY = 1.7, 1.55
bloc('H_Socle', 1.5, 1.3, 0.2, HX, HY, 0.0, 'pierre', bev=0.04)
bloc('H_Rdc', 1.4, 1.2, 0.75, HX, HY, 0.2, 'mur', bev=0.03)
bloc('H_Etage', 1.5, 1.3, 0.7, HX, HY, 0.95, 'mur2', bev=0.03)
for k in range(5): bloc('H_Colo%d' % k, 0.06, 0.04, 0.7, HX - 0.6 + k * 0.3, HY - 0.67, 0.95, 'boisF', bev=0)
bloc('H_Sabl', 1.52, 0.05, 0.06, HX, HY - 0.67, 0.95, 'boisF', bev=0); bloc('H_Sabl2', 1.52, 0.05, 0.06, HX, HY - 0.67, 1.6, 'boisF', bev=0)
for s in (1, -1): bloc('H_Diag%d' % s, 0.05, 0.04, 0.78, HX + s * 0.45, HY - 0.68, 0.98, 'boisF', rx=0, ry=s * 0.6, bev=0)
toit('H_Toit', HX, HY, 1.65, 1.5, 1.3, 0.85, M['tuile'], M['tuile2'], faite='X', rangs=6)
bloc('H_Chem', 0.26, 0.26, 0.75, HX + 0.4, HY + 0.2, 1.9, 'pierre', bev=0.03); bloc('H_ChemC', 0.32, 0.32, 0.06, HX + 0.4, HY + 0.2, 2.65, 'boisF', bev=0.02)
bloc('H_Lucarne', 0.36, 0.3, 0.32, HX - 0.2, HY - 0.42, 1.95, 'mur2', bev=0.02); K.prisme('H_LucToit', [(-0.24, 0), (0.24, 0), (0, 0.2)], 0.36, 'Y', M['tuile'], x=HX - 0.2, y=HY - 0.42, z=2.27)
fenetre('H_Luc', HX - 0.2, HY - 0.58, 2.0, 0.18, 0.2, '-y', volets=False)
bloc('H_Porte', 0.38, 0.06, 0.6, HX + 0.35, HY - 0.62, 0.2, 'porte', bev=0.02); bloc('H_PorteCad', 0.46, 0.05, 0.66, HX + 0.35, HY - 0.615, 0.17, 'cadre', bev=0)
bloc('H_Auvent', 0.6, 0.3, 0.05, HX + 0.35, HY - 0.75, 0.86, 'tuile', rx=0.3, bev=0.02)
bloc('H_Marche', 0.5, 0.2, 0.08, HX + 0.35, HY - 0.75, 0.0, 'pierre', bev=0.02)
fenetre('H_F1', HX - 0.3, HY - 0.61, 0.4, 0.3, 0.38, '-y', volets=True, jardiniere=True)
fenetre('H_F2', HX - 0.3, HY - 0.66, 1.08, 0.3, 0.38, '-y', volets=True, jardiniere=True)
fenetre('H_F3', HX + 0.35, HY - 0.66, 1.08, 0.3, 0.38, '-y', volets=True)
fenetre('H_F4', HX + 0.71, HY, 0.45, 0.28, 0.36, '+x', volets=True); fenetre('H_F5', HX + 0.76, HY, 1.12, 0.28, 0.36, '+x', volets=True, jardiniere=True)
cyl('H_Lanterne', 0.05, 0.12, HX + 0.65, HY - 0.68, 0.7, 'or_', seg=8)
# --- la carte autour : arbres, haie, clôture, fleurs, un banc, un lampadaire, une fontaine
arbre('A1', -3.0, -2.7, 1.9, 0.7); arbre('A2', 2.95, 3.0, 1.7, 0.6); arbre('A3', -3.0, 3.0, 2.1, 0.75)
for i in range(7): buisson('Haie%d' % i, 0.25 + i * 0.36, 2.95, 0.2, fleurs=False)
for i in range(9): cyl('Pique%d' % i, 0.03, 0.32, 0.9 + i * 0.3, 0.5, 0.0, 'cadre', seg=6)
bloc('Lisse', 2.5, 0.03, 0.04, 2.1, 0.5, 0.22, 'cadre', bev=0)
for i, (x, y) in enumerate([(2.9, -1.0), (-2.9, -1.4), (0.6, -3.0), (3.05, 0.2)]): buisson('Fl%d' % i, x, y, 0.22)
bloc('Banc', 0.55, 0.16, 0.05, 2.4, -1.55, 0.2, 'bois', bev=0.02); bloc('BancD', 0.55, 0.04, 0.18, 2.4, -1.47, 0.25, 'bois', bev=0.02)
for s in (1, -1): bloc('BancP%d' % s, 0.04, 0.14, 0.2, 2.4 + s * 0.22, -1.55, 0.0, 'boisF', bev=0)
cyl('Lamp', 0.035, 1.25, 0.95, -1.2, 0.0, 'boisF', seg=8); cyl('LampPied', 0.08, 0.12, 0.95, -1.2, 0.0, 'boisF', seg=8)
boule('LampT', 0.1, 0.95, -1.2, 1.34, 'or_', sub=2); K.prisme('LampC', [(-0.13, 0), (0.13, 0), (0, 0.12)], 0.26, 'Y', M['boisF'], x=0.95, y=-1.2, z=1.42)
cyl('Fontaine', 0.42, 0.22, -0.6, -2.4, 0.0, 'pierre', seg=24); cyl('FontEau', 0.36, 0.04, -0.6, -2.4, 0.2, 'eau', seg=24)
cyl('FontCol', 0.07, 0.45, -0.6, -2.4, 0.2, 'pierre', seg=10); boule('FontVasque', 0.16, -0.6, -2.4, 0.62, 'pierre', sz=0.4, sub=2)

objs = K.objets()
bpy.context.view_layer.update()
A.nettoyer_encre()
ep = float(os.environ.get('NE_EP', {'toon': 0.028, 'peint': 0.014, 'aquarelle': 0.008}[STYLE]))
if ep: A.encrer(objs, ep=ep)
sc = bpy.context.scene
sun = bpy.data.objects['LGT_Soleil']; sun.data.color = {'toon': (1, 0.98, 0.94), 'peint': (1, 0.95, 0.86), 'aquarelle': (1, 0.93, 0.8)}[STYLE]
meta = A.rendre('da_' + STYLE, K.objets(), k=5, dossier=OUTD)
bpy.ops.wm.save_mainfile()
result_meta = meta
