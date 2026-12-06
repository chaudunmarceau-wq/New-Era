# menu.py — le décor du menu principal de New Era : un village au bord de l'eau, vu d'en haut,
# dans le style peint de l'atelier (ne_atelier + ne_kit).
import bpy, math, os, sys, random
from mathutils import Vector
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
random.seed(11)

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
sc = bpy.context.scene
K.debut('COL_Menu')

def M(nom, hexc, grain=0.08, **kw): return A.mat('MN_' + nom, hexc, grain, **kw)
herbe   = M('Herbe', '86C26A', 0.12); herbe2 = M('Herbe2', '74B45C', 0.12)
champJ  = M('ChampJ', 'E7C963', 0.12); champV = M('ChampV', '9FCB6B', 0.12); champB = M('ChampB', 'C9A86A', 0.12)
route   = M('Route', '8C949C', 0.06); trait = M('Trait', 'F4F1E6', 0.02); trottoir = M('Trottoir', 'D9D2C3', 0.06)
pave    = M('Pave', 'E2D3B4', 0.08); eau = M('Eau', '5FB4DE', 0.05); berge = M('Berge', 'C9B48A', 0.08)
fac     = [M('Fac%d' % i, h, 0.07) for i, h in enumerate(['F4E8CC', 'F7F1E3', 'EBD3A8', 'F2DDB8', 'E6E0D2', 'F5E3C0'])]
tuile   = [M('Tuile%d' % i, h, 0.09) for i, h in enumerate(['C9583A', 'D2693F', 'B84E36', 'D97A4A'])]
ardoise = M('Ardoise', '5B6474', 0.08)
vitreM  = M('Vitre', '9CC8DE', 0.03); cadreM = M('Cadre', 'F7F4EC', 0.03)
volets  = [M('Volet%d' % i, h, 0.05) for i, h in enumerate(['5E9AC4', '6FA86A', 'D9A441', 'B9573E', '8A9AA8'])]
pierre  = M('Pierre', 'DCCFB2', 0.09); pierreF = M('PierreF', 'C8B998', 0.09)
feuil   = [M('Feuil%d' % i, h, 0.12) for i, h in enumerate(['5FA84E', '4E9A45', '7DBE5A', '3F8A40'])]
tronc   = M('Tronc', '7A5034', 0.08); laiton = M('Laiton', 'D9A93E', 0.05)
bleuFR  = M('BleuFR', '2350A8', 0.04); blanc = M('Blanc', 'F7F4EC', 0.03); rougeFR = M('RougeFR', 'E1413E', 0.04)
cadran  = M('Cadran', 'FBF8EE', 0.02); noir = M('Noir', '3A3F46', 0.05)
voitures = [M('Voit%d' % i, h, 0.05) for i, h in enumerate(['E1513E', '3E7CC9', 'F2C14A', 'F7F4EC', '5DAA6A'])]
porte   = M('Porte', '7B4A2C', 0.07)

# ------------------------------------------------------------------ le sol
K.box('Sol', 120, 120, 0.1, 0, 30, -0.1, herbe)
# champs au loin, en lanières
for i in range(14):
    for j in range(5):
        x = -60 + i * 8.6 + random.uniform(-1, 1); y = 34 + j * 9 + random.uniform(-1, 1)
        if abs(x) < 16 and j < 1: continue
        K.box('Champ%d_%d' % (i, j), 8.2, 8.6, 0.04, x, y, 0, random.choice([champJ, champV, champB, herbe2]))
# collines tout au fond
for i, (x, r) in enumerate([(-40, 22), (-10, 26), (25, 24), (55, 22)]):
    K.sphere('Colline%d' % i, r, x, 90, -r * 0.55, random.choice([herbe2, champV]), sx=1.6, sy=0.6, sz=0.7, sub=3)

# ------------------------------------------------------------------ la rivière (en biais, de gauche à droite)
def ruban(nom, pts, larg, z, m):
    import bmesh
    bm = bmesh.new(); L = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); n = Vector((-t.y, t.x, 0))
        L.append((bm.verts.new((x + n.x * larg / 2, y + n.y * larg / 2, z)), bm.verts.new((x - n.x * larg / 2, y - n.y * larg / 2, z))))
    for i in range(len(L) - 1): bm.faces.new((L[i][0], L[i][1], L[i + 1][1], L[i + 1][0]))
    return K._obj(nom, bm, m)
riv = [(x, -7 + 0.08 * (x + 4) + 1.5 * math.sin((x + 4) * 0.15)) for x in [-50 + i * 2.0 for i in range(51)]]
ruban('Berges', riv, 7.2, 0.01, berge)
ruban('Riviere', riv, 5.6, 0.03, eau)

# ------------------------------------------------------------------ les routes
def rue(nom, x, y, lx, ly, pointilles=True):
    K.box(nom + '_trott', lx + (1.0 if lx < ly else 0), ly + (1.0 if ly < lx else 0), 0.05, x, y, 0, trottoir)
    K.box(nom, lx, ly, 0.06, x, y, 0.01, route)
    if pointilles:
        n = int(max(lx, ly) / 1.6)
        for i in range(n):
            t = -max(lx, ly) / 2 + (i + 0.5) * max(lx, ly) / n
            if lx > ly: K.box(nom + '_t%d' % i, 0.7, 0.1, 0.01, x + t, y, 0.07, trait)
            else: K.box(nom + '_t%d' % i, 0.1, 0.7, 0.01, x, y + t, 0.07, trait)
rue('GrandRue', 4, 6, 70, 2.4)             # la grande rue, est-ouest
rue('RueNord', 9, 18, 2.2, 22)             # vers le nord
rue('RueSud', -4, -3, 2.0, 14, False)     # vers le pont
K.box('Pont', 3.0, 9.0, 0.5, -4.2, -6.8, 0.0, pierre, bev=0.08)
K.box('PontParapetG', 0.25, 9.0, 0.45, -5.6, -6.8, 0.5, pierreF, bev=0.04)
K.box('PontParapetD', 0.25, 9.0, 0.45, -2.8, -6.8, 0.5, pierreF, bev=0.04)
# la place de la mairie
K.box('Place', 11, 7, 0.07, 9, 10.5, 0.0, pave, bev=0.05)

# ------------------------------------------------------------------ les maisons
def maison(nom, x, y, w, d, h, rz=0.0, etages=1):
    e = bpy.data.objects.new(nom, None); K.COL.objects.link(e); e.parent = K.ROOT
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rz)
    f = random.choice(fac); t = random.choice(tuile + tuile + [ardoise]); v = random.choice(volets)
    K.box(nom + '_murs', w, d, h, 0, 0, 0, f, bev=0.03, parent=e)
    K.toit2pans(nom + '_toit', w, d, h, min(w, d) * 0.42, t, faite='X' if w > d else 'Y', debord=0.14, parent=e)
    if random.random() < 0.5: K.box(nom + '_chem', 0.3, 0.3, 0.8, w * 0.25, 0, h + 0.2, pierreF, parent=e)
    n = max(2, int(w / 1.1))
    for k in range(etages):
        z = 0.55 + k * 1.15
        K.rangee(nom + '_f%d' % k, '-y', (-w / 2, -d / 2), (w / 2, -d / 2), n, z, 0.42, 0.55, vitreM, cadreM, parent=e)
        for i in range(n):
            tx = -w / 2 + (i + 0.5) * w / n
            for s in (-1, 1): K.box(nom + '_v%d_%d_%d' % (k, i, s), 0.16, 0.03, 0.55, tx + s * 0.3, -d / 2 - 0.02, z, v, parent=e)
    K.box(nom + '_porte', 0.45, 0.04, 0.85, w * 0.3 if n > 2 else 0, -d / 2 - 0.02, 0.0, porte, parent=e)
    return e
lots = []
# le long de la grande rue (côté sud y≈3, côté nord y≈9)
for i, x in enumerate([-26, -21.5, -17, -12.5, -8.5, 14.5, 19, 23.5, 28, 32.5]):
    lots.append(('MS%d' % i, x, 2.2, random.uniform(3.2, 4.0), random.uniform(2.6, 3.0), random.uniform(1.6, 2.6), 0.0))
for i, x in enumerate([-25, -20.5, -16, -11.5, -7, -2.5, 20, 24.5, 29, 33.5]):
    lots.append(('MN%d' % i, x, 9.6, random.uniform(3.2, 4.0), random.uniform(2.6, 3.0), random.uniform(1.6, 2.6), math.pi))
# le long de la rue du nord
for i, y in enumerate([20, 24, 28]):
    lots.append(('RE%d' % i, 13.0, y, 3.4, 2.8, 2.2, -math.pi / 2))
    lots.append(('RO%d' % i, 5.0, y, 3.4, 2.8, 2.2, math.pi / 2))
# un deuxième rang, plus loin
for i in range(16):
    x = -34 + i * 4.6 + random.uniform(-0.6, 0.6)
    if 2 < x < 16: continue
    lots.append(('MF%d' % i, x, random.uniform(15, 18), random.uniform(3, 3.8), random.uniform(2.6, 3), random.uniform(1.6, 2.2), random.choice([0, math.pi])))
# au sud de la rivière, quelques fermes
for i, (x, y) in enumerate([(-24, -14), (-15, -16), (8, -10), (16, -8), (24, -6)]):
    lots.append(('SF%d' % i, x, y, 4.2, 3.0, 2.0, random.uniform(-0.3, 0.3)))
haie = M('Haie', '4E9145', 0.12)
for nom, x, y, w, d, h, rz in lots:
    maison(nom, x, y, w, d, h, rz, etages=2 if h > 2.2 else 1)
    if nom.startswith(('MS', 'MN', 'MF')):
        sgn = 1 if abs(rz) < 0.1 else -1
        K.box(nom + '_haie', w + 1.0, 0.35, 0.45, x, y + sgn * (d / 2 + 2.0), 0, haie, bev=0.12)
        for s2 in (-1, 1): K.box(nom + '_haieC%d' % s2, 0.35, 2.0, 0.45, x + s2 * (w / 2 + 0.5), y + sgn * (d / 2 + 1.0), 0, haie, bev=0.12)

# ------------------------------------------------------------------ la mairie, sur sa place
e = bpy.data.objects.new('Mairie', None); K.COL.objects.link(e); e.parent = K.ROOT; e.location = (9, 15.2, 0)
K.box('Mairie_socle', 9.0, 4.2, 0.4, 0, 0, 0, pierreF, bev=0.04, parent=e)
K.box('Mairie_corps', 8.6, 3.8, 3.4, 0, 0, 0.4, pierre, bev=0.04, parent=e)
K.box('Mairie_avant', 2.8, 0.5, 4.2, 0, -2.1, 0.4, pierre, bev=0.04, parent=e)
K.toit2pans('Mairie_toit', 8.6, 3.8, 3.8, 1.5, ardoise, faite='X', debord=0.2, parent=e)
K.prisme('Mairie_fronton', [(-1.6, 0), (1.6, 0), (0, 1.1)], 0.5, 'Y', pierreF, x=0, y=-2.1, z=4.6, parent=e)
K.cyl('Mairie_horloge', 0.45, 0.08, 0, -2.4, 5.0, cadran, seg=32, axis='Y', parent=e)
K.box('Mairie_aiguille', 0.05, 0.02, 0.35, 0, -2.46, 5.0, noir, parent=e)
for k in range(2):
    K.rangee('Mairie_f%d' % k, '-y', (-4.2, -1.9), (-1.6, -1.9), 2, 1.0 + k * 1.5, 0.6, 0.95, vitreM, cadreM, parent=e)
    K.rangee('Mairie_g%d' % k, '-y', (1.6, -1.9), (4.2, -1.9), 2, 1.0 + k * 1.5, 0.6, 0.95, vitreM, cadreM, parent=e)
K.box('Mairie_porte', 1.0, 0.04, 1.6, 0, -2.36, 0.4, porte, parent=e)
K.box('Mairie_balcon', 1.8, 0.4, 0.1, 0, -2.5, 2.5, pierreF, parent=e)
for k in range(3): K.box('Mairie_marche%d' % k, 2.4 - k * 0.3, 0.4, 0.13, 0, -2.6 - (2 - k) * 0.35, k * 0.13, pierreF, parent=e)
K.cyl('Mairie_hampe', 0.04, 2.0, 0, -2.0, 5.6, laiton, seg=8, parent=e)
for j, c in enumerate([bleuFR, blanc, rougeFR]): K.box('Mairie_drap%d' % j, 0.4, 0.03, 0.8, 0.22 + j * 0.4, -2.0, 6.7, c, parent=e)

# ------------------------------------------------------------------ l'église, au fond
e = bpy.data.objects.new('Eglise', None); K.COL.objects.link(e); e.parent = K.ROOT; e.location = (-6, 24, 0)
K.box('Eglise_nef', 4.0, 9.0, 4.0, 0, 0, 0, pierre, bev=0.05, parent=e)
K.toit2pans('Eglise_toit', 4.0, 9.0, 4.0, 2.2, ardoise, faite='Y', debord=0.2, parent=e)
K.box('Eglise_tour', 2.4, 2.4, 7.5, 0, -5.4, 0, pierre, bev=0.05, parent=e)
K.cyl('Eglise_fleche', 1.75, 4.5, 0, -5.4, 7.5, ardoise, seg=4, r2=0.0, parent=e)
K.cyl('Eglise_rosace', 0.5, 0.06, 0, -6.62, 4.6, cadreM, seg=24, axis='Y', parent=e)
K.box('Eglise_porte', 0.9, 0.05, 1.6, 0, -6.62, 0, porte, parent=e)

# ------------------------------------------------------------------ arbres, haies, voitures
def arbre(nom, x, y, s=1.0):
    K.cyl(nom + '_t', 0.12 * s, 1.1 * s, x, y, 0, tronc, seg=8)
    m = random.choice(feuil)
    K.sphere(nom + '_a', 0.95 * s, x, y, 1.6 * s, m, sz=1.05, sub=2)
    K.sphere(nom + '_b', 0.65 * s, x + 0.45 * s, y - 0.3 * s, 1.35 * s, m, sub=2)
pos = []
for i in range(140): pos.append((random.uniform(-45, 45), random.uniform(-20, 34)))
for i, (x, y) in enumerate(riv[::2]): pos.append((x + random.uniform(-0.5, 0.5), y + 4.3)); pos.append((x + random.uniform(-0.5, 0.5), y - 4.4))
for i in range(6): pos.append((4.2 + i * 1.8, 7.7))
def libre(x, y):
    for nom, lx, ly, w, d, h, rz in lots:
        if abs(x - lx) < w / 2 + 1.0 and abs(y - ly) < d / 2 + 1.0: return False
    if abs(y - 6) < 1.6: return False
    if abs(x - 9) < 6 and 7 < y < 18: return False
    if abs(x + 6) < 3 and 18 < y < 30: return False
    if abs(x - 9) < 1.5 and y > 7: return False
    for (rx, ry) in riv:
        if (x - rx) ** 2 + (y - ry) ** 2 < 3.4 ** 2: return False
    return True
for i, (x, y) in enumerate(pos):
    if libre(x, y): arbre('Arbre%d' % i, x, y, random.uniform(0.8, 1.25))
for i, (x, c) in enumerate([(-14, 0), (-1, 1), (17, 2), (27, 3)]):
    y = 5.4 if i % 2 else 6.6
    K.box('Voit%d' % i, 1.7, 0.8, 0.45, x, y, 0.12, voitures[c], bev=0.12)
    K.box('Voit%d_toit' % i, 0.9, 0.7, 0.35, x - 0.1, y, 0.55, voitures[c], bev=0.1)
    K.box('Voit%d_vitre' % i, 0.92, 0.72, 0.18, x - 0.1, y, 0.62, vitreM)
    for dx in (-0.55, 0.55):
        for dy in (-0.4, 0.4): K.cyl('Voit%d_r%.1f%.1f' % (i, dx, dy), 0.17, 0.12, x + dx, y + dy - 0.06 * (1 if dy > 0 else -1), 0.0, noir, axis='Y', seg=12)

# ------------------------------------------------------------------ caméra, lumière, ciel
cam_d = bpy.data.cameras.new('CAM_Menu'); cam = bpy.data.objects.new('CAM_Menu', cam_d); K.COL.objects.link(cam)
cam_d.lens = 32; cam_d.sensor_width = 36
cam.location = (-16, -30, 26)
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector((0, 10, 0)) - cam.location).to_track_quat('-Z', 'Y')
sc.camera = cam
sun_d = bpy.data.lights.new('LGT_Soleil', 'SUN'); sun = bpy.data.objects.new('LGT_Soleil', sun_d); K.COL.objects.link(sun)
sun_d.energy = 4.0; sun_d.angle = math.radians(3); sun_d.color = (1.0, 0.95, 0.85)
sun.rotation_mode = 'QUATERNION'; sun.rotation_quaternion = (-Vector((-0.6, -0.35, 0.72)).normalized()).to_track_quat('-Z', 'Y')
sc.world = sc.world or bpy.data.worlds.new('World')
nt = sc.world.node_tree; bg = nt.nodes.get('Background')
for n in list(nt.nodes):
    if n.type not in ('BACKGROUND', 'OUTPUT_WORLD'): nt.nodes.remove(n)
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Window'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], cr.inputs[0])
cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[0].color = (*A.srgb('F6E9CF'), 1)
cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (*A.srgb('A9D7F0'), 1)
nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2160, 1000, 50
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
# brume légère vers le fond (couleur du ciel bas) — un brouillard de volume coûte cher : on teinte plutôt les collines
A.encrer([o for o in K.objets() if not o.name.startswith(('Sol', 'Champ', 'Colline', 'Riviere', 'Berges', 'GrandRue_t', 'RueNord_t'))], ep=0.03)
