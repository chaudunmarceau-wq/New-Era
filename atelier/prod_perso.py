# prod_perso.py — l'adjoint au maire et le chef de chantier dans la DA illustrée (bulle de dialogue)
# Cadrage : 1 unité = 10 px du viewBox SVG (0 0 140 212) ; x de 0 à 14, z = 21,2 - y. Rendu de face, 3 px par px du viewBox.
# Trois images : le corps de l'adjoint, le corps du chef (casque), le bras qui salue (pivot à l'épaule, 90/120 du viewBox).
import bpy, bmesh, math, os
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre_perso')
H = 21.2
def P(x, y): return (x / 10, 0, H - y / 10)   # viewBox -> Blender (x, z)

def m(nom, hexc, peint=True, rugo=0.6): return I.mat('P_' + nom, hexc, peint=peint, rugo=rugo)

def sph(nom, x, y, r, mat, sx=1, sy=1, sz=1, dy=0.0, sub=3):
    X, _, Z = P(x, y); return I.boule(nom, r / 10, X, dy, Z, mat, sx=sx, sy=sy, sz=sz, sub=sub)

def membre(nom, x0, y0, x1, y1, r, mat, dy=0.0):
    import prod_arbres as PA
    a = Vector(P(x0, y0)) + Vector((0, dy, 0)); b = Vector(P(x1, y1)) + Vector((0, dy, 0))
    PA.branche(nom, a, b, r / 10, r / 10, mat)
    I.boule(nom + 'a', r / 10, a.x, a.y, a.z, mat, sub=2); I.boule(nom + 'b', r / 10, b.x, b.y, b.z, mat, sub=2)

def tore(nom, x, y, R, r, mat, dy=-0.0):
    X, _, Z = P(x, y)
    bpy.ops.mesh.primitive_torus_add(major_radius=R / 10, minor_radius=r / 10, location=(X, dy, Z), rotation=(math.pi / 2, 0, 0), major_segments=32, minor_segments=8)
    o = bpy.context.active_object; o.data.materials.append(mat)
    for c in o.users_collection: c.objects.unlink(o)
    K.COL.objects.link(o); o.parent = K.ROOT
    return o

def corps(qui):
    peau, veste, vesteF, pant = m('peau', 'FCD3B0'), m('veste', '3A5584'), m('vesteF', '2F4770'), m('pant', '2D3D5C')
    blanc, rouge, bleu, chaus = m('blanc', 'FBF7EE', False), m('rouge', 'D9443A'), m('bleu', '2A4FA0'), m('chaus', '5A3A28')
    # jambes et chaussures
    for i, x in enumerate((62.2, 77.8)):
        membre('Jambe%d' % i, x, 162, x, 188, 6.2, pant)
        sph('Chaus%d' % i, x - 1, 194, 6.0, chaus, sx=1.7, sy=1.4, sz=1.0, dy=-0.25)
    # la veste ronde, la chemise, la cravate
    sph('Veste', 70, 140, 25, veste, sx=1.0, sy=0.8, sz=1.18)
    sph('Bas', 70, 160, 22, vesteF, sx=1.08, sy=0.78, sz=0.45)
    X, _, Z = P(70, 117)
    I.prisme('Col', [(-0.75, 0.4), (0.75, 0.4), (0, -1.2)], 0.2, 'Y', blanc, x=X, y=-1.95, z=Z)
    I.prisme('Cravate', [(-0.28, 0.25), (0.28, 0.25), (0.32, -1.3), (0, -1.75), (-0.32, -1.3)], 0.12, 'Y', rouge, x=X, y=-2.08, z=Z - 0.1)
    for i, y in enumerate((146, 156)): sph('Bouton%d' % i, 70, y, 2.2, m('or', 'E7C46A', False), dy=-2.0, sub=2)
    if qui == 'adjoint':   # l'écharpe tricolore, en travers
        CX, _, CZ = P(70, 140); d = Vector((-0.73, 0, 0.68)); nrm = Vector((0.68, 0, 0.73))
        for i, (c, off) in enumerate(((bleu, -0.5), (blanc, 0.0), (rouge, 0.5))):
            for t in range(-4, 4):
                p = Vector((CX, 0, CZ)) + d * (t + 0.5) * 0.8 + nrm * off
                dx, dz = p.x - CX, p.z - CZ
                y = -2.0 * math.sqrt(max(0.05, 1 - (dx / 2.5) ** 2 - (dz / 2.95) ** 2)) - 0.04
                o = I.bloc('Ech%d_%d' % (i, t), 0.52, 0.16, 0.86, p.x, y, p.z - 0.43, c, ry=-0.82, bev=0.04)
    # le bras qui tient les plans, et les plans
    membre('BrasG', 52, 122, 43, 146, 6.2, veste, dy=0.3)
    sph('MainG', 42, 150, 7.6, peau, dy=-0.6)
    X, _, Z = P(34, 150)
    pl = I.bloc('Plans', 3.0, 0.18, 3.8, X, -1.0, Z - 1.9, m('carton', 'B07A48'), ry=0.17, bev=0.06)
    I.bloc('Feuille', 2.3, 0.05, 2.9, X + 0.05, -1.12, Z - 1.5, blanc, ry=0.17, bev=0.02)
    for k in range(3): I.bloc('Ligne%d' % k, 1.5 - (k % 2) * 0.4, 0.04, 0.12, X - 0.05, -1.16, Z + 0.6 - k * 0.6, m('lig', '7FB2D6', False), ry=0.17, bev=0)
    # la tête
    sph('Tete', 70, 70, 38, peau, sy=0.92)
    for i, x in enumerate((56, 84)):
        sph('Oeil%d' % i, x, 75, 5.6, m('oeil', '2E2226', False, 0.2), sx=0.92, sy=0.5, sz=1.22, dy=-3.25)
        sph('Reflet%d' % i, x + 2, 72, 1.9, blanc, dy=-3.5, sub=2)
        sph('Joue%d' % i, x - 9 if i == 0 else x + 9, 87, 6.5, m('joue', 'F29A8E'), sx=1.1, sy=0.35, sz=0.62, dy=-3.0)
    sph('Bouche', 70, 90, 5.4, m('bouche', '8A3A30'), sx=1.6, sy=0.35, sz=0.42, dy=-3.3)
    sph('Langue', 70, 91.5, 3.2, m('langue', 'E7837A'), sx=1.5, sy=0.3, sz=0.4, dy=-3.42)
    sph('Nez', 70, 83, 2.6, peau, sy=0.8, dy=-3.6)
    for i, x in enumerate((55, 85)): membre('Sourcil%d' % i, x - 5, 63 + (1 if i else 0), x + 5, 62 - (0 if i else 1), 1.4, m('sourcil', '5A4A44' if qui == 'adjoint' else '5A3A24'), dy=-3.3)
    if qui == 'adjoint':   # cheveux poivre et sel, lunettes rondes
        sph('Cheveux', 70, 56, 39.5, m('cheveux', '8C8781'), sx=1.04, sy=0.98, sz=0.8, dy=0.3)
        for i, x in enumerate((56, 84)): tore('Lunette%d' % i, x, 75, 10.5, 1.2, m('monture', '2B2326', False), dy=-3.55)
        membre('Pont', 66.5, 74, 73.5, 74, 1.1, m('monture', '2B2326', False), dy=-3.7)
        sph('Oreille0', 32, 78, 6, peau, sy=0.6); sph('Oreille1', 108, 78, 6, peau, sy=0.6)
    else:   # le chef de chantier : cheveux bruns sous le casque jaune
        sph('Cheveux', 70, 60, 39.5, m('cheveuxB', '6B4428'), sx=1.04, sy=0.98, sz=0.8, dy=0.55)
        sph('Casque', 70, 52, 41, m('casque', 'FFC93C', rugo=0.35), sx=1.0, sy=0.98, sz=0.82, dy=0.1)
        X, _, Z = P(70, 60)
        I.cyl('Visiere', 4.6, 0.16, X, -0.2, Z - 0.1, m('casqueF', 'F2A900', rugo=0.35), seg=40)
        sph('Pastille', 91, 41, 5.2, m('bleu2', '2A8FC4', False), sy=0.3, dy=-3.6)
        sph('Oreille0', 32, 80, 6, peau, sy=0.6); sph('Oreille1', 108, 80, 6, peau, sy=0.6)

def bras():
    veste, peau = m('veste', '3A5584'), m('peau', 'FCD3B0')
    membre('BrasD', 91, 121, 113, 97, 6.2, veste, dy=-0.2)
    sph('MainD', 118, 88, 8.2, peau, dy=-0.4)

def filtre_perso():
    sc = bpy.context.scene
    tree = bpy.data.node_groups.get('NE_Perso')
    if not tree:
        tree = bpy.data.node_groups.new('NE_Perso', 'CompositorNodeTree')
        tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        N, L = tree.nodes, tree.links
        rl = N.new('CompositorNodeRLayers')
        ao = N.new('CompositorNodeAlphaOver'); ins = [i for i in ao.inputs if i.type == 'RGBA']
        ins[0].default_value = (0.55, 0.5, 0.5, 1); L.new(rl.outputs['Image'], ins[1])
        kw = N.new('CompositorNodeKuwahara')
        try: kw.variation = 'ANISOTROPIC'
        except Exception: pass
        for k, v in (('size', 4), ('uniformity', 4), ('sharpness', 0.6), ('eccentricity', 1.0)):
            try: setattr(kw, k, v)
            except Exception:
                try: kw.inputs[k.capitalize()].default_value = v
                except Exception: pass
        L.new(ao.outputs[0], kw.inputs[0])
        fl = N.new('CompositorNodeFilter')
        try: fl.filter_type = 'SHARPEN'
        except Exception: pass
        for i in fl.inputs:
            if i.type == 'VALUE': i.default_value = 0.5; break
        L.new(kw.outputs[0], [i for i in fl.inputs if i.type == 'RGBA'][0])
        sa = N.new('CompositorNodeSetAlpha')
        try: sa.mode = 'REPLACE_ALPHA'
        except Exception: pass
        L.new(fl.outputs[0], sa.inputs[0]); L.new(rl.outputs['Alpha'], sa.inputs[1])
        out = N.new('NodeGroupOutput'); L.new(sa.outputs[0], out.inputs[0])
    sc.compositing_node_group = tree

def rendre(nom, objs):
    sc = bpy.context.scene
    cam = bpy.data.objects.get('CAM_Perso')
    if not cam:
        cd = bpy.data.cameras.new('CAM_Perso'); cam = bpy.data.objects.new('CAM_Perso', cd); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = H; cam.data.clip_start = 0.1; cam.data.clip_end = 200
    cam.rotation_mode = 'XYZ'; cam.rotation_euler = (math.pi / 2, 0, 0); cam.location = (7.0, -60, H / 2)
    old = sc.camera; sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 420, 636
    keep = set(objs) | {cam, bpy.data.objects.get('LGT_Soleil')}
    hid = []
    for o in sc.objects:
        if o not in keep and not o.hide_render: o.hide_render = True; hid.append(o)
    os.makedirs(OUTD, exist_ok=True)
    sc.render.filepath = os.path.join(OUTD, nom + '.png')
    filtre_perso(); bpy.ops.render.render(write_still=True); sc.compositing_node_group = None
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
        for qui in ('adjoint', 'chef'):
            K.debut('COL_perso_' + qui); corps(qui); bpy.context.view_layer.update()
            out[qui] = rendre('perso_' + qui, K.objets())
        K.debut('COL_perso_bras'); bras(); bpy.context.view_layer.update()
        out['bras'] = rendre('perso_bras', K.objets())
        sun.rotation_quaternion = (-A.SUN_DIR).to_track_quat('-Z', 'Y')
        return out
    return [e]
