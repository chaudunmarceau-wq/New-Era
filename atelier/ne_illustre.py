# ne_illustre.py — la direction artistique « illustrée » (validée par Marceau le 13/12/2026, essai v6 de da_essais.py)
#
#   - une vraie lumière : soleil chaud aux ombres douces, ciel bleu qui éclaire les ombres (elles tirent vers le bleu-vert)
#   - des matières mates (Principled) avec une touche de peinture : taches douces, murs un peu patinés
#   - des volumes arrondis (biseaux généreux), des toits tuile par tuile
#   - pas de contour ; un filtre pictural léger (Kuwahara anisotrope, taille 3) puis un peu de netteté
#   - le feuillage : une masse d'un seul tenant (métaboules), cabossée, couverte de touches en amande,
#     peinte de la lumière vers l'ombre (vert-jaune → vert → vert sarcelle)
#
# Les images de jour passent par le filtre ; les images de nuit (fenêtres seules) non.
import bpy, bmesh, math, random, os, json, bisect
from mathutils import Vector, Euler, noise as NZ
import ne_atelier as A, ne_kit as K

REG = dict(soleil=2.4, angle=14, ciel=0.66, ciel_coul=(0.5, 0.74, 0.92, 1), kuwa=3, net=0.55, sat=1.0)

def scene():
    cam, sun = A.scene()
    sc = bpy.context.scene
    sun.data.energy = REG['soleil']; sun.data.angle = math.radians(REG['angle']); sun.data.color = (1, 0.93, 0.82)
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = REG['ciel_coul']; bg.inputs[1].default_value = REG['ciel']
    for k, v in (('use_raytracing', True), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True)):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    return cam, sun

# ------------------------------------------------------------------ le filtre pictural
def filtre(actif=True):
    sc = bpy.context.scene
    if not actif:
        try: sc.compositing_node_group = None
        except Exception: pass
        return
    tree = bpy.data.node_groups.get('NE_Illustre')
    if tree:
        sc.compositing_node_group = tree; return
    tree = bpy.data.node_groups.new('NE_Illustre', 'CompositorNodeTree')
    tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = tree.nodes, tree.links
    rl = N.new('CompositorNodeRLayers')
    ao = N.new('CompositorNodeAlphaOver'); ins = [i for i in ao.inputs if i.type == 'RGBA']
    ins[0].default_value = (0.42, 0.56, 0.3, 1); L.new(rl.outputs['Image'], ins[1])
    kw = N.new('CompositorNodeKuwahara')
    try: kw.variation = 'ANISOTROPIC'
    except Exception: pass
    for k, v in (('size', REG['kuwa']), ('uniformity', 4), ('sharpness', 0.6), ('eccentricity', 1.0)):
        try: setattr(kw, k, v)
        except Exception:
            try: kw.inputs[k.capitalize()].default_value = v
            except Exception: pass
    L.new(ao.outputs[0], kw.inputs[0]); last = kw.outputs[0]
    fl = N.new('CompositorNodeFilter')
    try: fl.filter_type = 'SHARPEN'
    except Exception: pass
    for i in fl.inputs:
        if i.type == 'VALUE': i.default_value = REG['net']; break
    L.new(last, [i for i in fl.inputs if i.type == 'RGBA'][0]); last = fl.outputs[0]
    sa = N.new('CompositorNodeSetAlpha')
    try: sa.mode = 'REPLACE_ALPHA'
    except Exception: pass
    L.new(last, sa.inputs[0]); L.new(rl.outputs['Alpha'], sa.inputs[1])
    out = N.new('NodeGroupOutput'); L.new(sa.outputs[0], out.inputs[0])
    sc.compositing_node_group = tree

# ------------------------------------------------------------------ matières
def _n(nt, t): return nt.nodes.new(t)
def mat(nom, hexc, nuit=None, peint=True, rugo=0.72, emit=None, patine=False):
    name = 'ILL_%s_%s' % (nom, hexc)
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = _n(nt, 'ShaderNodeOutputMaterial'); bs = _n(nt, 'ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    bs.inputs['Base Color'].default_value = (*A.srgb(hexc), 1); bs.inputs['Roughness'].default_value = rugo
    try: bs.inputs['Specular IOR Level'].default_value = 0.35
    except Exception: pass
    if emit:
        bs.inputs['Emission Color'].default_value = (*A.srgb(emit), 1); bs.inputs['Emission Strength'].default_value = 2.5
    if peint:
        tc = _n(nt, 'ShaderNodeTexCoord'); n0 = _n(nt, 'ShaderNodeTexNoise'); n0.inputs['Scale'].default_value = 5.0
        n0.inputs['Detail'].default_value = 4; n0.inputs['Distortion'].default_value = 1.6; L.new(tc.outputs['Object'], n0.inputs['Vector'])
        r0 = _n(nt, 'ShaderNodeMapRange'); r0.inputs[1].default_value = 0.3; r0.inputs[2].default_value = 0.7
        r0.inputs[3].default_value = 0.84 if patine else 0.9; r0.inputs[4].default_value = 1.06
        L.new(n0.outputs['Fac'], r0.inputs[0])
        hs = _n(nt, 'ShaderNodeHueSaturation'); hs.inputs['Color'].default_value = (*A.srgb(hexc), 1)
        L.new(r0.outputs[0], hs.inputs['Value']); L.new(hs.outputs[0], bs.inputs['Base Color'])
    m['ne_base'] = hexc; m['ne_nuit'] = nuit or ''; m.diffuse_color = (*A.srgb(hexc), 1)
    return m

# ------------------------------------------------------------------ volumes
def bloc(nom, sx, sy, sz, x, y, z, m, rx=0, ry=0, rz=0, bev=None, seg=4):
    """Boîte posée (x, y : centre ; z : bas), arrondie comme moulée."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector(((1 if v.co.x > 0 else -1) * sx / 2, (1 if v.co.y > 0 else -1) * sy / 2, sz if v.co.z > 0 else 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev is None: bev = min(0.1, max(min(sx, sy, sz) * 0.2, 0.01))
    o = K._obj(nom, bm, m, smooth=True, bev=bev, seg=seg)
    if o.modifiers.get('Bevel'):
        o.modifiers['Bevel'].harden_normals = True; o.modifiers['Bevel'].limit_method = 'NONE'
    o.location = (x, y, z); o.rotation_euler = Euler((rx, ry, rz)); return o

def cyl(nom, r, h, x, y, z, m, seg=16, r2=None, axis='Z'):
    return K.cyl(nom, r, h, x, y, z, m, seg=seg, r2=r2, axis=axis)
def boule(nom, r, x, y, z, m, sx=1, sy=1, sz=1, sub=2):
    return K.sphere(nom, r, x, y, z, m, sx=sx, sy=sy, sz=sz, sub=sub)
def prisme(nom, pts, ep, axe, m, x=0, y=0, z=0):
    return K.prisme(nom, pts, ep, axe, m, x=x, y=y, z=z)

def toit(nom, cx, cy, z0, larg, prof, h, mt, mt2, mpignon, faite='Y', debord=0.12, rangs=6, tuile=0.2):
    """Toit à deux pans, tuile par tuile (tons légèrement différents), faîtage, pignons pleins.
    faite='Y' : le faîtage court selon y (les pans descendent vers ±x)."""
    demi = larg / 2 + debord; pente = math.atan2(h, larg / 2); lp = math.hypot(demi, h * demi / (larg / 2)); L_ = prof + 2 * debord
    for s in (1, -1):
        for i in range(rangs):
            t = (i + 0.5) / rangs; d = demi * (1 - t)
            zz = z0 + h * (1 - d / (larg / 2)) - 0.02 + i * 0.004
            ep = lp / rangs * 1.18
            nt_ = max(2, int(L_ / tuile)); lt = L_ / nt_
            # les rangs impairs décalés d'une demi-tuile (pose à joints croisés)
            bords = [j * lt for j in range(nt_ + 1)] if i % 2 == 0 else [0.0] + [(j + 0.5) * lt for j in range(nt_)] + [L_]
            for j in range(len(bords) - 1):
                a_, b_ = bords[j], bords[j + 1]; lj = b_ - a_
                if lj < 0.02: continue
                mm = random.choice([mt, mt, mt2]); off = (a_ + b_) / 2 - L_ / 2
                jz = random.uniform(-0.006, 0.01); jr = random.uniform(-0.03, 0.03)
                if faite == 'Y': bloc('%s_r%d_%d_%d' % (nom, s, i, j), ep, lj * 0.93, 0.06, cx + s * d, cy + off, zz - 0.03 + jz, mm, ry=s * pente + jr, bev=0.018)
                else: bloc('%s_r%d_%d_%d' % (nom, s, i, j), lj * 0.93, ep, 0.06, cx + off, cy + s * d, zz - 0.03 + jz, mm, rx=-s * pente + jr, bev=0.018)
    if faite == 'Y':
        cyl(nom + '_faite', 0.065, L_, cx, cy - L_ / 2, z0 + h - 0.01, mt2, seg=10, axis='Y')
        prisme(nom + '_pignon', [(-larg / 2, 0), (larg / 2, 0), (0, h)], prof - 0.02, 'Y', mpignon, x=cx, y=cy, z=z0)
    else:
        cyl(nom + '_faite', 0.065, L_, cx - L_ / 2, cy, z0 + h - 0.01, mt2, seg=10, axis='X')
        prisme(nom + '_pignon', [(-larg / 2, 0), (larg / 2, 0), (0, h)], prof - 0.02, 'X', mpignon, x=cx, y=cy, z=z0)

FACES = {'+x': (1, 0), '-x': (-1, 0), '+y': (0, 1), '-y': (0, -1)}
def _surface(face, x, y):
    nx, ny = FACES[face]
    def p(dl, dn): return (x + nx * dn + (0 if nx else dl), y + ny * dn + (dl if nx else 0))
    def taille(sl, sn): return (sn if nx else sl, sl if nx else sn)
    return p, taille

def fenetre(nom, face, x, y, z, w, h, P, volets=True, jardiniere=False, croisillon=True):
    """Fenêtre complète posée sur la face d'un mur (x, y : point du mur) : encadrement, vitre, croisillons, appui,
    linteau, volets à lames, parfois une jardinière fleurie. P : la palette (cadre, vitre, volet, pierre, bois, fleurs)."""
    p, tl = _surface(face, x, y)
    def b(n, sl, sn, sz, dl, dn, zz, m, bev=0.008):
        cx, cy = p(dl, dn); sx, sy = tl(sl, sn); return bloc(nom + n, sx, sy, sz, cx, cy, zz, m, bev=bev, seg=2)
    b('_cadre', w + 0.07, 0.04, h + 0.07, 0, 0.005, z - 0.035, P['cadre'])
    b('_vitre', w, 0.04, h, 0, 0.018, z, P['vitre'], bev=0)
    if croisillon:
        b('_crV', 0.025, 0.05, h, 0, 0.022, z, P['cadre'], bev=0); b('_crH', w, 0.05, 0.025, 0, 0.022, z + h * 0.55, P['cadre'], bev=0)
    b('_appui', w + 0.13, 0.08, 0.035, 0, 0.04, z - 0.05, P['pierre'])
    if volets:
        for s in (1, -1):
            b('_volet%d' % s, w * 0.5, 0.035, h + 0.03, s * (w * 0.5 + w * 0.27), 0.015, z - 0.015, P['volet'])
            for k in range(3): b('_lame%d%d' % (s, k), w * 0.46, 0.045, 0.012, s * (w * 0.5 + w * 0.27), 0.02, z + h * (0.2 + 0.3 * k), P['volet_f'], bev=0)
    if jardiniere:
        b('_jard', w + 0.06, 0.1, 0.07, 0, 0.08, z - 0.13, P['bois'])
        for k in range(5):
            cx, cy = p(-w / 2 + (k + 0.5) * w / 5, 0.1)
            boule(nom + '_f%d' % k, 0.035, cx, cy, z - 0.05, random.choice(P['fleurs']), sub=2)

def porte(nom, face, x, y, z, w, h, P, auvent=True):
    p, tl = _surface(face, x, y)
    def b(n, sl, sn, sz, dl, dn, zz, m, bev=0.01, rx=0, ry=0):
        cx, cy = p(dl, dn); sx, sy = tl(sl, sn); return bloc(nom + n, sx, sy, sz, cx, cy, zz, m, bev=bev, seg=2, rx=rx, ry=ry)
    b('_cadre', w + 0.08, 0.04, h + 0.05, 0, 0.005, z, P['cadre'])
    b('_porte', w, 0.05, h, 0, 0.02, z, P['porte'])
    b('_poignee', 0.03, 0.04, 0.03, w * 0.32, 0.05, z + h * 0.48, P['metal'], bev=0)
    for k in range(2): b('_panneau%d' % k, w * 0.7, 0.055, h * 0.3, 0, 0.022, z + h * (0.12 + 0.45 * k), P['porte_f'], bev=0.006)
    b('_seuil', w + 0.24, 0.22, 0.07, 0, 0.11, 0.0, P['pierre'])
    if auvent:
        nx, ny = FACES[face]
        b('_auvent', w + 0.3, 0.3, 0.045, 0, 0.15, z + h + 0.1, P['toit'], rx=(0.32 if ny else 0) * (-ny), ry=(0.32 * nx if nx else 0))
        for s in (1, -1): b('_cons%d' % s, 0.035, 0.22, 0.035, s * (w / 2 + 0.1), 0.11, z + h + 0.04, P['bois'], bev=0)

def pot(nom, x, y, P, r=0.07):
    cyl(nom, r, r * 1.3, x, y, 0.0, P['pot'], seg=12, r2=r * 0.78)
    boule(nom + '_p', r * 1.15, x, y, r * 1.6, P['feuille'], sub=2)
    for k in range(3): boule(nom + '_f%d' % k, r * 0.35, x + random.uniform(-r, r) * 0.6, y + random.uniform(-r, r) * 0.6, r * 2.2, random.choice(P['fleurs']), sub=1)

# ------------------------------------------------------------------ le feuillage illustré
def _soleil_dir():
    sun = bpy.data.objects['LGT_Soleil']
    return (sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()

def mat_feuillage(tons, alpha=False):
    name = 'ILL_feuillage_%s%s' % ('_'.join(tons), '_a' if alpha else '')
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = _n(nt, 'ShaderNodeOutputMaterial'); bs = _n(nt, 'ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = 0.85
    geo = _n(nt, 'ShaderNodeNewGeometry'); dv = _n(nt, 'ShaderNodeVectorMath'); dv.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dv.inputs[0]); dv.inputs[1].default_value = _soleil_dir()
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
    if alpha:   # une touche en amande, au bord rongé
        sep = _n(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
        mx = _n(nt, 'ShaderNodeMath'); mx.operation = 'SUBTRACT'; mx.inputs[1].default_value = 0.5; L.new(sep.outputs[0], mx.inputs[0])
        my = _n(nt, 'ShaderNodeMath'); my.operation = 'SUBTRACT'; my.inputs[1].default_value = 0.5; L.new(sep.outputs[1], my.inputs[0])
        sy2 = _n(nt, 'ShaderNodeMath'); sy2.operation = 'MULTIPLY'; sy2.inputs[1].default_value = 2.6; L.new(my.outputs[0], sy2.inputs[0])
        ab = _n(nt, 'ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(mx.outputs[0], ab.inputs[0])
        pin = _n(nt, 'ShaderNodeMath'); pin.operation = 'MULTIPLY_ADD'; pin.inputs[1].default_value = 1.4
        L.new(ab.outputs[0], pin.inputs[0]); L.new(sy2.outputs[0], pin.inputs[2])
        cmb = _n(nt, 'ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(pin.outputs[0], cmb.inputs[1])
        ln = _n(nt, 'ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
        n2 = _n(nt, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5; L.new(tc.outputs['UV'], n2.inputs['Vector'])
        a2 = _n(nt, 'ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; a2.inputs[1].default_value = 0.15; L.new(n2.outputs['Fac'], a2.inputs[0]); L.new(ln.outputs['Value'], a2.inputs[2])
        lt = _n(nt, 'ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5; L.new(a2.outputs[0], lt.inputs[0])
        L.new(lt.outputs[0], bs.inputs['Alpha'])
        try: m.surface_render_method = 'DITHERED'
        except Exception: m.blend_method = 'CLIP'
    m['ne_base'] = tons[2]; m['ne_nuit'] = ''; m.diffuse_color = (*A.srgb(tons[2]), 1)
    return m

TONS_ARBRE = ['3E7A5C', '5C9A48', '8CC052', 'C8DE74']
TONS_BUIS = ['336E52', '4C8C42', '72AE4A', 'A6CC5E']
TONS_HAIE = ['2E6450', '43803F', '62A046', '94C258']

def houppier(nom, C, tons, n_touches, taille, ampl=0.1, fusion=1.35):
    """C : liste de touffes (x, y, z, rayon, aplatissement). Fondues en une masse cabossée, couverte de touches."""
    rmin = min(c[3] for c in C); res_ = max(0.012, min(0.06, rmin * 0.18))
    mb = bpy.data.metaballs.new(nom + '_mb'); mb.resolution = res_; mb.render_resolution = res_; mb.threshold = 0.6
    ob = bpy.data.objects.new(nom + '_mb', mb); bpy.context.scene.collection.objects.link(ob)
    for cx, cy, cz, rr, sz in C:
        el = mb.elements.new(); el.co = (cx, cy, cz); el.radius = rr * fusion; el.type = 'BALL'; el.stiffness = 2.0
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    if not bm.faces:
        for cx, cy, cz, rr, sz in C:
            r_ = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr)
            for v in r_['verts']: v.co = Vector((v.co.x + cx, v.co.y + cy, v.co.z * sz + cz))
    g0 = Vector((random.random() * 50, random.random() * 50, random.random() * 50))
    bm.normal_update()
    for v in bm.verts:
        d = NZ.noise(v.co * 2.4 + g0) * 0.7 + NZ.noise(v.co * 6.0 + g0) * 0.3
        v.co += v.normal * d * ampl
    bm.normal_update()
    faces = [(f.calc_center_median(), f.normal.copy(), f.calc_area()) for f in bm.faces]
    o = K._obj(nom + '_masse', bm, mat_feuillage(tons), smooth=True); o['ne_sans_encre'] = True
    tot = sum(a for _, _, a in faces); acc = []; t0 = 0
    for c, nrm, a in faces: t0 += a; acc.append(t0)
    bm2 = bmesh.new(); uvl = bm2.loops.layers.uv.verify()
    for i in range(n_touches):
        c, nrm, _ = faces[min(len(faces) - 1, bisect.bisect(acc, random.random() * tot))]
        p = c + nrm * random.uniform(-0.01, 0.05)
        bas = Vector((0, 0, -1)); dirc = (bas - nrm * bas.dot(nrm))
        if dirc.length < 0.05: dirc = nrm.cross(Vector((1, 0, 0)))
        dirc.normalize(); ang = random.uniform(-0.7, 0.7); perp = nrm.cross(dirc)
        e1 = (dirc * math.cos(ang) + perp * math.sin(ang)) * taille * random.uniform(0.8, 1.4)
        e2 = nrm.cross(e1).normalized() * e1.length * 0.55
        vs = [bm2.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = bm2.faces.new(vs); f.normal_update()
        if f.normal.dot(nrm) < 0: f.normal_flip()
        for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
    o2 = K._obj(nom + '_touches', bm2, mat_feuillage(tons, alpha=True)); o2['ne_sans_encre'] = True
    return o, o2

def buisson(nom, x, y, r=0.2, tons=TONS_BUIS, n=260):
    C = [(x, y, r * 0.6, r * 0.7, 0.85), (x + r * 0.35, y - r * 0.25, r * 0.5, r * 0.5, 0.85), (x - r * 0.3, y + r * 0.2, r * 0.5, r * 0.5, 0.85)]
    return houppier(nom, C, tons, n, r * 0.14, ampl=r * 0.12)

# ------------------------------------------------------------------ rendu
def rendre_vues(cle, n_vues=2, k=3, pal=0, dossier=None, ombre=False):
    """Jour (avec le filtre) + nuit (sans) pour chaque vue ; même nommage que ne_kit.rendre_vues."""
    out = {}
    A.nettoyer_encre()
    for r in range(n_vues):
        K.tourner(r)
        nm = '%s_p%d_r%d' % (cle, pal, r)
        filtre(True)
        out[nm] = A.rendre(nm, K.objets(), k=k, dossier=dossier, ombre=ombre)
        filtre(False)
        out[nm + '_n'] = A.rendre_nuit(nm + '_n', K.objets(), k=k, dossier=dossier, ombre=ombre)
    K.tourner(0)
    return out

# ------------------------------------------------------------------ arbres
def _hex(c): return '%02X%02X%02X' % tuple(int(max(0, min(1, v)) * 255) for v in c)
def _rgb(h): return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def tons_de(hexc):
    """Quatre tons (ombre sarcelle → lumière jaune) tirés d'une couleur."""
    c = _rgb(hexc); om = [0.17, 0.33, 0.32]; so = [0.95, 0.93, 0.6]
    mix = lambda a, b, t: [a[i] * (1 - t) + b[i] * t for i in range(3)]
    return [_hex(mix(c, om, 0.55)), _hex(mix(c, om, 0.22)), _hex(c), _hex(mix(c, so, 0.4))]

def arbre(nom, x, y, h=1.9, r=0.75, tons=TONS_ARBRE, tronc=None, sorte='feuillu'):
    g = random.random() * 100
    mt = tronc or mat('tronc', '75553A')
    if sorte == 'sapin':
        cyl(nom + '_t', 0.07, h * 0.3, x, y, 0.0, mt, seg=10, r2=0.05)
        C = [(x, y, h * (0.32 + t * 0.2), r * (1 - t * 0.28), 0.6) for t in (0, 1, 2)]
        houppier(nom, C, ['2E5E4E', '3E7448', '5A9446', '8CB45A'], int(900 * (r / 0.6) ** 2) + 120, r * 0.09, ampl=r * 0.1)
        return
    cyl(nom + '_t', 0.095 * r / 0.75, h * 0.42, x, y, 0.0, mt, seg=12, r2=0.065 * r / 0.75)
    cyl(nom + '_col', 0.15 * r / 0.75, 0.08, x, y, 0.0, mt, seg=12, r2=0.095 * r / 0.75)
    for i, a in enumerate((g, g + 2.6)):
        bloc(nom + '_br%d' % i, 0.08 * r / 0.75, 0.08 * r / 0.75, h * 0.28, x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, h * 0.38, mt,
             rx=math.sin(a) * -0.55, ry=math.cos(a) * 0.55, bev=0.02)
    hc = h * 0.62; C = []
    for etage, (n_, rr0, dz, ray) in enumerate(((4, 0.46, 0.0, 0.5), (4, 0.44, 0.55, 0.42), (2, 0.4, 1.0, 0.22))):
        for i in range(n_):
            a = g + i * 6.283 / n_ + etage * 0.6
            C.append((x + math.cos(a) * r * ray, y + math.sin(a) * r * ray, hc + dz * r + random.uniform(-0.06, 0.06) * r, r * rr0 * random.uniform(0.9, 1.1), 0.92))
    C.append((x, y, hc + 1.35 * r, r * 0.3, 0.95))
    houppier(nom, C, tons, int(3200 * (r / 0.85) ** 2) + 150, r * 0.075, ampl=r * 0.12)

# ------------------------------------------------------------------ convertir les anciens scripts de sprites
_ORIG = {}
def activer(dossier=None):
    """Après cet appel, un ancien script (ne_atelier / ne_kit) produit des sprites illustrés :
    matières, blocs arrondis, arbres et buissons en touches, rendu filtré, sortie dans le dossier illustré."""
    if _ORIG: return
    _ORIG.update(scene=A.scene, mat=A.mat, box=K.box, arbre=K.arbre, buisson=K.buisson, rv=K.rendre_vues, out=A.OUT, toit=K.toit2pans)
    A.OUT = dossier or os.path.join(os.path.dirname(A.OUT), 'illustre')
    def scene_():
        cam, sun = _ORIG['scene']()
        sc = bpy.context.scene
        sun.data.energy = REG['soleil']; sun.data.angle = math.radians(REG['angle']); sun.data.color = (1, 0.93, 0.82)
        bg = sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = REG['ciel_coul']; bg.inputs[1].default_value = REG['ciel']
        for k, v in (('use_raytracing', True), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True)):
            try: setattr(sc.eevee, k, v)
            except Exception: pass
        return cam, sun
    A.scene = scene_
    def mat_(name, hexc, grain=0.08, emit=None, estr=0.0, nuit=None):
        if emit: return mat(name, hexc, nuit=nuit, emit=emit, peint=False)
        return mat(name, hexc, nuit=nuit, peint=grain > 0.035 and not nuit, rugo=0.2 if nuit else 0.72, patine=grain >= 0.1)
    A.mat = mat_
    def box_(name, sx, sy, sz, x, y, z, m, bev=0.0, seg=2, rz=0.0, parent=None):
        b = max(bev, min(0.07, min(sx, sy, sz) * 0.22))
        o = bloc(name, sx, sy, sz, x, y, z, m, rz=rz, bev=b, seg=3)
        if parent: o.parent = parent
        return o
    K.box = box_
    def arbre_(name, x, y, h=1.2, r=0.38, m_feuille=None, m_tronc=None):
        b = m_feuille.get('ne_base') if m_feuille else None
        tons = TONS_ARBRE if not b else tons_de(b)
        return arbre(name, x, y, h=h * 1.15, r=r * 1.1, tons=tons, tronc=m_tronc)
    K.arbre = arbre_
    def buisson_(name, x, y, r, m):
        b = m.get('ne_base') if m else None
        return buisson(name, x, y, r=r * 1.05, tons=tons_de(b) if b else TONS_BUIS, n=int(380 * (r / 0.2) ** 2) + 60)
    K.buisson = buisson_
    def rv_(cle, n_vues=2, k=3, pal=0, dossier=None, ombre_sol=False):
        return rendre_vues(cle, n_vues=n_vues, k=k, pal=pal, dossier=dossier or A.OUT)
    K.rendre_vues = rv_
    def toit_(name, sx, sy, z, h, m, x=0, y=0, faite='Y', debord=0.12, ep=0.06, parent=None):
        b = m.get('ne_base') or 'C8643C'
        m2 = mat(name + '_2', _hex([v * 0.86 for v in _rgb(b)]))
        mp = mat('pignon', 'E6DAC4', patine=True)
        larg, prof = (sx, sy) if faite == 'Y' else (sy, sx)
        rangs = max(4, min(12, int(math.hypot(larg / 2, h) / 0.17)))
        toit(name, x, y, z, larg, prof, h, m, m2, mp, faite=faite, debord=debord, rangs=rangs, tuile=max(0.2, prof / 40))
    K.toit2pans = toit_

def desactiver():
    if not _ORIG: return
    A.scene, A.mat, K.box, K.arbre, K.buisson, K.rendre_vues, A.OUT, K.toit2pans = (_ORIG[k] for k in ('scene', 'mat', 'box', 'arbre', 'buisson', 'rv', 'out', 'toit'))
    _ORIG.clear()
