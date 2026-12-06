# cine.py — la cinématique de New Era : « le soir de l'élection » (24 s, 24 i/s, sans texte ni musique)
# On repart du village du menu (menu.py), puis on ajoute la fuite, la benne, la décharge, le soir.
import bpy, math, os, sys, random, runpy
from mathutils import Vector
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
runpy.run_path(os.path.join(AT, 'menu.py'), run_name='__main__')
import ne_atelier as A, ne_kit as K
sc = bpy.context.scene
FPS, DUREE = 24, 24
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FPS * DUREE
def F(s): return int(round(s * FPS)) + 1
def M(nom, hexc, grain=0.08, **kw): return A.mat('MN_' + nom, hexc, grain, **kw)
def fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try: return list(act.fcurves)
    except Exception: pass
    out = []
    for L in act.layers:
        for st in L.strips:
            try: out += list(st.channelbag(ad.action_slot).fcurves)
            except Exception: pass
    return out

# ------------------------------------------------------------------ la décharge, au bout de la grande rue
dech = bpy.data.collections.new('COL_Decharge'); sc.collection.children.link(dech)
K.COL = dech
terre = M('Terre', 'A08A68', 0.14); sac = [M('Sac%d' % i, h, 0.06) for i, h in enumerate(['3C4148', '5A6068', '2F7A4A', 'D8D2C2', '3E6FA8'])]
K.sphere('Decharge_tas', 6.0, 44, 2, -2.2, terre, sx=1.5, sy=1.1, sz=0.75, sub=3)
for i in range(70):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(0, 5.5)
    x, y = 44 + r * math.cos(a) * 1.4, 2 + r * math.sin(a) * 1.0
    z = max(0.2, 2.3 * (1 - (r / 6.0) ** 2) - 0.2)
    K.sphere('Decharge_sac%d' % i, random.uniform(0.35, 0.6), x, y, z, random.choice(sac), sz=0.8, sub=1)
for i in range(6): K.box('Decharge_cloture%d' % i, 0.12, 0.12, 1.2, 36.5, -4 + i * 2.2, 0, M('Piquet', '8A6A48', 0.08))
K.box('Decharge_grillage', 0.04, 11, 1.0, 36.5, 1.5, 0.15, M('Grillage', 'B8BFC4', 0.03))

# ------------------------------------------------------------------ la fuite : une plaque d'égout qui bouillonne, une flaque
fu = bpy.data.collections.new('COL_Fuite'); sc.collection.children.link(fu); K.COL = fu
eauF = M('EauFuite', '7CC6EA', 0.04)
FX, FY = -9.0, 6.6
K.cyl('Fuite_plaque', 0.45, 0.05, FX, FY, 0.07, M('Fonte', '4C5258', 0.06), seg=20)
flaque = K.cyl('Fuite_flaque', 1.0, 0.02, FX + 0.3, FY - 0.2, 0.075, eauF, seg=28)
jets = []
for i in range(7):
    j = K.sphere('Fuite_jet%d' % i, 0.16, FX + random.uniform(-0.2, 0.2), FY + random.uniform(-0.2, 0.2), 0.3, eauF, sz=1.6, sub=1)
    jets.append(j)
for f in range(1, F(DUREE) + 1, 3):
    for i, j in enumerate(jets):
        ph = (f / 9.0 + i * 0.37) % 1.0
        j.location.z = 0.15 + 1.1 * math.sin(ph * math.pi)
        j.scale = (0.6 + 0.4 * (1 - ph),) * 3
        j.keyframe_insert('location', frame=f); j.keyframe_insert('scale', frame=f)
for s, r in [(0, 0.3), (8, 1.0), (DUREE, 1.4)]:
    flaque.scale = (r, r, 1); flaque.keyframe_insert('scale', frame=F(s))

# ------------------------------------------------------------------ la benne à ordures (atelier.blend)
with bpy.data.libraries.load(os.path.join(AT, 'atelier.blend')) as (src, dst):
    dst.collections = ['COL_CamionPoubelle_V2']
cb = dst.collections[0]; sc.collection.children.link(cb)
benne = [o for o in cb.all_objects if o.parent is None][0]
benne.scale = (1.15, 1.15, 1.15)
benne.rotation_euler = (0, 0, 0)          # la benne roule vers +x, sur la voie sud de la grande rue
for s, x in [(0, -6), (8.0, 8), (13.5, 37)]:
    benne.location = (x, 5.3, 0.07); benne.keyframe_insert('location', frame=F(s))
for fc in fcurves(benne):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
A.encrer([o for o in list(dech.all_objects) + list(cb.all_objects) + [bpy.data.objects['Fuite_plaque']] if o.type == 'MESH'], ep=0.03)

# ------------------------------------------------------------------ le jour qui tombe : soleil, ciel, fenêtres
sun = bpy.data.objects['LGT_Soleil']
def soleil(f, dirv, e, col):
    sun.rotation_quaternion = (-Vector(dirv).normalized()).to_track_quat('-Z', 'Y'); sun.keyframe_insert('rotation_quaternion', frame=f)
    sun.data.energy = e; sun.data.keyframe_insert('energy', frame=f)
    sun.data.color = col; sun.data.keyframe_insert('color', frame=f)
soleil(F(0), (-0.8, -0.2, 0.45), 3.2, (1.0, 0.86, 0.7))       # matin doré
soleil(F(8), (-0.6, -0.35, 0.72), 4.0, (1.0, 0.95, 0.85))     # plein jour
soleil(F(13), (-0.6, -0.35, 0.72), 4.0, (1.0, 0.95, 0.85))
soleil(F(16), (0.85, -0.3, 0.25), 2.2, (1.0, 0.62, 0.42))     # coucher
soleil(F(19), (0.85, -0.3, 0.12), 0.9, (0.55, 0.6, 0.95))     # nuit bleue
nt = sc.world.node_tree; cr = [n for n in nt.nodes if n.type == 'VALTORGB'][0]
def ciel(f, bas, haut):
    e0, e1 = cr.color_ramp.elements[0], cr.color_ramp.elements[1]
    e0.color = (*A.srgb(bas), 1); e1.color = (*A.srgb(haut), 1)
    e0.keyframe_insert('color', frame=f); e1.keyframe_insert('color', frame=f)
ciel(F(0), 'F8D9B0', 'A9CBE8'); ciel(F(8), 'F6E9CF', 'A9D7F0'); ciel(F(13), 'F6E9CF', 'A9D7F0')
ciel(F(16), 'F6B98A', '7A8FC4'); ciel(F(19), '4A5A8A', '1E2A4E')
# fenêtres : la vitre peinte se mélange à une lumière chaude, le soir
vm = bpy.data.materials['MN_Vitre']; vt = vm.node_tree
em = [n for n in vt.nodes if n.type == 'EMISSION'][0]; gp = [n for n in vt.nodes if n.type == 'GROUP'][0]
mx = vt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
vt.links.new(gp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*A.srgb('FFC46A'), 1)
vt.links.new(mx.outputs[2], em.inputs[0])
for s, v in [(0, 0.0), (16, 0.0), (18.5, 1.0)]:
    mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert('default_value', frame=F(s))
for s, v in [(0, 1.0), (16, 1.0), (18.5, 2.2)]:
    em.inputs[1].default_value = v; em.inputs[1].keyframe_insert('default_value', frame=F(s))
# un réverbère de lumière sur la place, la nuit
pl = bpy.data.lights.new('LGT_Place', 'POINT'); pl.color = (1.0, 0.8, 0.5); pl.shadow_soft_size = 1.0
po = bpy.data.objects.new('LGT_Place', pl); po.location = (9, 10.5, 3.0); sc.collection.objects.link(po)
for s, e in [(0, 0), (16, 0), (19, 1800)]:
    pl.energy = e; pl.keyframe_insert('energy', frame=F(s))

# ------------------------------------------------------------------ les plans (une caméra par plan, marqueurs)
def camera(nom, cles, lens=32):
    cd = bpy.data.cameras.new(nom); cd.lens = lens; cd.sensor_width = 36
    c = bpy.data.objects.new(nom, cd); sc.collection.objects.link(c); c.rotation_mode = 'QUATERNION'
    for s, pos, vise in cles:
        c.location = pos; c.rotation_quaternion = (Vector(vise) - Vector(pos)).to_track_quat('-Z', 'Y')
        c.keyframe_insert('location', frame=F(s)); c.keyframe_insert('rotation_quaternion', frame=F(s))
    return c
plans = [
    # 1. au petit matin, on arrive au-dessus des champs vers le village
    (0, camera('CAM_1', [(0, (-30, 60, 30), (0, 10, 0)), (5, (-22, -20, 24), (2, 10, 0))], 30)),
    # 2. la fuite, dans la grande rue
    (5, camera('CAM_2', [(5, (-14, -2, 6), (FX, FY, 0.5)), (9, (-12, -1, 5), (FX, FY, 0.4))], 35)),
    # 3. la benne file vers la décharge
    (9, camera('CAM_3', [(9, (18, -10, 12), (24, 5, 0)), (13.5, (30, -12, 14), (42, 3, 1))], 32)),
    # 4. le soir tombe sur la mairie
    (13.5, camera('CAM_4', [(13.5, (-10, -18, 20), (9, 14, 2)), (19, (0, -8, 12), (9, 15, 3))], 32)),
    # 5. on s'approche de la fenêtre éclairée, puis fondu (côté jeu)
    (19, camera('CAM_5', [(19, (6, 4, 7), (9, 15, 4)), (DUREE, (8.2, 10.5, 5.2), (9, 15, 4.6))], 35)),
]
sc.timeline_markers.clear()
for s, c in plans:
    m = sc.timeline_markers.new('P%.1f' % s, frame=F(s)); m.camera = c
sc.camera = plans[0][1]
for c in [p[1] for p in plans]:
    for fc in fcurves(c):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'EASE_IN_OUT'

# ------------------------------------------------------------------ sortie vidéo
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 592, 100
sc.render.image_settings.file_format = 'FFMPEG'
try:
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'MEDIUM'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
    sc.render.ffmpeg.audio_codec = 'NONE'
except Exception as e: print('ffmpeg :', e)
sc.render.filepath = os.path.join(AT, 'rendus', 'cine', 'cine.mp4')
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
