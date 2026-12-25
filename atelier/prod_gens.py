# prod_gens.py — habitants et voitures en masques (v192), police et camion-benne en couleurs, DA illustrée.
# Masques : rouge = haut / carrosserie, vert = bas / chromes, bleu = cheveux / vitres, rouge+vert = peau / phares,
# rouge+bleu = chapeau / feux, vert+bleu = sac ; noir = encre (yeux, chaussures, pneus). La valeur porte la lumière.
# Rendu à k = 24 sans anticrénelage ; gens_masques.py réduit à k = 6 (classe majoritaire, lumière moyenne).
# Tout regarde vers +x : vue 0 de face, vue 2 de dos.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
import ne_atelier as A, ne_kit as K, ne_illustre as I
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre_gens')
CL = dict(R=(1, 0, 0), V=(0, 1, 0), B=(0, 0, 1), P=(1, 1, 0), M=(1, 0, 1), C=(0, 1, 1), N=(0, 0, 0))
def msk(c, bas=0.27, haut=1.0):
    name = 'GMSK_%s_%d_%d' % (c, bas * 100, haut * 100); m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links; n = lambda t: nt.nodes.new(t)
    out = n('ShaderNodeOutputMaterial'); em = n('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0])
    if c == 'N': em.inputs[0].default_value = (0.02, 0.02, 0.02, 1); return m
    geo = n('ShaderNodeNewGeometry'); dv = n('ShaderNodeVectorMath'); dv.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dv.inputs[0]); dv.inputs[1].default_value = A.SUN_DIR
    tc = n('ShaderNodeTexCoord'); nz = n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    a = n('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 0.3; a.inputs[2].default_value = -0.15; L.new(nz.outputs['Fac'], a.inputs[0])
    s = n('ShaderNodeMath'); s.operation = 'ADD'; L.new(dv.outputs['Value'], s.inputs[0]); L.new(a.outputs[0], s.inputs[1])
    ao = n('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.18
    b = n('ShaderNodeMath'); b.operation = 'MULTIPLY_ADD'; b.inputs[1].default_value = 0.8; b.inputs[2].default_value = -0.8; L.new(ao.outputs['AO'], b.inputs[0])
    s2 = n('ShaderNodeMath'); s2.operation = 'ADD'; L.new(s.outputs[0], s2.inputs[0]); L.new(b.outputs[0], s2.inputs[1])
    mr = n('ShaderNodeMapRange'); mr.clamp = True; mr.inputs[1].default_value = -0.75; mr.inputs[2].default_value = 1.0
    mr.inputs[3].default_value = bas; mr.inputs[4].default_value = haut; L.new(s2.outputs[0], mr.inputs[0])
    cb = n('ShaderNodeCombineColor')
    for i, v in enumerate(CL[c]):
        if v: L.new(mr.outputs[0], cb.inputs[i])
    L.new(cb.outputs[0], em.inputs[0]); m.use_backface_culling = c == 'B'; return m

# ------------------------------------------------------------------ pièces
def ell(nom, x, y, z, rx, ry, rz, m, sub=3): return I.boule(nom, 1.0, x, y, z, m, sx=rx, sy=ry, sz=rz, sub=sub)
def boudin(nom, p0, p1, r0, r1, m):
    """Un membre : cône tronqué fermé par deux boules."""
    p0, p1 = Vector(p0), Vector(p1); bm = bmesh.new(); d = p1 - p0
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r0, radius2=r1, depth=d.length)
    bmesh.ops.translate(bm, vec=(0, 0, d.length / 2), verts=bm.verts)
    bmesh.ops.transform(bm, matrix=d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=p0, verts=bm.verts)
    K._obj(nom, bm, m, smooth=True)
    ell(nom + 'a', *p0, r0, r0, r0, m, 2); ell(nom + 'b', *p1, r1, r1, r1, m, 2)

def tete(z, v, bob=0.0, x=0.0):
    peau, chev, chap, enc = msk('P', 0.42), msk('B'), msk('M'), msk('N')
    r = 0.108; z += bob
    ell('Tete', x, 0, z, r * 0.96, r * 0.92, r * 1.05, peau)
    for s in (1, -1):
        ell('Or%d' % s, x - 0.005, s * r * 0.92, z - 0.012, 0.02, 0.014, 0.026, peau, 2)
        ell('Oeil%d' % s, x + r * 0.885, s * 0.04, z + 0.004, 0.012, 0.0125, 0.02, enc, 2)
    ell('Nez', x + r * 0.97, 0, z - 0.022, 0.016, 0.014, 0.013, peau, 2)
    jupe = 'j' in v
    # les cheveux : une calotte tirée en arrière, une mèche devant ; longs avec la jupe
    if 'c' in v: ell('Chev', x - 0.03, 0, z - 0.004, r * 0.98, r * 1.06, 0.056, chev)      # sous le chapeau : la nuque et les tempes
    else:
        ell('Chev', x - 0.022, 0, z + 0.03, r * 1.02, r * 1.06, r * 1.0, chev)
        ell('Meche', x + 0.05, 0.03, z + 0.083, 0.055, 0.07, 0.032, chev, 2)
    if jupe:
        ell('Long', x - 0.055, 0, z - 0.05, 0.062, 0.1, 0.105, chev)
        for s in (1, -1): ell('Pan%d' % s, x - 0.01, s * 0.092, z - 0.045, 0.04, 0.024, 0.085, chev, 2)
    if 'c' in v:
        I.cyl('Bord', 0.165, 0.022, x, 0, z + 0.052, chap, seg=28); I.cyl('Haut', 0.108, 0.075, x, 0, z + 0.06, chap, seg=24, r2=0.09)
        ell('Dessus', x, 0, z + 0.135, 0.09, 0.09, 0.022, chap, 2)

def buste(z, v, x=0.0):
    haut = msk('R'); ell('Torse', x, 0, z + 0.1, 0.076, 0.1, 0.14, haut)
    I.cyl('Cou', 0.034, 0.07, x, 0, z + 0.21, msk('P', 0.36), seg=14)
    if 'j' in v: I.cyl('Jupe', 0.135, 0.15, x, 0, z - 0.115, msk('V'), seg=26, r2=0.074)
def bras(z, s, ang, x=0.0, plie=0.25):
    e = Vector((x, s * 0.108, z)); a = math.radians(ang)
    c = e + Vector((math.sin(a) * 0.11, s * 0.016, -math.cos(a) * 0.11)); b = a + plie
    m = c + Vector((math.sin(b) * 0.095, 0, -math.cos(b) * 0.095))
    boudin('Bras%d' % s, e, c, 0.035, 0.03, msk('R')); boudin('Av%d' % s, c, m, 0.029, 0.024, msk('R')); ell('Main%d' % s, *(m + Vector((0.004, 0, -0.018))), 0.027, 0.022, 0.029, msk('P', 0.42), 2)
    return m
def jambe(hz, s, ang, plie, v, x=0.0):
    mat = msk('P', 0.42) if 'j' in v else msk('V'); a = math.radians(ang); r = 0.036 if 'j' in v else 0.046
    h = Vector((x, s * 0.05, hz)); g = h + Vector((math.sin(a) * 0.165, 0, -math.cos(a) * 0.165)); b = a - math.radians(plie)
    c = g + Vector((math.sin(b) * 0.15, 0, -math.cos(b) * 0.15))
    boudin('Cu%d' % s, h, g, r * 1.12, r * 0.95, mat); boudin('Mo%d' % s, g, c, r * 0.92, r * 0.72, mat)
    ell('Pied%d' % s, c.x + 0.024, c.y, max(0.024, c.z - 0.012), 0.062, 0.036, 0.027, msk('N'), 2)

VARS = ('h', 'hc', 'hj', 'hjc', 'hs', 'hjs')
PAS = [(28, 4, -26, 22), (3, 0, 14, 42), (-26, 22, 28, 4), (14, 42, 3, 0)]     # (cuisse, genou) gauche puis droite
def debout(v, fr):
    a, b, c, d = PAS[fr]; bob = 0.0 if fr % 2 == 0 else 0.012; hz = 0.335 + bob
    if 'j' in v: a *= 0.72; c *= 0.72
    jambe(hz, 1, a, b, v); jambe(hz, -1, c, d, v)
    if 'j' not in v: ell('Bassin', 0, 0, hz + 0.01, 0.064, 0.086, 0.055, msk('V'))
    buste(hz + 0.02, v); bras(hz + 0.195, 1, -a * 0.95); m = bras(hz + 0.195, -1, -c * 0.95)
    if 's' in v: sac(m)
    tete(hz + 0.35, v)
def sac(m):
    I.bloc('Sac', 0.12, 0.05, 0.1, m.x, m.y - 0.012, m.z - 0.165, msk('C'), bev=0.018)
    for k in (-1, 1): boudin('Anse%d' % k, (m.x + k * 0.035, m.y - 0.012, m.z - 0.07), (m.x + k * 0.006, m.y - 0.006, m.z - 0.02), 0.007, 0.007, msk('C'))
def assis(v):
    hz = 0.25; mat = msk('P', 0.42) if 'j' in v else msk('V'); r = 0.036 if 'j' in v else 0.046
    for s in (1, -1):
        g = (0.17, s * 0.055, hz + 0.005); boudin('Cu%d' % s, (0, s * 0.05, hz), g, r * 1.12, r, mat); boudin('Mo%d' % s, g, (0.19, s * 0.055, 0.05), r * 0.92, r * 0.74, mat)
        ell('Pied%d' % s, 0.215, s * 0.055, 0.026, 0.062, 0.036, 0.027, msk('N'), 2)
    if 'j' in v: ell('JupeA', 0.07, 0, hz + 0.03, 0.13, 0.105, 0.055, msk('V'))
    else: ell('Bassin', 0, 0, hz + 0.01, 0.064, 0.086, 0.055, msk('V'))
    vb = v.replace('j', ''); buste(hz + 0.02, vb); bras(hz + 0.195, 1, 22, plie=0.75); m = bras(hz + 0.195, -1, 22, plie=0.75)
    if 's' in v: I.bloc('Sac', 0.05, 0.12, 0.1, -0.01, -0.2, hz - 0.04, msk('C'), bev=0.018)
    tete(hz + 0.35, v)

# ------------------------------------------------------------------ voitures (l'avant vers +x)
def profil(nom, pts, larg, m, bev=0.03, effile=0.0, z0=0.0, y=0.0):
    """Profil (x, z) extrudé en largeur, arrondi ; effile : rétrécit les points au-dessus de z0."""
    bm = bmesh.new(); vs = [[bm.verts.new((x, s * larg / 2 * (1 - (effile if z > z0 + 1e-4 else 0)) + y, z)) for x, z in pts] for s in (-1, 1)]
    bm.faces.new(vs[0]); bm.faces.new(vs[1][::-1]); n = len(pts)
    for i in range(n): bm.faces.new((vs[0][i], vs[1][i], vs[1][(i + 1) % n], vs[0][(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); o = K._obj(nom, bm, m, smooth=True, bev=bev, seg=4)
    if bev: o.modifiers['Bevel'].harden_normals = True; o.modifiers['Bevel'].limit_method = 'ANGLE'; o.modifiers['Bevel'].angle_limit = 0.3
    return o
def vitre(nom, q, u0, u1, v0, v1, m, ep=0.007):
    """Une vitre posée sur le quadrilatère q (bas gauche, bas droite, haut droite, haut gauche)."""
    q = [Vector(p) for p in q]; P = lambda u, v: (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); c = sum(q, Vector()) / 4
    if n.dot(c - Vector((c.x * 0.2, 0, 0.2))) < 0: n = -n
    bm = bmesh.new(); vs = [bm.verts.new(P(u, v) + n * ep) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; f = bm.faces.new(vs); f.normal_update()
    if f.normal.dot(n) < 0: f.normal_flip()
    return K._obj(nom, bm, m)
AUTOS = {  # L, l, caisse (profil), habitacle : base (x arrière, x avant), haut (x arrière, x avant), z bas, z haut
    'citadine': dict(L=0.84, W=0.42, caisse=[(-0.42, 0.10), (-0.42, 0.25), (-0.39, 0.29), (0.2, 0.29), (0.38, 0.235), (0.42, 0.19), (0.42, 0.10)], cab=(-0.40, 0.24, -0.33, 0.06), z=(0.28, 0.46)),
    'berline': dict(L=1.0, W=0.42, caisse=[(-0.5, 0.10), (-0.5, 0.25), (-0.46, 0.285), (0.24, 0.285), (0.46, 0.235), (0.5, 0.19), (0.5, 0.10)], cab=(-0.36, 0.26, -0.22, 0.07), z=(0.275, 0.43)),
    'suv': dict(L=0.94, W=0.45, caisse=[(-0.47, 0.13), (-0.47, 0.31), (-0.44, 0.34), (0.24, 0.34), (0.43, 0.30), (0.47, 0.25), (0.47, 0.13)], cab=(-0.45, 0.26, -0.39, 0.10), z=(0.33, 0.51)),
    'utilitaire': dict(L=1.06, W=0.46, caisse=[(-0.53, 0.11), (-0.53, 0.56), (-0.50, 0.59), (0.14, 0.59), (0.36, 0.34), (0.51, 0.28), (0.53, 0.22), (0.53, 0.11)], cab=None, z=(0.33, 0.56)),
}
def auto(t, C):
    """C : les matières (caisse, chrome, vitre, phare, feu, encre)."""
    d = AUTOS[t]; L, W = d['L'], d['W']; R, V, G, F, U, N = C
    profil('Caisse', d['caisse'], W, R, bev=0.03)
    roue = 0.085 if t in ('suv', 'utilitaire') else 0.075
    for sx in (1, -1):
        for s in (1, -1):
            x = sx * L * 0.31
            I.cyl('Arche%d%d' % (sx, s), roue * 1.22, 0.012, x, s * W / 2 - (0.006), roue, N, seg=24, axis='Y')
            o = I.cyl('Pneu%d%d' % (sx, s), roue, 0.07, x, s * (W / 2 - 0.018) - 0.035, roue, N, seg=24, axis='Y')
            I.cyl('Jante%d%d' % (sx, s), roue * 0.58, 0.08, x, s * (W / 2 - 0.018) - 0.04, roue, V, seg=18, axis='Y')
    if d['cab']:
        a, b, c, e = d['cab']; z0, z1 = d['z']; w0, w1 = W * 0.45, W * 0.375
        profil('Cab', [(a, z0), (b, z0), (e, z1), (c, z1)], w0 * 2, R, bev=0.022, effile=1 - w1 / w0, z0=z0)
        coins = lambda x0, x1, s: [(x0, s * w0, z0), (x1, s * w0, z0), (e if x1 == b else c, s * w1, z1), (c, s * w1, z1)]
        vitre('PareB', [(b, -w0, z0), (b, w0, z0), (e, w1, z1), (e, -w1, z1)], 0.08, 0.92, 0.12, 0.9, G)
        vitre('LunAr', [(a, -w0, z0), (a, w0, z0), (c, w1, z1), (c, -w1, z1)], 0.1, 0.9, 0.18, 0.88, G)
        for s in (1, -1):
            q = [(a, s * w0, z0), (b, s * w0, z0), (e, s * w1, z1), (c, s * w1, z1)]
            vitre('VitAv%d' % s, q, 0.53, 0.93, 0.14, 0.86, G); vitre('VitAr%d' % s, q, 0.08, 0.48, 0.14, 0.86, G)
        if t == 'suv':
            for s in (1, -1): boudin('Barre%d' % s, (c + 0.04, s * w1 * 0.85, z1 + 0.018), (e - 0.03, s * w1 * 0.85, z1 + 0.018), 0.011, 0.011, V)
    else:
        w = W / 2
        vitre('PareB', [(0.36, -w, 0.34), (0.36, w, 0.34), (0.14, w, 0.59), (0.14, -w, 0.59)], 0.1, 0.9, 0.12, 0.84, G)
        for s in (1, -1): vitre('VitP%d' % s, [(0.02, s * w, 0.34), (0.32, s * w, 0.34), (0.16, s * w, 0.55), (0.02, s * w, 0.55)], 0.05, 0.95, 0.08, 0.95, G)
        for s in (1, -1): vitre('VitA%d' % s, [(-0.53, s * w * 0.12, 0.36), (-0.53, s * w * 0.82, 0.36), (-0.53, s * w * 0.82, 0.52), (-0.53, s * w * 0.12, 0.52)], 0, 1, 0, 1, G)
        for s in (1, -1): I.bloc('Port%d' % s, 0.006, 0.004, 0.36, -0.02, s * w, 0.16, N, bev=0)
    zf = 0.2 if t in ('citadine', 'berline') else 0.235
    for s in (1, -1):
        ell('Phare%d' % s, L / 2 - 0.012, s * W * 0.35, zf, 0.022, 0.045, 0.028, F, 2)
        I.bloc('Feu%d' % s, 0.02, 0.07, 0.05, -L / 2 + 0.002, s * W * 0.37, zf + 0.01, U, bev=0.008)
        ell('Retro%d' % s, L * 0.17, s * (W / 2 + 0.018), d['z'][0] + 0.045, 0.02, 0.024, 0.02, R, 2)
        I.bloc('Poign%d' % s, 0.05, 0.012, 0.012, -0.05, s * W / 2, d['z'][0] - 0.045, V, bev=0.004)
        if t != 'utilitaire': I.bloc('Joint%d' % s, 0.006, 0.004, 0.13, 0.0, s * W / 2, 0.14, N, bev=0)
    I.bloc('PareAv', 0.03, W * 0.94, 0.05, L / 2 - 0.002, 0, 0.09, V, bev=0.012); I.bloc('PareAr', 0.03, W * 0.94, 0.05, -L / 2 + 0.002, 0, 0.09, V, bev=0.012)
    I.bloc('Calandre', 0.012, W * 0.38, 0.03, L / 2 + 0.002, 0, zf - 0.05, N, bev=0.005); I.bloc('Plaque', 0.01, 0.1, 0.028, -L / 2 - 0.004, 0, zf - 0.02, V, bev=0.003)

def police():
    M = lambda n, h, **k: I.mat('pol_' + n, h, **k)
    bl = M('blanc', 'F4F6F8', rugo=0.35); C = (bl, M('gris', 'A8B0B8'), M('vitre', '4E7896', peint=False, rugo=0.12), M('phare', 'FFF2B8', peint=False), M('feu', 'E0483C', peint=False), M('noir', '2C3036'))
    auto('berline', C); b = M('bleu', '2F62B8', rugo=0.4); W = 0.42
    for s in (1, -1):
        I.bloc('Bande%d' % s, 0.86, 0.008, 0.06, -0.02, s * W / 2, 0.175, b, bev=0.003); I.bloc('Filet%d' % s, 0.86, 0.009, 0.012, -0.02, s * W / 2, 0.16, M('jaune', 'F4C84A'), bev=0)
    I.bloc('BandeC', 0.12, 0.2, 0.008, 0.36, 0, 0.268, b, ry=0.22, bev=0.003)
    I.bloc('Rampe', 0.07, 0.27, 0.02, -0.08, 0, 0.43, M('gris', 'A8B0B8'), bev=0.006)
    for s in (1, -1): I.bloc('Gyro%d' % s, 0.07, 0.11, 0.045, -0.08, s * 0.075, 0.445, M('gyro', '3E86F0', peint=False, rugo=0.2), bev=0.016)
    return {'police': [(-0.08, 0.075, 0.47), (-0.08, -0.075, 0.47)]}
def benne():
    M = lambda n, h, **k: I.mat('ben_' + n, h, **k)
    bl, ve, vf, gr, no, ja = M('blanc', 'F2F4F2', rugo=0.4), M('vert', '3F9A68'), M('vertF', '2F7E54'), M('gris', '9AA4AC'), M('noir', '2C3036'), M('jaune', 'F4C84A')
    vi, ph, fe, orr = M('vitre', '4E7896', peint=False, rugo=0.12), M('phare', 'FFF2B8', peint=False), M('feu', 'E0483C', peint=False), M('orange', 'F59A2E', peint=False)
    W = 0.54; I.bloc('Chassis', 1.42, W * 0.72, 0.07, -0.04, 0, 0.14, no, bev=0.01)
    # la cabine
    profil('Cab', [(0.42, 0.17), (0.42, 0.72), (0.66, 0.72), (0.76, 0.42), (0.76, 0.17)], W, bl, bev=0.035); w = W / 2
    vitre('PareB', [(0.76, -w, 0.42), (0.76, w, 0.42), (0.66, w, 0.72), (0.66, -w, 0.72)], 0.09, 0.91, 0.1, 0.86, vi)
    for s in (1, -1):
        vitre('VitP%d' % s, [(0.48, s * w, 0.42), (0.72, s * w, 0.42), (0.65, s * w, 0.68), (0.48, s * w, 0.68)], 0.05, 0.95, 0.05, 0.95, vi)
        I.bloc('Retro%d' % s, 0.03, 0.03, 0.11, 0.72, s * (w + 0.04), 0.46, no, bev=0.008); ell('Phare%d' % s, 0.755, s * W * 0.36, 0.25, 0.02, 0.05, 0.035, ph, 2)
        I.bloc('GyrS%d' % s, 0.05, 0.08, 0.025, 0.54, s * 0.17, 0.72, no, bev=0.005); ell('Gyr%d' % s, 0.54, s * 0.17, 0.765, 0.035, 0.035, 0.035, orr, 2)
    I.bloc('PareAv', 0.05, W, 0.08, 0.765, 0, 0.14, gr, bev=0.015); I.bloc('Cal', 0.012, W * 0.55, 0.07, 0.768, 0, 0.29, no, bev=0.006)
    # la benne verte, nervurée, la trémie grise derrière
    profil('Benne', [(-0.48, 0.22), (-0.48, 0.80), (0.33, 0.80), (0.38, 0.72), (0.38, 0.22)], W + 0.02, ve, bev=0.05)
    for k in range(5):
        for s in (1, -1): I.bloc('Nerv%d%d' % (k, s), 0.035, 0.02, 0.5, -0.40 + k * 0.175, s * (w + 0.012), 0.25, vf, bev=0.008)
    for s in (1, -1): I.bloc('Bd%d' % s, 0.8, 0.012, 0.035, -0.05, s * (w + 0.018), 0.24, ja, bev=0.004)
    profil('Tremie', [(-0.76, 0.24), (-0.80, 0.40), (-0.64, 0.80), (-0.47, 0.80), (-0.47, 0.20)], W + 0.03, gr, bev=0.03)
    I.bloc('Gueule', 0.03, W * 0.78, 0.18, -0.772, 0, 0.30, no, ry=-0.24, bev=0.01)
    for s in (1, -1): I.bloc('Feu%d' % s, 0.03, 0.06, 0.09, -0.70, s * W * 0.43, 0.56, fe, ry=0.38, bev=0.01)
    I.bloc('Marche', 0.1, W, 0.03, -0.78, 0, 0.15, no, bev=0.008)
    for x in (0.56, -0.18, -0.38):
        for s in (1, -1): I.cyl('Pneu%d%d' % (x * 100, s), 0.105, 0.09, x, s * (w - 0.03) - 0.045, 0.105, no, seg=24, axis='Y'); I.cyl('Jan%d%d' % (x * 100, s), 0.055, 0.1, x, s * (w - 0.03) - 0.05, 0.105, gr, seg=18, axis='Y')
    return {'benne': [(0.54, 0.17, 0.765), (0.54, -0.17, 0.765)]}

# ------------------------------------------------------------------ rendu
def sec(on):
    sc = bpy.context.scene; sc.render.filter_size = 0.01 if on else 1.5
    if on: sc.compositing_node_group = None
def vues(nom, k, vs=(0, 2)):
    out = {}
    for v in vs:
        K.ROOT.rotation_euler = (0, 0, math.pi if v else 0); bpy.context.view_layer.update()
        out['%s_%d' % (nom, v)] = A.rendre('%s_%d' % (nom, v), K.objets(), k=k, ombre=False, dossier=OUTD)
    return out
def etapes():
    L = []
    def hab(v):
        def e():
            I.scene(); random.seed(1); sec(True); r = {}
            for fr in range(4): K.debut('COL_hab'); debout(v, fr); r.update(vues('h_%s_%d' % (v, fr), 24))
            K.debut('COL_hab'); assis(v); r.update(vues('a_' + v, 24)); sec(False); return list(r)
        return e
    def aut(t):
        def e():
            I.scene(); sec(True); K.debut('COL_auto'); auto(t, (msk('R'), msk('V'), msk('B', 0.3), msk('P', 0.7), msk('M', 0.6), msk('N')))
            r = vues('v_' + t, 24); sec(False); return list(r)
        return e
    def coul(t, f):
        def e():
            I.scene(); K.debut('COL_auto'); g = f()[t]; I.filtre(True); r = vues('v_' + t, 9); I.filtre(False)
            Rv, U = A._basis(bpy.context.scene.camera); pts = {}
            for v in (0, 2):
                s = -1 if v else 1
                pts[v] = [[round(Vector((s * x, s * y, z)).dot(Rv) * A.PX_UNIT, 2), round(-Vector((s * x, s * y, z)).dot(U) * A.PX_UNIT, 2)] for x, y, z in g]
            open(os.path.join(OUTD, 'gyros_%s.txt' % t), 'w').write(str(pts)); return [list(r), pts]
        return e
    return [aut(t) for t in AUTOS] + [coul('police', police), coul('benne', benne)] + [hab(v) for v in VARS]
