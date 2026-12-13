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
DOUX = STYLE in ('doux', 'illustre')   # « illustre » : la lumière douce de « doux », plus de la peinture (textures, feuillage en touches, filtre pictural)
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
    if DOUX:
        # (esprit « jouet en pâte douce ») : une vraie lumière, des matières lisses et mates, pas de grain ni de contour
        out = _n(nt, 'ShaderNodeOutputMaterial'); bs = _n(nt, 'ShaderNodeBsdfPrincipled')
        L.new(bs.outputs[0], out.inputs[0])
        m['ne_base'] = hexc; m['ne_nuit'] = nuit or ''; m.diffuse_color = (*A.srgb(hexc), 1)
        if emit:
            bs.inputs['Emission Color'].default_value = (*A.srgb(emit), 1); bs.inputs['Emission Strength'].default_value = 3.0
        bs.inputs['Base Color'].default_value = (*A.srgb(hexc), 1)
        bs.inputs['Roughness'].default_value = 0.08 if nom in ('vitre', 'eau') else 0.72
        try: bs.inputs['Specular IOR Level'].default_value = 0.35
        except Exception: pass
        if STYLE == 'illustre' and nom not in ('vitre', 'eau', 'herbe'):
            tc0 = _n(nt, 'ShaderNodeTexCoord'); n0 = _n(nt, 'ShaderNodeTexNoise'); n0.inputs['Scale'].default_value = 5.0
            n0.inputs['Detail'].default_value = 4; n0.inputs['Distortion'].default_value = 1.6; L.new(tc0.outputs['Object'], n0.inputs['Vector'])
            r0 = _n(nt, 'ShaderNodeMapRange'); r0.inputs[1].default_value = 0.3; r0.inputs[2].default_value = 0.7
            lo = 0.84 if nom in ('mur', 'mur2', 'pierre') else 0.9; r0.inputs[3].default_value = lo; r0.inputs[4].default_value = 1.06
            L.new(n0.outputs['Fac'], r0.inputs[0])
            hs0 = _n(nt, 'ShaderNodeHueSaturation'); hs0.inputs['Color'].default_value = (*A.srgb(hexc), 1)
            L.new(r0.outputs[0], hs0.inputs['Value']); L.new(hs0.outputs[0], bs.inputs['Base Color'])
        if nom == 'herbe' and STYLE == 'illustre':
            tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 4
            nz.inputs['Distortion'].default_value = 0.8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
            mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 9.0, 1.0); mp.inputs['Rotation'].default_value = (0, 0, 0.6)
            L.new(tc.outputs['Object'], mp.inputs[0])
            st = _n(nt, 'ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 3.0; st.inputs['Detail'].default_value = 6; L.new(mp.outputs[0], st.inputs['Vector'])
            mix = _n(nt, 'ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = 0.35; L.new(st.outputs['Fac'], mix.inputs[0])
            sc0 = _n(nt, 'ShaderNodeMath'); sc0.operation = 'MULTIPLY'; sc0.inputs[1].default_value = 0.8; L.new(nz.outputs['Fac'], sc0.inputs[0]); L.new(sc0.outputs[0], mix.inputs[2])
            cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements; cr.color_ramp.interpolation = 'EASE'
            E[0].position, E[0].color = 0.38, (*A.srgb('6EAA42'), 1); E[1].position, E[1].color = 0.72, (*A.srgb('C2DE78'), 1)
            e = E.new(0.52); e.color = (*A.srgb('90C656'), 1); e = E.new(0.62); e.color = (*A.srgb('A6D262'), 1)
            L.new(mix.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
            return m
        if nom in ('herbe',):
            # un gazon tondu : de grandes taches douces, à peine visibles
            tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 1
            L.new(tc.outputs['Object'], nz.inputs['Vector'])
            cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements
            E[0].position, E[0].color = 0.4, (*A.srgb(hexc), 1); E[1].position, E[1].color = 0.62, (*A.srgb(PAL_DOUX['herbe2']), 1)
            L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], bs.inputs['Base Color'])
        return m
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
        hs = _n(nt, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.15; L.new(base.outputs[0], hs.inputs['Color'])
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
    if nom.startswith('feuille') or nom == 'haie':
        vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 26
        L.new(tc.outputs['Object'], vo.inputs['Vector'])
        vr = _n(nt, 'ShaderNodeMapRange'); vr.inputs[1].default_value = 0.0; vr.inputs[2].default_value = 0.55
        vr.inputs[3].default_value = 1.1; vr.inputs[4].default_value = 0.78; vr.clamp = True
        L.new(vo.outputs['Distance'], vr.inputs[0])
        vc = _n(nt, 'ShaderNodeCombineColor'); [L.new(vr.outputs[0], vc.inputs[i]) for i in range(3)]
        c = mul(c, vc.outputs[0])
    L.new(c, em.inputs[0])
    return m

PAL_DOUX = dict(herbe='8ACB5C', herbe2='A2D872', terre='D9B585', pave='F2E6CE', pave2='E0CFAE', mur='FFF4E0', mur2='F7E3C2', pierre='D9CFBE',
                tuile='EC8560', tuile2='DC7050', ardoise='7096D2', bois='CC9A6C', boisF='8E6648', volet='6CC6DA', porte='E07060',
                feuille='5DB653', feuille2='86CF5F', tronc='A97A52', fleur1='FF8FAA', fleur2='FFE46E', fleur3='FFFFFF', vitre='BFE8F6', cadre='FFFFFF',
                drapeau='5E9BE8', or_='F4D070', haie='54AA50', eau='8CDDEE')
PAL = {
    'doux': PAL_DOUX,
    'illustre': dict(PAL_DOUX, herbe='88B954', terreF='8A5634', herbe2='A6CB6A', terre='A8744A', pave='E6DCC6', pave2='CFC2A6', mur='EEE7DA', mur2='E3D8C3', pierre='CBC2B2',
                     tuile='E27C50', tuile2='CB663E', ardoise='3F66C2', bois='A87650', boisF='6E4E36', volet='5AA2C2', porte='C4473E',
                     feuille='5C9A3E', feuille2='88BA58', tronc='75553A', haie='4E8C3C'),
    'peint':     dict(herbe='79C04A', herbe2='9BD45A', terre='C9A26A', pave='D8C7A6', pave2='BFAA88', mur='F4E3C3', mur2='EAD2A8', pierre='B9AE9C',
                      tuile='D2603A', tuile2='B84A2E', ardoise='5B6A8A', bois='9C6A3E', boisF='6E4628', volet='4F93C9', porte='B5452F',
                      feuille='4FA048', feuille2='7CC24E', tronc='7A5232', fleur1='F25C7A', fleur2='FFD34E', fleur3='FFFFFF', vitre='8EC9E8', cadre='FFFFFF',
                      drapeau='3C7BD9', or_='F0C24A', haie='3F8F3E', eau='6CC4E8'),
    'toon':      dict(herbe='5DBB3C', herbe2='7ED04A', terre='D9B070', pave='E6D6B0', pave2='C9B48C', mur='FFF1D6', mur2='F4DDB0', pierre='C8BDA8',
                      tuile='E2582E', tuile2='C4401E', ardoise='4A64A8', bois='B0703A', boisF='7A4A22', volet='2F9BE0', porte='D2412A',
                      feuille='3FB04A', feuille2='66CC4A', tronc='8A5A30', fleur1='FF4F7A', fleur2='FFE040', fleur3='FFFFFF', vitre='7FD4F4', cadre='FFFFFF',
                      drapeau='2F7AF0', or_='FFD040', haie='2F9A40', eau='5FD0F0'),
    'aquarelle': dict(herbe='7DB65A', herbe2='A3CE6C', terre='C9A47A', pave='E2D3B4', pave2='C7B192', mur='F3E6CC', mur2='E8D3AE', pierre='BCB1A0',
                      tuile='D6704A', tuile2='BC5A3C', ardoise='5F7AA6', bois='A6784E', boisF='6E5038', volet='5E9CC4', porte='B85A48',
                      feuille='5A9E48', feuille2='88C05A', tronc='7A5A40', fleur1='F07A92', fleur2='F6D45A', fleur3='FFFBF2', vitre='9CCDE6', cadre='FAF4EA',
                      drapeau='4E86D0', or_='E6C468', haie='4C8C48', eau='7EC6DE'),
}[STYLE]
# (la végétation détaillée : des tons en plus, pour tous les styles)
for k2, v2 in dict(feuille3='3C7440', feuilleJ='B6D46A', herbe3='5E9A48', fleur4='A98AD8', fleur5='F29A4A', mousse='8AA85A', tronc2='5E4632').items(): PAL.setdefault(k2, v2)
M = {k: matiere(k, v, grain=0.14 if k in ('herbe', 'herbe2', 'herbe3', 'feuille', 'feuille2', 'feuille3', 'feuilleJ', 'haie') else 0.09,
                nuit=('FFD37A' if k == 'vitre' else None)) for k, v in PAL.items()}

# ------------------------------------------------------------------ outils : des blocs posés, tournés, arrondis
random.seed(4)
def bloc(nom, sx, sy, sz, x, y, z, m, rx=0, ry=0, rz=0, bev=0.0, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector(((1 if v.co.x > 0 else -1) * sx / 2, (1 if v.co.y > 0 else -1) * sy / 2, sz if v.co.z > 0 else 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if DOUX:
        bev = min(0.12, max(bev * 1.6, min(sx, sy, sz) * 0.22, 0.012)); seg = 4
    o = K._obj(nom, bm, M[m] if isinstance(m, str) else m, smooth=(DOUX), bev=bev, seg=seg)
    if DOUX and o.modifiers.get('Bevel'):
        o.modifiers['Bevel'].harden_normals = True; o.modifiers['Bevel'].limit_method = 'NONE'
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
            if STYLE == 'illustre':
                nt_ = max(3, int(L_ / 0.2)); lt = L_ / nt_
                for j in range(nt_):
                    mm = random.choice([mt, mt, mt2])
                    off = (j + 0.5) * lt - L_ / 2 + (lt * 0.5 if i % 2 else 0) * 0
                    if faite == 'Y': bloc('%s_r%d_%d_%d' % (nom, s, i, j), ep, lt * 0.94, 0.07, cx + s * d, cy + off, zz - 0.035, mm, ry=s * pente, bev=0.02)
                    else: bloc('%s_r%d_%d_%d' % (nom, s, i, j), lt * 0.94, ep, 0.07, cx + off, cy + s * d, zz - 0.035, mm, rx=-s * pente, bev=0.02)
                continue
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

from mathutils import noise as NZ
def amas(nom, r, x, y, z, m, sx=1, sy=1, sz=1, rugo=0.22, sub=3, graine=0):
    """Une touffe de feuillage : une sphère cabossée (bosses de feuilles), pas une boule lisse."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    o3 = Vector((graine * 3.1, graine * 1.7, graine * 2.3))
    for v in bm.verts:
        n = v.co.normalized()
        d = 1 + rugo * (NZ.noise(n * 2.2 + o3) * 0.7 + NZ.noise(n * 5.5 + o3) * 0.45)
        v.co = Vector((n.x * r * sx * d, n.y * r * sy * d, n.z * r * sz * d))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K._obj(nom, bm, M[m] if isinstance(m, str) else m, smooth=True)
    o.location = (x, y, z); return o

def arbre(nom, x, y, h=1.9, r=0.75, sorte='feuillu'):
    """Un arbre détaillé : tronc noueux qui s'évase, branches maîtresses, houppier fait de 30 à 40 touffes
    (sombres au cœur, claires au soleil), quelques feuilles dorées au sommet."""
    g = random.random() * 100
    cyl(nom + '_pied', 0.2, 0.14, x, y, 0.0, 'tronc', seg=12, r2=0.12)
    cyl(nom + '_t', 0.12, h * 0.55, x, y, 0.1, 'tronc', seg=12, r2=0.08)
    for i in range(3):   # les racines
        a = i * 2.1 + g; bloc(nom + '_rac%d' % i, 0.26, 0.07, 0.06, x + math.cos(a) * 0.14, y + math.sin(a) * 0.14, 0.0, 'tronc2', rz=a, bev=0.02)
    if sorte == 'sapin':
        for i in range(6):
            t = i / 6; rr = r * (1.05 - t * 0.85)
            amas(nom + '_s%d' % i, rr, x, y, h * (0.32 + t * 0.62), random.choice(['feuille3', 'feuille']), sz=0.45, rugo=0.3, sub=3, graine=g + i)
        amas(nom + '_cime', r * 0.18, x, y, h * 1.02, 'feuille', sz=1.4, rugo=0.2, sub=2, graine=g)
        return
    for i in range(3):   # les branches maîtresses
        a = i * 2.2 + g; bloc(nom + '_br%d' % i, 0.06, 0.06, r * 0.7, x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, h * 0.5, 'tronc', rx=math.sin(a) * -0.7, ry=math.cos(a) * 0.7, bev=0.02)
    hc = h * 0.78
    amas(nom + '_coeur', r * 0.82, x, y, hc, 'feuille3', sz=0.82, rugo=0.18, graine=g)
    n = 34
    for i in range(n):
        u = random.uniform(-1, 1); a = random.uniform(0, 6.283); q = math.sqrt(1 - u * u)
        px, py, pz = math.cos(a) * q, math.sin(a) * q, u * 0.8
        if pz < -0.55: continue
        haut = (pz + 0.55) / 1.35
        m = 'feuilleJ' if haut > 0.8 and random.random() < 0.5 else ('feuille2' if haut > 0.45 else ('feuille' if haut > 0.15 else 'feuille3'))
        amas(nom + '_f%d' % i, r * random.uniform(0.26, 0.38), x + px * r * 0.82, y + py * r * 0.82, hc + pz * r * 0.82, m, rugo=0.24, sub=3, graine=g + i)

def buisson(nom, x, y, r=0.24, fleurs=True, coul=None):
    """Un buisson rond, en cinq touffes cabossées, piqué de fleurs."""
    g = random.random() * 100
    amas(nom + '_c', r, x, y, r * 0.55, 'feuille3', sz=0.75, rugo=0.2, sub=2, graine=g)
    for i in range(5):
        a = i * 1.26 + g
        amas(nom + '_%d' % i, r * random.uniform(0.5, 0.65), x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * random.uniform(0.55, 0.85), random.choice(['feuille', 'feuille2', 'haie']), rugo=0.24, sub=3, graine=g + i)
    if fleurs:
        c = coul or random.choice(['fleur1', 'fleur2', 'fleur3', 'fleur4'])
        for i in range(14):
            u = random.uniform(0.1, 1); a = random.uniform(0, 6.283)
            boule(nom + '_fl%d' % i, 0.03, x + math.cos(a) * r * 0.85 * u, y + math.sin(a) * r * 0.85 * u, r * (0.75 + 0.45 * (1 - u)), c, sub=1)

if DOUX:
    def arbre(nom, x, y, h=1.9, r=0.75, sorte='feuillu'):
        g = random.random() * 100
        cyl(nom + '_t', 0.13, h * 0.55, x, y, 0.0, 'tronc', seg=16, r2=0.1)
        if sorte == 'sapin':
            for i in range(3):
                t = i / 3; rr = r * (1.0 - t * 0.55)
                amas(nom + '_s%d' % i, rr, x, y, h * (0.42 + t * 0.32), 'feuille' if i % 2 else 'feuille2', sz=0.62, rugo=0.03, sub=4, graine=g + i)
            return
        amas(nom + '_h0', r, x, y, h * 0.85, 'feuille', sz=0.9, rugo=0.04, sub=4, graine=g)
        amas(nom + '_h1', r * 0.62, x + r * 0.35, y - r * 0.3, h * 0.72, 'feuille', rugo=0.04, sub=4, graine=g + 1)
        amas(nom + '_h2', r * 0.55, x - r * 0.1, y + r * 0.1, h * 1.12, 'feuille2', rugo=0.04, sub=4, graine=g + 2)
    def buisson(nom, x, y, r=0.24, fleurs=True, coul=None):
        g = random.random() * 100
        amas(nom + '_a', r, x, y, r * 0.55, 'haie', sz=0.8, rugo=0.05, sub=4, graine=g)
        amas(nom + '_b', r * 0.7, x + r * 0.4, y - r * 0.3, r * 0.45, 'feuille', sz=0.8, rugo=0.05, sub=4, graine=g + 1)
        if fleurs:
            c = coul or random.choice(['fleur1', 'fleur2', 'fleur3'])
            for i in range(4):
                a = i * 1.6 + g; fleur(nom + '_fl%d' % i, x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.95, c, 0.045)
    def fleur(nom, x, y, z, c, t=0.05):
        for k2 in range(5):
            a = k2 * 1.2566; boule(nom + '_p%d' % k2, t * 0.55, x + math.cos(a) * t * 0.6, y + math.sin(a) * t * 0.6, z, c, sz=0.5, sub=2)
        boule(nom + '_c', t * 0.4, x, y, z + 0.01, 'fleur2' if c != 'fleur2' else 'or_', sz=0.6, sub=2)

def touche_mat(nom, hexc):
    name = 'DA_%s_touche_%s' % (STYLE, nom)
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = _n(nt, 'ShaderNodeOutputMaterial'); bs = _n(nt, 'ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    bs.inputs['Base Color'].default_value = (*A.srgb(hexc), 1); bs.inputs['Roughness'].default_value = 0.8
    tc = _n(nt, 'ShaderNodeTexCoord'); sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
    # distance au centre de la carte, bord rongé par un bruit : une touche ronde et irrégulière
    mx = _n(nt, 'ShaderNodeMath'); mx.operation = 'SUBTRACT'; mx.inputs[1].default_value = 0.5; L.new(sep.outputs[0], mx.inputs[0])
    my = _n(nt, 'ShaderNodeMath'); my.operation = 'SUBTRACT'; my.inputs[1].default_value = 0.5; L.new(sep.outputs[1], my.inputs[0])
    cmb = _n(nt, 'ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(my.outputs[0], cmb.inputs[1])
    ln = _n(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
    nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 3; L.new(tc.outputs['UV'], nz.inputs['Vector'])
    ad = _n(nt, 'ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.28; ad.inputs[2].default_value = 0.0
    L.new(nz.outputs['Fac'], ad.inputs[0]); L.new(ln.outputs['Value'], ad.inputs[2])
    lt = _n(nt, 'ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.47; L.new(ad.outputs[0], lt.inputs[0])
    L.new(lt.outputs[0], bs.inputs['Alpha'])
    try: m.surface_render_method = 'DITHERED'
    except Exception: m.blend_method = 'CLIP'
    m['ne_base'] = hexc; m['ne_nuit'] = ''; m.diffuse_color = (*A.srgb(hexc), 1)
    return m

def touches(nom, centres, n, taille, tons):
    """Le feuillage en touches de pinceau : des centaines de petites cartes posées sur les boules, tournées vers
    l'extérieur ; le ton dépend de la hauteur (sombre en bas, clair et doré en haut)."""
    paquets = {t: bmesh.new() for t in tons}
    for i in range(n):
        cx, cy, cz, r = random.choice(centres)
        u = random.uniform(-0.6, 1); a = random.uniform(0, 6.283); q = math.sqrt(max(0, 1 - u * u))
        nrm = Vector((math.cos(a) * q, math.sin(a) * q, u)); p = Vector((cx, cy, cz)) + nrm * r * random.uniform(0.92, 1.08)
        haut = (u + 0.6) / 1.6
        t = tons[min(len(tons) - 1, int(haut * len(tons) + random.uniform(-0.6, 0.6)))] if random.random() > 0.1 else tons[0]
        tang = nrm.cross(Vector((0, 0, 1)))
        if tang.length < 0.1: tang = Vector((1, 0, 0))
        tang.normalize(); bit = nrm.cross(tang); rot = random.uniform(0, 6.283)
        e1 = (tang * math.cos(rot) + bit * math.sin(rot)) * taille * random.uniform(0.8, 1.3); e2 = nrm.cross(e1) * 0.6
        bm = paquets[t]; uvl = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = bm.faces.new(vs)
        for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
    for t, bm in paquets.items():
        o = K._obj('%s_%s' % (nom, t), bm, touche_mat(t, PAL[t])); o['ne_sans_encre'] = True

if STYLE == 'illustre':
    # Le feuillage « illustration » : de grosses touffes rondes (comme des nuages) qui se chevauchent, chacune
    # peinte de la lumière vers l'ombre avec un glissement de teinte : vert-jaune au soleil, vert, puis vert-bleu
    # sarcelle dans l'ombre. Un liseré de petites touches casse la silhouette, le filtre pictural fond le tout.
    def soleil_dir():
        sun = bpy.data.objects['LGT_Soleil']
        return (sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()
    def lobe_mat(nom, tons, alpha=False, forme='rond'):
        name = 'DA_illustre_lobe_%s%s%s' % (nom, '_a' if alpha else '', '_f' if forme == 'feuille' else '')
        m = bpy.data.materials.get(name)
        if m: return m
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
        out = _n(nt, 'ShaderNodeOutputMaterial'); bs = _n(nt, 'ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
        bs.inputs['Roughness'].default_value = 0.85
        geo = _n(nt, 'ShaderNodeNewGeometry'); dv = _n(nt, 'ShaderNodeVectorMath'); dv.operation = 'DOT_PRODUCT'
        L.new(geo.outputs['Normal'], dv.inputs[0]); dv.inputs[1].default_value = soleil_dir()
        tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 3
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        ad = _n(nt, 'ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.6; ad.inputs[2].default_value = -0.3
        L.new(nz.outputs['Fac'], ad.inputs[0])
        sm = _n(nt, 'ShaderNodeMath'); sm.operation = 'ADD'; L.new(dv.outputs['Value'], sm.inputs[0]); L.new(ad.outputs[0], sm.inputs[1])
        cr = _n(nt, 'ShaderNodeValToRGB'); E = cr.color_ramp.elements; cr.color_ramp.interpolation = 'EASE'
        E[0].position, E[0].color = 0.0, (*A.srgb(tons[0]), 1); E[1].position, E[1].color = 0.95, (*A.srgb(tons[3]), 1)
        e = E.new(0.35); e.color = (*A.srgb(tons[1]), 1); e = E.new(0.65); e.color = (*A.srgb(tons[2]), 1)
        mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = -0.85; mr.inputs[2].default_value = 0.65
        L.new(sm.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], bs.inputs['Base Color'])
        if alpha:
            sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
            mx = _n(nt, 'ShaderNodeMath'); mx.operation = 'SUBTRACT'; mx.inputs[1].default_value = 0.5; L.new(sep.outputs[0], mx.inputs[0])
            my = _n(nt, 'ShaderNodeMath'); my.operation = 'SUBTRACT'; my.inputs[1].default_value = 0.5; L.new(sep.outputs[1], my.inputs[0])
            if forme == 'feuille':   # une touche en amande : étirée en u, pincée aux deux bouts
                sy2 = _n(nt, 'ShaderNodeMath'); sy2.operation = 'MULTIPLY'; sy2.inputs[1].default_value = 2.6; L.new(my.outputs[0], sy2.inputs[0])
                ab = _n(nt, 'ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(mx.outputs[0], ab.inputs[0])
                pin = _n(nt, 'ShaderNodeMath'); pin.operation = 'MULTIPLY_ADD'; pin.inputs[1].default_value = 1.4; pin.inputs[2].default_value = 0.0
                L.new(ab.outputs[0], pin.inputs[0]); L.new(sy2.outputs[0], pin.inputs[2])
                cmb = _n(nt, 'ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(pin.outputs[0], cmb.inputs[1])
            else:
                cmb = _n(nt, 'ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(my.outputs[0], cmb.inputs[1])
            ln = _n(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
            n2 = _n(nt, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5; L.new(tc.outputs['UV'], n2.inputs['Vector'])
            a2 = _n(nt, 'ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; a2.inputs[1].default_value = 0.15; L.new(n2.outputs['Fac'], a2.inputs[0]); L.new(ln.outputs['Value'], a2.inputs[2])
            lt = _n(nt, 'ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5; L.new(a2.outputs[0], lt.inputs[0])
            L.new(lt.outputs[0], bs.inputs['Alpha'])
            try: m.surface_render_method = 'DITHERED'
            except Exception: m.blend_method = 'CLIP'
        m['ne_base'] = tons[2]; m['ne_nuit'] = ''; m.diffuse_color = (*A.srgb(tons[2]), 1)
        return m
    TONS_ARBRE = ['3E7A5C', '5C9A48', '8CC052', 'C8DE74']     # ombre sarcelle, vert, vert clair, vert-jaune au soleil
    TONS_BUIS = ['336E52', '4C8C42', '72AE4A', 'A6CC5E']
    def lobe(nom, r, x, y, z, tons, sz=1.0):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for v in bm.verts: v.co = Vector((v.co.x * r, v.co.y * r, v.co.z * r * sz))
        o = K._obj(nom, bm, lobe_mat('%s' % tons[2], tons), smooth=True); o.location = (x, y, z); return o
    def lisere(nom, centres, n, taille, tons):
        """Un liseré de petites touches sur le pourtour des touffes, éclairées comme elles."""
        bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
        for i in range(n):
            cx, cy, cz, r, sz = random.choice(centres)
            u = random.uniform(-0.75, 1); a = random.uniform(0, 6.283); q = math.sqrt(max(0, 1 - u * u))
            nrm = Vector((math.cos(a) * q, math.sin(a) * q, u)).normalized()
            p = Vector((cx + nrm.x * r, cy + nrm.y * r, cz + nrm.z * r * sz)) + nrm * r * random.uniform(-0.02, 0.06)
            tang = nrm.cross(Vector((0, 0, 1)))
            if tang.length < 0.1: tang = Vector((1, 0, 0))
            tang.normalize(); bit = nrm.cross(tang); rot = random.uniform(0, 6.283)
            e1 = (tang * math.cos(rot) + bit * math.sin(rot)) * taille * random.uniform(0.7, 1.3); e2 = nrm.cross(e1).normalized() * e1.length * 0.75
            vs = [bm.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs); f.normal_update()
            if f.normal.dot(nrm) < 0: f.normal_flip()
            for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
        o = K._obj(nom, bm, lobe_mat(tons[2], tons, alpha=True)); o['ne_sans_encre'] = True
    def houppier(nom, C, tons, n_touches, taille, ampl=0.1):
        """Les touffes fondues en un seul volume (métaboules), cabossé par un bruit, puis couvert de touches en
        amande orientées comme des coups de pinceau : on ne voit plus des boules mais une masse de feuillage."""
        rmin = min(c[3] for c in C); res_ = max(0.015, min(0.06, rmin * 0.18))
        mb = bpy.data.metaballs.new(nom + '_mb'); mb.resolution = res_; mb.render_resolution = res_; mb.threshold = 0.6
        ob = bpy.data.objects.new(nom + '_mb', mb); bpy.context.scene.collection.objects.link(ob)
        for cx, cy, cz, rr, sz in C:
            el = mb.elements.new(); el.co = (cx, cy, cz); el.radius = rr * 1.35; el.type = 'BALL'; el.stiffness = 2.0
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb)
        bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        if not bm.faces:   # trop petit pour les métaboules : des boules fondues à la main
            for cx, cy, cz, rr, sz in C:
                rr_ = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr)
                for v in rr_['verts']: v.co = Vector((v.co.x + cx, v.co.y + cy, v.co.z * sz + cz))
        g0 = Vector((random.random() * 50, random.random() * 50, random.random() * 50))
        bm.normal_update()
        for v in bm.verts:
            d = NZ.noise(v.co * 2.4 + g0) * 0.7 + NZ.noise(v.co * 6.0 + g0) * 0.3
            v.co += v.normal * d * ampl
        bm.normal_update()
        faces = [(f.calc_center_median(), f.normal.copy(), f.calc_area()) for f in bm.faces]
        o = K._obj(nom + '_masse', bm, lobe_mat(tons[2], tons), smooth=True); o['ne_sans_encre'] = True
        # les touches, posées sur la masse, plus nombreuses là où la surface est grande
        tot = sum(a for _, _, a in faces); acc = []; t0 = 0
        for c, nrm, a in faces: t0 += a; acc.append(t0)
        import bisect
        bm2 = bmesh.new(); uvl = bm2.loops.layers.uv.verify()
        for i in range(n_touches):
            c, nrm, _ = faces[min(len(faces) - 1, bisect.bisect(acc, random.random() * tot))]
            p = c + nrm * random.uniform(-0.01, 0.05)
            # le coup de pinceau suit la pente : vers le bas et l'extérieur, avec un peu de jeu
            bas = Vector((0, 0, -1)); dirc = (bas - nrm * bas.dot(nrm))
            if dirc.length < 0.05: dirc = nrm.cross(Vector((1, 0, 0)))
            dirc.normalize(); ang = random.uniform(-0.7, 0.7)
            perp = nrm.cross(dirc)
            e1 = (dirc * math.cos(ang) + perp * math.sin(ang)) * taille * random.uniform(0.8, 1.4)
            e2 = nrm.cross(e1).normalized() * e1.length * 0.55
            vs = [bm2.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm2.faces.new(vs); f.normal_update()
            if f.normal.dot(nrm) < 0: f.normal_flip()
            for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
        o2 = K._obj(nom + '_touches', bm2, lobe_mat(tons[2], tons, alpha=True, forme='feuille')); o2['ne_sans_encre'] = True

    def arbre(nom, x, y, h=1.9, r=0.75, sorte='feuillu'):
        g = random.random() * 100
        # le tronc, épais, qui se sépare en deux branches qui entrent dans le feuillage
        cyl(nom + '_t', 0.095, h * 0.42, x, y, 0.0, 'tronc', seg=14, r2=0.065)
        cyl(nom + '_col', 0.15, 0.1, x, y, 0.0, 'tronc', seg=14, r2=0.095)
        for i, a in enumerate((g, g + 2.6)):
            bloc(nom + '_br%d' % i, 0.08, 0.08, h * 0.28, x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, h * 0.38, 'tronc', rx=math.sin(a) * -0.55, ry=math.cos(a) * 0.55, bev=0.03)
        # le houppier : une dizaine de touffes rondes, en ovale plus haut que large (bas, milieu, haut)
        hc = h * 0.62; C = []
        for etage, (n_, rr0, dz, ray) in enumerate(((4, 0.46, 0.0, 0.5), (4, 0.44, 0.55, 0.42), (2, 0.4, 1.0, 0.22))):
            for i in range(n_):
                a = g + i * 6.283 / n_ + etage * 0.6
                C.append((x + math.cos(a) * r * ray, y + math.sin(a) * r * ray, hc + dz * r + random.uniform(-0.06, 0.06) * r, r * rr0 * random.uniform(0.9, 1.1), 0.92))
        C.append((x, y, hc + 1.35 * r, r * 0.3, 0.95))
        houppier(nom, C, TONS_ARBRE, 3200, r * 0.075, ampl=r * 0.12)
    def buisson(nom, x, y, r=0.24, fleurs=True, coul=None):
        g = random.random() * 100
        C = [(x, y, r * 0.62, r * 0.85, 0.85)]
        C = [(x, y, r * 0.6, r * 0.7, 0.85), (x + r * 0.35, y - r * 0.25, r * 0.5, r * 0.5, 0.85), (x - r * 0.3, y + r * 0.2, r * 0.5, r * 0.5, 0.85)]
        houppier(nom, C, TONS_BUIS, 380, r * 0.13, ampl=r * 0.12)
        if fleurs:
            c = coul or random.choice(['fleur1', 'fleur2', 'fleur3'])
            for i in range(3):
                a = i * 2.1 + g; fleur(nom + '_fl%d' % i, x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, r * 1.15, c, 0.045)
    def touffes_herbe(nom, zones, n, exclure=None):
        """Quelques touffes de brins fins vert clair, comme dessinées d'un trait (pas un tapis de brins)."""
        bm = bmesh.new()
        for t in range(n):
            x0, x1, y0, y1 = random.choice(zones); cx, cy = random.uniform(x0, x1), random.uniform(y0, y1)
            if exclure and exclure(cx, cy): continue
            for b2 in range(random.randint(4, 7)):
                a = random.uniform(-0.6, 0.6) + 1.2; h = random.uniform(0.1, 0.2); w = 0.008
                bx, by = cx + random.uniform(-0.04, 0.04), cy + random.uniform(-0.04, 0.04)
                lean = random.uniform(-0.5, 0.5)
                v1 = bm.verts.new((bx - w, by, 0)); v2 = bm.verts.new((bx + w, by, 0)); v3 = bm.verts.new((bx + lean * h * 0.5, by + lean * h * 0.3, h))
                bm.faces.new((v1, v2, v3))
        o = K._obj(nom, bm, M['herbe2']); o['ne_sans_encre'] = True

def gazon(nom, zones, n=1600, exclure=None):
    if STYLE == 'illustre':   # quelques touches d'herbe courtes, et des fleurs
        for i in range(30):
            x0, x1, y0, y1 = random.choice(zones); cx, cy = random.uniform(x0, x1), random.uniform(y0, y1)
            if exclure and exclure(cx, cy): continue
            fleur(nom + '_fl%d' % i, cx, cy, 0.045, random.choice(['fleur3', 'fleur3', 'fleur3', 'fleur1', 'fleur2']), 0.075)
        touffes_herbe(nom + '_touffes', zones, 70, exclure)
        return
    if STYLE == 'doux':   # pas de brins : un gazon lisse, et quelques fleurs bien dessinées
        for i in range(40):
            x0, x1, y0, y1 = random.choice(zones); cx, cy = random.uniform(x0, x1), random.uniform(y0, y1)
            if exclure and exclure(cx, cy): continue
            fleur(nom + '_fl%d' % i, cx, cy, 0.05, random.choice(['fleur1', 'fleur3', 'fleur3', 'fleur2']), 0.085)
            cyl(nom + '_tige%d' % i, 0.008, 0.04, cx, cy, 0.0, 'feuille', seg=6)
        return
    """Des milliers de brins d'herbe en touffes, dans un seul objet (trois tons)."""
    for ton, frac in (('herbe3', 0.35), ('herbe', 0.4), ('herbe2', 0.25)):
        bm = bmesh.new()
        for t in range(int(n * frac / 5)):
            x0, x1, y0, y1 = random.choice(zones)
            cx, cy = random.uniform(x0, x1), random.uniform(y0, y1)
            if exclure and exclure(cx, cy): continue
            for b in range(5):
                a = random.uniform(0, 6.283); h = random.uniform(0.06, 0.15) * (0.5 if STYLE == 'illustre' else 1); w = random.uniform(0.012, 0.02)
                bx, by = cx + random.uniform(-0.05, 0.05), cy + random.uniform(-0.05, 0.05)
                px, py = -math.sin(a) * w, math.cos(a) * w
                tip = (bx + math.cos(a) * h * 0.35, by + math.sin(a) * h * 0.35, h)
                v1 = bm.verts.new((bx - px, by - py, 0)); v2 = bm.verts.new((bx + px, by + py, 0)); v3 = bm.verts.new(tip)
                bm.faces.new((v1, v2, v3))
        o = K._obj(nom + '_' + ton, bm, M[ton]); o["ne_sans_encre"] = True

def fleurs_champ(nom, zones, n=160, exclure=None):
    if DOUX: return
    """Des fleurs des champs dans l'herbe : pâquerettes, boutons d'or, coquelicots, campanules."""
    for c in ('fleur3', 'fleur2', 'fleur1', 'fleur4'):
        bm = bmesh.new()
        for i in range(n // 4):
            x0, x1, y0, y1 = random.choice(zones); cx, cy = random.uniform(x0, x1), random.uniform(y0, y1)
            if exclure and exclure(cx, cy): continue
            r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.028)
            for v in r['verts']: v.co = Vector((v.co.x + cx, v.co.y + cy, v.co.z * 0.6 + random.uniform(0.07, 0.13)))
        o = K._obj(nom + '_' + c, bm, M[c]); o["ne_sans_encre"] = True

def lierre(nom, x0, y0, x1, y1, z0, z1, n=26):
    if DOUX: return
    """Du lierre qui grimpe sur un mur, en petites touffes plaquées."""
    for i in range(n):
        t = random.random(); zz = z0 + (z1 - z0) * random.random() ** 1.6
        amas(nom + '%d' % i, random.uniform(0.07, 0.12), x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, zz, random.choice(['feuille', 'feuille3', 'feuille2']), sx=0.6 if x0 == x1 else 1, sy=0.6 if y0 == y1 else 1, rugo=0.35, sub=2, graine=i)

# ------------------------------------------------------------------ la scène : un bout de carte de 3×3 cases
K.debut('COL_DA_' + STYLE)
S = 3 * T; H = S / 2
bloc('Sol', S, S, 0.12, 0, 0, -0.12, 'herbe', bev=0.05)
bloc('SolBord', S + 0.06, S + 0.06, 0.3, 0, 0, -0.42, 'terre', bev=0.05)
if STYLE == 'illustre':
    bloc('SolLevre', S + 0.1, S + 0.1, 0.07, 0, 0, -0.13, 'herbe', bev=0.035)
    bloc('SolTerre2', S + 0.04, S + 0.04, 0.08, 0, 0, -0.33, M.get('terreF') or matiere('terreF', '8A5634'), bev=0.03)
# l'herbe : des milliers de brins et des fleurs des champs, sauf sous les bâtiments et sur le chemin
def occupe(x, y):
    return (-2.5 < x < 0.5 and -0.85 < y < 2.65) or (0.9 < x < 2.5 and 0.85 < y < 2.25) or (-0.25 < x < 2.8 and -2.7 < y < -1.95) or (-0.3 < x < 0.6 and -2.2 < y < 0.0)
ZONES = [(-H + 0.1, H - 0.1, -H + 0.1, H - 0.1)]
gazon('Gazon', ZONES, n=2600, exclure=occupe)
fleurs_champ('Fleurs', ZONES, n=200, exclure=occupe)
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
POS_ARBRES = []
if os.environ.get('NE_SANS_ARBRES'):
    _arbre_vrai = arbre
    def arbre(nom, x, y, h=1.9, r=0.75, sorte='feuillu'): POS_ARBRES.append((nom, x, y, h, r, sorte))
arbre('A1', -2.85, -2.65, 2.4 if STYLE == 'illustre' else 2.0, 0.85 if STYLE == 'illustre' else 0.78); arbre('A2', 2.9, 2.95, 2.2 if STYLE == 'illustre' else 1.8, 0.78 if STYLE == 'illustre' else 0.68); arbre('A3', -2.95, 2.95, 2.3, 0.62, sorte='sapin')
arbre('A4', -3.05, 0.35, 1.5, 0.5)
for i in range(7): buisson('Haie%d' % i, 0.25 + i * 0.36, 2.95, 0.2, fleurs=(i % 3 == 0), coul='fleur3')
lierre('Lierre', MX - 1.28, MY - 1.63, MX - 0.95, MY - 1.63, 0.25, 1.75, n=34)
for i, (x, y, c) in enumerate([(0.95, 0.85, 'fleur1'), (2.55, 0.85, 'fleur4'), (0.55, -0.5, 'fleur2')]): buisson('PiedMur%d' % i, x, y, 0.18, coul=c)
for i in range(9): cyl('Pique%d' % i, 0.03, 0.32, 0.9 + i * 0.3, 0.5, 0.0, 'cadre', seg=6)
bloc('Lisse', 2.5, 0.03, 0.04, 2.1, 0.5, 0.22, 'cadre', bev=0)
for i, (x, y) in enumerate([(2.9, -1.0), (-2.9, -1.4), (0.6, -3.05), (3.05, 0.2), (-1.6, -2.95)]): buisson('Fl%d' % i, x, y, 0.24)
bloc('Banc', 0.55, 0.16, 0.05, 2.4, -1.55, 0.2, 'bois', bev=0.02); bloc('BancD', 0.55, 0.04, 0.18, 2.4, -1.47, 0.25, 'bois', bev=0.02)
for s in (1, -1): bloc('BancP%d' % s, 0.04, 0.14, 0.2, 2.4 + s * 0.22, -1.55, 0.0, 'boisF', bev=0)
cyl('Lamp', 0.035, 1.25, 0.95, -1.2, 0.0, 'boisF', seg=8); cyl('LampPied', 0.08, 0.12, 0.95, -1.2, 0.0, 'boisF', seg=8)
boule('LampT', 0.1, 0.95, -1.2, 1.34, 'or_', sub=2); K.prisme('LampC', [(-0.13, 0), (0.13, 0), (0, 0.12)], 0.26, 'Y', M['boisF'], x=0.95, y=-1.2, z=1.42)
cyl('Fontaine', 0.42, 0.22, -0.6, -2.4, 0.0, 'pierre', seg=24); cyl('FontEau', 0.36, 0.04, -0.6, -2.4, 0.2, 'eau', seg=24)
cyl('FontCol', 0.07, 0.45, -0.6, -2.4, 0.2, 'pierre', seg=10); boule('FontVasque', 0.16, -0.6, -2.4, 0.62, 'pierre', sz=0.4, sub=2)

objs = K.objets()
bpy.context.view_layer.update()
A.nettoyer_encre()
ep = float(os.environ.get('NE_EP', {'toon': 0.028, 'peint': 0.014, 'aquarelle': 0.008, 'doux': 0.0, 'illustre': 0.008}[STYLE]))
if STYLE == 'illustre':   # pas de trait autour de chaque tuile : le toit garde son seul contour
    for o in objs:
        if '_r1_' in o.name or '_r-1_' in o.name: o['ne_sans_encre'] = True
inks = A.encrer(objs, ep=ep) if ep else []
if STYLE == 'illustre':
    # un trait brun sombre, tiré de la couleur de l'objet (plus foncé, un peu désaturé), pas rosé
    def encre_ill(src):
        b = src.get('ne_base') if src else None
        name = 'DA_ill_encre_%s' % (b or 'x')
        m = bpy.data.materials.get(name)
        if m: return m
        r_, g_, b_ = A.srgb(b) if b else (0.3, 0.3, 0.3)
        lum = (r_ + g_ + b_) / 3
        c = [max(0.0, (v * 0.6 + lum * 0.4) * 0.28) for v in (r_, g_, b_)]
        c = [c[0] * 1.0, c[1] * 0.92, c[2] * 0.8]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*c, 1)
        nt.links.new(em.outputs[0], out.inputs[0]); m.use_backface_culling = True
        return m
    for ink in inks:
        src_o = bpy.data.objects.get(ink.name[4:])
        for i, sl in enumerate(ink.data.materials):
            srcm = src_o.data.materials[i] if src_o and i < len(src_o.data.materials) else None
            ink.data.materials[i] = encre_ill(srcm)
sc = bpy.context.scene
sun = bpy.data.objects['LGT_Soleil']; sun.data.color = {'toon': (1, 0.98, 0.94), 'peint': (1, 0.95, 0.86), 'aquarelle': (1, 0.93, 0.8), 'doux': (1, 0.94, 0.84), 'illustre': (1, 0.93, 0.82)}[STYLE]
if DOUX:
    # une lumière de beau jour : un soleil chaud aux ombres douces, et le ciel bleu qui éclaire les ombres
    sun.data.energy = 3.4; sun.data.angle = math.radians(14)
    bg = sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.62, 0.76, 1.0, 1); bg.inputs[1].default_value = 0.85
    for k3, v3 in (('use_raytracing', True), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True)):
        try: setattr(sc.eevee, k3, v3)
        except Exception: pass
    vt = os.environ.get('NE_VT', 'Standard')
    try:
        sc.view_settings.view_transform = vt
        sc.view_settings.look = os.environ.get('NE_LOOK') or ('AgX - Punchy' if vt == 'AgX' else 'None')
    except Exception: pass
    if vt == 'Standard': sun.data.energy = float(os.environ.get('NE_SOLEIL', 2.5)); bg.inputs[1].default_value = float(os.environ.get('NE_CIEL', 0.62))
    if STYLE == 'illustre': bg.inputs[0].default_value = (0.5, 0.74, 0.92, 1)
if STYLE == 'illustre':
    try:
        sc.use_nodes = True
        tree = bpy.data.node_groups.get('NE_Compo')
        if tree: bpy.data.node_groups.remove(tree)
        tree = bpy.data.node_groups.new('NE_Compo', 'CompositorNodeTree')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        sc.compositing_node_group = tree
        rl = tree.nodes.new('CompositorNodeRLayers'); kw = tree.nodes.new('CompositorNodeKuwahara')
        try: kw.variation = 'ANISOTROPIC'
        except Exception: pass
        for k4, v4 in (('size', int(os.environ.get('NE_KUWA', 5))), ('uniformity', 4), ('sharpness', 0.6), ('eccentricity', 1.0)):
            try: setattr(kw, k4, v4)
            except Exception:
                try: kw.inputs[k4.capitalize()].default_value = v4
                except Exception: pass
        sa = tree.nodes.new('CompositorNodeSetAlpha'); 
        try: sa.mode = 'REPLACE_ALPHA'
        except Exception: pass
        out = tree.nodes.new('NodeGroupOutput')
        # après le pinceau : un peu de netteté (le grain revient) et de la saturation (moins pastel)
        last = kw.outputs[0]
        try:
            fl = tree.nodes.new('CompositorNodeFilter')
            try: fl.filter_type = 'SHARPEN'
            except Exception: pass
            try: fl.inputs['Fac'].default_value = float(os.environ.get('NE_NET', 0.35))
            except Exception:
                try: fl.inputs[0].default_value = float(os.environ.get('NE_NET', 0.35))
                except Exception: pass
            img_in = [i for i in fl.inputs if i.type == 'RGBA'][0]
            tree.links.new(last, img_in); last = fl.outputs[0]
        except Exception as e: print('net :', e)
        try:
            hsn = tree.nodes.new('CompositorNodeHueSat')
            for nm, v in (('Saturation', float(os.environ.get('NE_SAT', 1.25))), ('Value', 1.0), ('Hue', 0.5)):
                try: hsn.inputs[nm].default_value = v
                except Exception: pass
            img_in = [i for i in hsn.inputs if i.type == 'RGBA'][0]
            tree.links.new(last, img_in); last = hsn.outputs[0]
        except Exception as e: print('sat :', e)
        # sous le pinceau, un fond vert moyen (et pas noir) : les bords des feuilles ne s'assombrissent plus
        try:
            ao_ = tree.nodes.new('CompositorNodeAlphaOver')
            ins = [i for i in ao_.inputs if i.type == 'RGBA']
            ins[0].default_value = (0.42, 0.56, 0.3, 1)
            tree.links.new(rl.outputs['Image'], ins[1]); src_img = ao_.outputs[0]
        except Exception as e:
            print('fond :', e); src_img = rl.outputs['Image']
        tree.links.new(src_img, kw.inputs[0]); tree.links.new(last, sa.inputs[0]); tree.links.new(rl.outputs['Alpha'], sa.inputs[1])
        tree.links.new(sa.outputs[0], out.inputs[0])
    except Exception as e:
        print('compositeur :', e)
meta = A.rendre('da_' + STYLE + ('_sans' if POS_ARBRES else ''), K.objets(), k=5, dossier=OUTD)
# où tombent les pieds des arbres sur l'image (pour y poser ensuite les arbres du jeu)
if POS_ARBRES:
    R_, U_ = A._basis(bpy.context.scene.camera)
    PIEDS = [(n, round(meta[2] + Vector((x, y, 0)).dot(R_) * A.PX_UNIT * meta[4], 1), round(meta[3] - Vector((x, y, 0)).dot(U_) * A.PX_UNIT * meta[4], 1), h, r, so) for n, x, y, h, r, so in POS_ARBRES]
    import json as _j; _j.dump({'pieds': PIEDS, 'meta': meta[:5]}, open(os.path.join(OUTD, 'pieds.json'), 'w'))
if STYLE == 'illustre':
    try:
        sc.compositing_node_group = None
    except Exception: pass
bpy.ops.wm.save_mainfile()
result_meta = meta
