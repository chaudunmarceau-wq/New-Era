# prod_vege.py — buissons, cailloux, fleurs, foin et touffes (masques R/G/B comme les arbres), DA illustrée
import bpy, bmesh, math, random, os
from mathutils import Vector, noise as NZ
import ne_atelier as A, ne_kit as K, ne_illustre as I
import prod_arbres as PA

OUTD = PA.OUTD

def buisson(v):
    r = 0.55 * random.uniform(0.9, 1.1)
    C = [(0, 0, r * 0.5, r * 0.62, 0.72)]
    for i in range(6):
        a = i * 1.047 + random.uniform(-0.35, 0.35); d = random.uniform(0.45, 0.7)
        C.append((math.cos(a) * r * d, math.sin(a) * r * d * 0.85, r * random.uniform(0.32, 0.55), r * random.uniform(0.32, 0.46), 0.75))
    o, o2 = I.houppier('B', C, ['000000'] * 4, int(1500 * (r / 0.55) ** 2), r * 0.1, ampl=r * 0.2, fusion=1.3)
    o.data.materials[0] = PA.mat_masque(0); o2.data.materials[0] = PA.mat_masque(0, True)
    if v == 3:
        for i in range(16):
            c = random.choice(C); u = random.uniform(-0.1, 1); a = random.uniform(0, 6.283); q = math.sqrt(max(0, 1 - u * u))
            I.boule('Fl%d' % i, 0.045, c[0] + math.cos(a) * q * c[3], c[1] + math.sin(a) * q * c[3], c[2] + u * c[3] * c[4], PA.mat_masque(2), sub=2)

def caillou(v):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    g = Vector((v * 3.1, v * 1.3, 0.7))
    s = (0.32, 0.24, 0.4)[v]
    for vt in bm.verts:
        n = vt.co.normalized(); d = 1 + 0.25 * NZ.noise(n * 1.6 + g)
        vt.co = Vector((n.x * s * 1.2 * d, n.y * s * d, max(-0.05, n.z * s * 0.7 * d)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K._obj('Caillou', bm, PA.mat_masque(1), smooth=False)
    for i in range(6):   # un peu de mousse
        a = random.uniform(0, 6.283)
        I.boule('Mousse%d' % i, s * 0.18, math.cos(a) * s * 0.5, math.sin(a) * s * 0.4, s * 0.55, PA.mat_masque(0), sz=0.4, sub=1)

def fleurs(v):
    for i in range(5):
        a = random.uniform(0, 6.283); r = random.uniform(0, 0.12)
        x, y = math.cos(a) * r, math.sin(a) * r; h = random.uniform(0.12, 0.22)
        I.cyl('Tige%d' % i, 0.008, h, x, y, 0, PA.mat_masque(0), seg=5)
        for k in range(3):
            b = random.uniform(0, 6.283)
            I.bloc('Fe%d%d' % (i, k), 0.08, 0.025, 0.006, x + math.cos(b) * 0.04, y + math.sin(b) * 0.04, h * 0.3, PA.mat_masque(0), rz=b, ry=0.6, bev=0)
        for p in range(5):
            b = p * 1.2566
            I.boule('P%d%d' % (i, p), 0.022, x + math.cos(b) * 0.025, y + math.sin(b) * 0.025, h, PA.mat_masque(2), sz=0.45, sub=1)

def foin(v):
    if v == 0:
        I.cyl('Ronde', 0.42, 0.75, -0.375, 0, 0.42, PA.mat_masque(1), seg=28, axis='X')
    else:
        I.cyl('Ronde', 0.42, 0.75, 0, -0.375, 0.42, PA.mat_masque(1), seg=28, axis='Y')

def touffe(v):
    bm = bmesh.new()
    n = 14 if v < 4 else 10
    for b in range(n):
        a = random.uniform(0, 6.283); h = random.uniform(0.18, 0.34); w = 0.012
        bx, by = math.cos(a) * random.uniform(0, 0.05), math.sin(a) * random.uniform(0, 0.05)
        lx, ly = math.cos(a) * h * 0.4, math.sin(a) * h * 0.4
        v1 = bm.verts.new((bx - w, by, 0)); v2 = bm.verts.new((bx + w, by, 0)); v3 = bm.verts.new((bx + lx, by + ly, h))
        bm.faces.new((v1, v2, v3))
    K._obj('Brins', bm, PA.mat_masque(0))
    if v >= 4:
        for k in range(3): I.boule('Fl%d' % k, 0.03, random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), random.uniform(0.2, 0.3), PA.mat_masque(2), sub=1)

TYPES = [('buisson', buisson, 4), ('caillou', caillou, 3), ('fleurs', fleurs, 4), ('foin', foin, 2), ('touffe', touffe, 6)]

def etapes():
    out = []
    for cle, f, n in TYPES:
        def e(cle=cle, f=f, n=n):
            I.scene(); res = {}
            for v in range(n):
                random.seed(20 + v); K.debut('COL_vege'); f(v); bpy.context.view_layer.update()
                PA.filtre_masque()
                res['%s_%d' % (cle, v)] = A.rendre('%s_%d' % (cle, v), K.objets(), k=6, ombre=False, dossier=OUTD)
                bpy.context.scene.compositing_node_group = None
            return res
        out.append(e)
    return out
