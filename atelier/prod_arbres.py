# prod_arbres.py — les arbres du jeu en masques (R = feuillage, G = bois, B = fleurs/fruits), dans la DA illustrée :
# masse de métaboules cabossée + touches en amande, éclairées par le soleil (la valeur du canal = la lumière).
# Le jeu les recolore (essence, saison) : Arbres.peindre. 10 silhouettes × 3 variantes, feuillues et nues (_nu).
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
import ne_atelier as A, ne_kit as K, ne_illustre as I

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre_arbres')

def _n(nt, t): return nt.nodes.new(t)
def mat_masque(canal, alpha=False, nom=None):
    name = 'MSK_%d%s' % (canal, '_a' if alpha else '')
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    out = _n(nt, 'ShaderNodeOutputMaterial'); em = _n(nt, 'ShaderNodeEmission')
    geo = _n(nt, 'ShaderNodeNewGeometry'); dv = _n(nt, 'ShaderNodeVectorMath'); dv.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dv.inputs[0]); dv.inputs[1].default_value = A.SUN_DIR
    tc = _n(nt, 'ShaderNodeTexCoord'); nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = _n(nt, 'ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.6; ad.inputs[2].default_value = -0.3
    L.new(nz.outputs['Fac'], ad.inputs[0])
    sm = _n(nt, 'ShaderNodeMath'); sm.operation = 'ADD'; L.new(dv.outputs['Value'], sm.inputs[0]); L.new(ad.outputs[0], sm.inputs[1])
    # un peu d'occlusion : le cœur et le dessous plus sombres
    ao = _n(nt, 'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.6
    am = _n(nt, 'ShaderNodeMath'); am.operation = 'MULTIPLY_ADD'; am.inputs[1].default_value = 0.55; am.inputs[2].default_value = -0.5
    L.new(ao.outputs['AO'], am.inputs[0])
    sm2 = _n(nt, 'ShaderNodeMath'); sm2.operation = 'ADD'; L.new(sm.outputs[0], sm2.inputs[0]); L.new(am.outputs[0], sm2.inputs[1])
    mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = -0.8; mr.inputs[2].default_value = 0.95
    mr.inputs[3].default_value = 0.18; mr.inputs[4].default_value = 1.0; mr.clamp = True
    L.new(sm2.outputs[0], mr.inputs[0])
    cb = _n(nt, 'ShaderNodeCombineColor')
    L.new(mr.outputs[0], cb.inputs[canal])
    L.new(cb.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.0
    if alpha:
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
        tr = _n(nt, 'ShaderNodeBsdfTransparent'); mix = _n(nt, 'ShaderNodeMixShader')
        L.new(lt.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
        try: m.surface_render_method = 'DITHERED'
        except Exception: m.blend_method = 'CLIP'
    else:
        L.new(em.outputs[0], out.inputs[0])
    m['ne_base'] = 'FF0000'; m['ne_nuit'] = ''
    return m

def filtre_masque():
    sc = bpy.context.scene
    tree = bpy.data.node_groups.get('NE_Masque')
    if not tree:
        tree = bpy.data.node_groups.new('NE_Masque', 'CompositorNodeTree')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        N, L = tree.nodes, tree.links
        rl = N.new('CompositorNodeRLayers')
        ao = N.new('CompositorNodeAlphaOver'); ins = [i for i in ao.inputs if i.type == 'RGBA']
        ins[0].default_value = (0, 0, 0, 1); L.new(rl.outputs['Image'], ins[1])
        kw = N.new('CompositorNodeKuwahara')
        try: kw.variation = 'ANISOTROPIC'
        except Exception: pass
        for k, v in (('size', 3), ('uniformity', 4), ('sharpness', 0.6), ('eccentricity', 1.0)):
            try: setattr(kw, k, v)
            except Exception:
                try: kw.inputs[k.capitalize()].default_value = v
                except Exception: pass
        L.new(ao.outputs[0], kw.inputs[0])
        sa = N.new('CompositorNodeSetAlpha')
        try: sa.mode = 'REPLACE_ALPHA'
        except Exception: pass
        L.new(kw.outputs[0], sa.inputs[0]); L.new(rl.outputs['Alpha'], sa.inputs[1])
        out = N.new('NodeGroupOutput'); L.new(sa.outputs[0], out.inputs[0])
    sc.compositing_node_group = tree

# ------------------------------------------------------------------ branches
def branche(nom, p0, p1, r0, r1, m):
    bm = bmesh.new(); d = (p1 - p0); L = d.length
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r0, radius2=r1, depth=L)
    bmesh.ops.translate(bm, vec=(0, 0, L / 2), verts=bm.verts)
    q = d.normalized().to_track_quat('Z', 'Y')
    bmesh.ops.transform(bm, matrix=q.to_matrix().to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=p0, verts=bm.verts)
    return K._obj(nom, bm, m, smooth=True)

def ramure(nom, p, d, L, r, prof, m, fins, etal=0.55, nmin=2):
    if r < 0.006: r = 0.006
    """Branches récursives ; fins reçoit les bouts (pour y accrocher le feuillage ou des brindilles)."""
    p1 = p + d * L
    branche(nom, p, p1, r, r * 0.72, m)
    if prof == 0:
        fins.append(p1); return
    n = random.randint(nmin, 3)
    for i in range(n):
        a = random.uniform(0, 6.283)
        perp = d.cross(Vector((math.cos(a), math.sin(a), 0.3))).normalized()
        d2 = (d * random.uniform(0.6, 0.9) + perp * etal * random.uniform(0.7, 1.3)).normalized()
        if d2.z < 0.05: d2.z = 0.05; d2.normalize()
        ramure('%s%d' % (nom, i), p1, d2, L * random.uniform(0.66, 0.82), r * 0.72, prof - 1, m, fins, etal, nmin)

# ------------------------------------------------------------------ les silhouettes
# (hauteur du tronc nu, liste de touffes relative : (x, y, z, r, sz) en unités de r), r, h
def touffes(forme, r, h, g):
    rnd = random.uniform; C = []
    def anneau(n, ray, z, rr, sz=0.92, dz=0.06):
        for i in range(n):
            a = g + i * 6.283 / n + rnd(-0.25, 0.25)
            C.append((math.cos(a) * r * ray, math.sin(a) * r * ray, z + rnd(-dz, dz) * r, r * rr * rnd(0.88, 1.12), sz))
    if forme == 'round':
        hc = h * 0.5; anneau(4, 0.5, hc, 0.46); anneau(4, 0.42, hc + 0.55 * r, 0.44); anneau(2, 0.22, hc + 1.0 * r, 0.4); C.append((0, 0, hc + 1.3 * r, r * 0.3, 0.95))
    elif forme == 'dome':
        hc = h * 0.45; anneau(6, 0.62, hc, 0.42, 0.8); anneau(4, 0.35, hc + 0.45 * r, 0.46, 0.85); C.append((0, 0, hc + 0.8 * r, r * 0.42, 0.8))
    elif forme == 'wide':
        hc = h * 0.45; anneau(7, 0.75, hc, 0.4, 0.75); anneau(5, 0.4, hc + 0.4 * r, 0.44, 0.8); C.append((0, 0, hc + 0.72 * r, r * 0.42, 0.8))
    elif forme == 'narrow':
        hc = h * 0.42
        for k in range(4): anneau(3, 0.3, hc + k * 0.55 * r, 0.42 - k * 0.04, 1.0)
        C.append((0, 0, hc + 2.3 * r, r * 0.25, 1.1))
    elif forme == 'column':
        hc = h * 0.22
        for k in range(6): anneau(2, 0.1, hc + k * 0.55 * r, 0.5 - abs(k - 2.5) * 0.04, 1.25, 0.02)
        C.append((0, 0, hc + 3.3 * r, r * 0.28, 1.3))
    elif forme == 'airy':
        hc = h * 0.55
        for (x, y, z, rr) in ((0.35, -0.1, 0.0, 0.5), (-0.4, 0.2, 0.25, 0.42), (0.05, 0.35, 0.7, 0.38), (0.25, -0.3, 0.8, 0.32)):
            C.append((x * r, y * r, hc + z * r, rr * r, 0.85))
    elif forme == 'umbrella':
        hc = h * 0.78; anneau(6, 0.62, hc, 0.36, 0.55, 0.03); anneau(3, 0.3, hc + 0.18 * r, 0.42, 0.55, 0.02)
    elif forme == 'vase':
        hc = h * 0.55; anneau(3, 0.3, hc, 0.36, 0.9); anneau(6, 0.7, hc + 0.5 * r, 0.42, 0.85); anneau(4, 0.4, hc + 0.9 * r, 0.44, 0.85)
    elif forme == 'weep':
        hc = h * 0.62; anneau(6, 0.6, hc, 0.42, 0.85); anneau(3, 0.3, hc + 0.5 * r, 0.46, 0.85)
    elif forme == 'bush':
        hc = r * 0.55; anneau(4, 0.45, hc, 0.48, 0.8); C.append((0, 0, hc + 0.3 * r, r * 0.5, 0.85))
    return C

FORMES = {  # forme : (r, h)
    'round': (1.25, 2.6), 'dome': (1.4, 2.2), 'wide': (1.65, 2.2), 'narrow': (0.85, 2.4), 'column': (0.62, 1.6),
    'airy': (1.15, 2.7), 'umbrella': (1.35, 3.0), 'vase': (1.4, 2.6), 'weep': (1.45, 2.5), 'bush': (0.95, 0.4),
}

def arbre(forme, v, nu=False):
    random.seed(hash((forme, v)) & 0xffff)
    g = random.uniform(0, 6.283)
    r, h = FORMES[forme]
    r *= random.uniform(0.92, 1.08); h *= random.uniform(0.92, 1.08)
    bois, feuille, feuilleA, fleur = mat_masque(1), mat_masque(0), mat_masque(0, True), mat_masque(2)
    C = touffes(forme, r, h, g)
    # le tronc et les branches maîtresses, jusque dans le feuillage
    if forme != 'bush':
        rt = 0.075 * r if forme not in ('column',) else 0.07
        hb = h * ((0.3 if nu else 0.35) if forme != 'umbrella' else 0.7)
        branche('Tronc', Vector((0, 0, 0)), Vector((0, 0, hb)), rt * 1.35, rt, bois)
        I.cyl('Collet', rt * 1.7, 0.12, 0, 0, 0, bois, seg=12, r2=rt * 1.2)
        fins = []
        if nu:
            et = {'wide': 0.9, 'dome': 0.8, 'umbrella': 1.1, 'vase': 0.75, 'weep': 0.85, 'column': 0.25, 'narrow': 0.35}.get(forme, 0.6)
            nb = 2 if forme in ('column', 'narrow') else 3
            for i in range(nb):
                a = g + i * 6.283 / nb
                d0 = Vector((math.cos(a) * et * 0.8, math.sin(a) * et * 0.8, 1.0)).normalized()
                ramure('Br%d' % i, Vector((0, 0, hb)), d0, h * 0.3, rt * 0.75, 3, bois, fins, nmin=2, etal=et)
            if forme == 'weep':
                for i, p in enumerate(fins[:40]):
                    branche('Pend%d' % i, p, p + Vector((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), -h * 0.35)), 0.012, 0.008, bois)
            return
        for i, c in enumerate(C[:6]):
            d = Vector((c[0], c[1], c[2] - hb))
            if d.length > 0.1: branche('Mait%d' % i, Vector((0, 0, hb * 0.9)), Vector((0, 0, hb * 0.9)) + d * 0.7, rt * 0.7, rt * 0.4, bois)
    elif nu:
        fins = []
        for i in range(5):
            a = g + i * 1.25
            ramure('Bb%d' % i, Vector((0, 0, 0.02)), Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.85)).normalized(), r * 0.45, 0.04, 2, bois, fins, etal=0.7)
        return
    n_t = int(3600 * (r / 1.25) ** 2 * (len(C) / 11) ** 0.5) + 200
    fus = {'column': 1.4, 'narrow': 1.3, 'bush': 1.3}.get(forme, 1.18)
    o, o2 = I.houppier('H', C, ['000000'] * 4, n_t, r * 0.08, ampl=r * 0.17, fusion=fus)
    o.data.materials[0] = feuille; o2.data.materials[0] = feuilleA
    if forme == 'weep':   # les rideaux de feuilles qui tombent
        bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
        for i in range(900):
            a = random.uniform(0, 6.283); rr = r * random.uniform(0.55, 0.95)
            x, y = math.cos(a) * rr, math.sin(a) * rr; z0 = h * 0.62 - random.uniform(0, h * 0.4)
            p = Vector((x, y, z0)); e1 = Vector((0, 0, -0.16)); e2 = Vector((-math.sin(a), math.cos(a), 0)) * 0.035
            vs = [bm.verts.new(p + e1 * sx + e2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs)
            for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
        o3 = K._obj('Rideau', bm, feuilleA)
    # quelques fleurs / fruits sur le pourtour
    for i in range(14):
        c = random.choice(C); u = random.uniform(-0.2, 1); a = random.uniform(0, 6.283); q = math.sqrt(max(0, 1 - u * u))
        I.boule('Fl%d' % i, r * 0.045, c[0] + math.cos(a) * q * c[3] * 0.9, c[1] + math.sin(a) * q * c[3] * 0.9, c[2] + u * c[3] * c[4] * 0.9, fleur, sub=2)

ANCIENS = None
def lancer_un(forme, v, nu):
    """Construit et rend un arbre ; renvoie la meta."""
    sc = bpy.context.scene
    K.debut('COL_arbre')
    arbre(forme, v, nu)
    bpy.context.view_layer.update()
    filtre_masque()
    nom = '%s_%d%s' % (forme, v, '_nu' if nu else '')
    meta = A.rendre(nom, K.objets(), k=4, ombre=False, dossier=OUTD)
    sc.compositing_node_group = None
    return meta

def etapes(formes=None):
    out = []
    for forme in (formes or list(FORMES)):
        for v in range(3):
            def e(forme=forme, v=v):
                I.scene()
                return [lancer_un(forme, v, False), lancer_un(forme, v, True)]
            out.append(e)
    return out
