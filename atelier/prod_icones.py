# prod_icones.py — les icônes des domaines de la gestion de la ville, peintes (DA illustrée), 192 × 192
import bpy, bmesh, math, os, random
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I
import prod_perso as PP

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre_icones')

def m(nom, h, rugo=0.5, peint=True): return I.mat('IC_' + nom, h, peint=peint, rugo=rugo)

def extru(nom, pts, ep, mat, bev=0.06):
    """Profil 2D (x, z) extrudé en épaisseur (y), arrondi."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, -ep / 2, z)) for x, z in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, ep, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K._obj(nom, bm, mat, smooth=False, bev=bev, seg=3)
    if o.modifiers.get('Bevel'): o.modifiers['Bevel'].limit_method = 'NONE'
    return o

def goutte():
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        if z > 0: f = 1 - z * 0.92; v.co.x *= f; v.co.y *= f; v.co.z = z * 1.7
    o = K._obj('Goutte', bm, m('eau', '4AA8E0', 0.15), smooth=True); o.location = (0, 0, -0.3)
    I.boule('Reflet', 0.22, -0.35, -0.75, 0.15, m('blanc', 'FFFFFF', 0.2, False), sx=0.6, sz=1.4, sub=2)

def recyclage():
    I.bloc('Bac', 1.3, 1.1, 1.5, 0, 0, -1.0, m('vert', '4FA05A'), bev=0.12)
    I.bloc('Couv', 1.45, 1.2, 0.22, 0, 0, 0.5, m('vertF', '3E8A4A'), bev=0.08)
    for k in range(3):
        a = k * 2.094 + 0.5
        o = extru('Fl%d' % k, [(-0.12, -0.3), (0.12, -0.3), (0.12, 0.15), (0.28, 0.15), (0, 0.45), (-0.28, 0.15), (-0.12, 0.15)], 0.08, m('blanc', 'FFFFFF', 0.3, False), bev=0.02)
        o.location = (math.cos(a) * 0.32, -0.6, -0.25 + math.sin(a) * 0.32); o.rotation_euler = (0, -(a + math.pi / 2) + math.pi, 0)

def eclair():
    extru('Eclair', [(0.2, 1.3), (-0.75, -0.1), (-0.05, -0.1), (-0.35, -1.3), (0.8, 0.25), (0.08, 0.25), (0.5, 1.3)], 0.45, m('jaune', 'F7C83A', 0.4), bev=0.08)

def nuage():
    for i, (x, z, r) in enumerate(((-0.6, -0.2, 0.55), (0.1, 0.2, 0.75), (0.75, -0.15, 0.55), (0.05, -0.35, 0.6))):
        I.boule('N%d' % i, r, x, 0, z, m('nuage', 'E4E8EE', 0.7), sy=0.7, sub=3)

def arbre():
    I.arbre('Arbre', 0, 0, h=2.6, r=0.95)
    for o in K.objets(): o.location.z -= 1.35

def sourire():
    I.boule('Tete', 1.15, 0, 0, 0, m('jaune', 'F7C83A', 0.4), sub=4)
    for x in (-0.38, 0.38): I.boule('Oeil%.1f' % x, 0.14, x, -1.05, 0.25, m('brun', '4A3220', 0.3, False), sz=1.4, sy=0.5, sub=2)
    import prod_arbres as PA
    pts = [Vector((math.sin(a) * 0.55, -1.02 - 0.05 * math.cos(a), -0.25 - math.cos(a) * 0.32)) for a in [(-1.1 + i * 0.275) for i in range(9)]]
    for i in range(8): PA.branche('Bou%d' % i, pts[i], pts[i + 1], 0.075, 0.075, m('brun', '4A3220', 0.3, False))
    for x in (-0.7, 0.7): I.boule('Joue%.1f' % x, 0.2, x, -0.9, -0.15, m('joue', 'F29A6E'), sy=0.3, sub=2)

def bouclier():
    pts = [(-1.0, 1.1), (1.0, 1.1), (1.0, 0.2), (0.6, -0.7), (0, -1.3), (-0.6, -0.7), (-1.0, 0.2)]
    extru('Ecu', pts, 0.35, m('bleu', '3A72B8', 0.4), bev=0.1)
    extru('Bande', [(-0.18, 1.1), (0.18, 1.1), (0.18, -1.2), (-0.18, -1.2)], 0.4, m('blanc', 'F4F1E8', 0.4), bev=0.03)
    extru('Bord', [(-1.08, 1.18), (1.08, 1.18), (1.08, 1.0), (-1.08, 1.0)], 0.42, m('or', 'E8B83A', 0.3), bev=0.03)

ICONES = [('eau', goutte), ('dechets', recyclage), ('elec', eclair), ('air', nuage), ('env', arbre), ('bonheur', sourire), ('securite', bouclier)]

def rendre(nom, objs):
    sc = bpy.context.scene
    cam = bpy.data.objects.get('CAM_Icone')
    if not cam:
        cd = bpy.data.cameras.new('CAM_Icone'); cam = bpy.data.objects.new('CAM_Icone', cd); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.2
    from mathutils import Euler
    eu = Euler((math.radians(80), 0, math.radians(-14)), 'XYZ')
    cam.rotation_mode = 'XYZ'; cam.rotation_euler = eu; cam.location = -(eu.to_matrix() @ Vector((0, 0, -1))) * 40
    old = sc.camera; sc.camera = cam
    sc.render.resolution_x = sc.render.resolution_y = 192
    keep = set(objs) | {cam, bpy.data.objects.get('LGT_Soleil')}
    hid = []
    for o in sc.objects:
        if o not in keep and not o.hide_render: o.hide_render = True; hid.append(o)
    os.makedirs(OUTD, exist_ok=True)
    sc.render.filepath = os.path.join(OUTD, nom + '.png')
    PP.filtre_perso(); bpy.ops.render.render(write_still=True); sc.compositing_node_group = None
    for o in hid: o.hide_render = False
    sc.camera = old
    return sc.render.filepath

def etapes():
    def e():
        I.scene()
        sun = bpy.data.objects['LGT_Soleil']; sun.rotation_mode = 'QUATERNION'
        sun.rotation_quaternion = (-Vector((-0.5, -0.75, 0.6)).normalized()).to_track_quat('-Z', 'Y')
        bg = bpy.context.scene.world.node_tree.nodes.get('Background'); bg.inputs[1].default_value = 0.42; sun.data.energy = 2.9
        out = {}
        for cle, f in ICONES:
            random.seed(4); K.debut('COL_icone_' + cle); f(); bpy.context.view_layer.update()
            out[cle] = rendre('ic_' + cle, K.objets())
        sun.rotation_quaternion = (-A.SUN_DIR).to_track_quat('-Z', 'Y')
        return out
    return [e]
