# sprites_securite.py — la voiture de la police municipale (2 vues, comme le camion-benne) et la caméra
# de surveillance accrochée au mât d'un lampadaire (une surcouche posée sur le lampadaire), dans la DA du jeu
import bpy, os, sys, json, math
from mathutils import Vector
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
def M(nom, hexc, grain=0.06, **kw): return A.mat('NE_' + nom, hexc, grain, **kw)
blanc = M('CarrosserieBlanche', 'F2F4F5', 0.04); bleu = M('BandeauBleu', '2F5DA8', 0.04); jaune = M('BandeauJaune', 'F2C14A', 0.04)
vitre = M('VitrePolice', '6F8FA8', 0.03); noir = M('PneuPolice', '2E3236', 0.05); jante = M('JantePolice', 'B8C0C6', 0.03)
gyroB = M('GyroBleu', '3F7FE0', 0.02, emit='3F7FE0', estr=1.5); phare = M('PharePolice', 'FFF4C8', 0.02); feu = M('FeuArriere', 'D9473C', 0.03)
gris = M('ParechocGris', '6E7880', 0.04)
SOL = A.plan_ombre()
RZ0 = float(os.environ.get('NE_RZ0', '0'))

def basis():
    cam = bpy.context.scene.camera
    return A._basis(cam)

# ------------------------------------------------ la voiture de police (l'avant vers +y, comme le camion)
K.debut('COL_VoiturePolice')
L, W = 0.86, 0.36
K.box('Caisse', W, L, 0.16, 0, 0, 0.07, blanc, bev=0.03)
K.box('Habitacle', W * 0.9, L * 0.48, 0.13, 0, -0.04, 0.23, blanc, bev=0.03)
K.box('Vitres', W * 0.92, L * 0.44, 0.09, 0, -0.04, 0.245, vitre, bev=0.02)
K.box('Toit', W * 0.86, L * 0.4, 0.03, 0, -0.04, 0.35, blanc, bev=0.01)
K.box('BandeBleue', W + 0.006, L * 0.9, 0.045, 0, 0, 0.12, bleu)
K.box('BandeJaune', W + 0.008, L * 0.9, 0.014, 0, 0, 0.105, jaune)
K.box('Capot_bleu', W * 0.6, 0.12, 0.004, 0, L * 0.34, 0.232, bleu)
# la rampe de gyrophares sur le toit
K.box('Rampe', W * 0.7, 0.07, 0.035, 0, -0.02, 0.38, gris)
K.box('GyroG', 0.1, 0.065, 0.04, -0.09, -0.02, 0.405, gyroB, bev=0.01)
K.box('GyroD', 0.1, 0.065, 0.04, 0.09, -0.02, 0.405, gyroB, bev=0.01)
# phares, feux, pare-chocs
for sx in (-1, 1):
    K.box('Phare%d' % sx, 0.08, 0.01, 0.04, sx * 0.11, L / 2 + 0.003, 0.17, phare)
    K.box('Feu%d' % sx, 0.07, 0.01, 0.04, sx * 0.12, -L / 2 - 0.003, 0.17, feu)
K.box('ParechocAv', W * 0.95, 0.03, 0.05, 0, L / 2, 0.08, gris)
K.box('ParechocAr', W * 0.95, 0.03, 0.05, 0, -L / 2, 0.08, gris)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.cyl('Roue%d%d' % (sx, sy), 0.075, 0.06, sx * (W / 2 - 0.02), sy * L * 0.3, 0.075, noir, seg=14, axis='X')
        K.cyl('Jante%d%d' % (sx, sy), 0.04, 0.064, sx * (W / 2 - 0.02), sy * L * 0.3, 0.075, jante, seg=10, axis='X')
objs = K.objets()
A.nettoyer_encre(); A.encrer(objs, ep=0.008)
res = {}
R, U = basis()
gyros = {}
for nom, rz in (('v_police_0', RZ0), ('v_police_2', RZ0 + math.pi)):
    K.ROOT.rotation_euler = (0, 0, rz); bpy.context.view_layer.update()
    res[nom] = A.rendre(nom, K.objets(), k=6, sol=[SOL], ombre=True)
    # où tombent les deux gyrophares sur l'image, en unités du jeu (px / k) depuis l'ancre
    pts = []
    for g in ('GyroG', 'GyroD'):
        o = bpy.data.objects[g]; p = o.matrix_world @ Vector((0, 0, 0.04))
        pts.append([round(p.dot(R) * A.PX_UNIT, 2), round(-p.dot(U) * A.PX_UNIT, 2)])
    gyros[nom] = pts
K.ROOT.rotation_euler = (0, 0, 0)

# ------------------------------------------------ la caméra sur le mât d'un lampadaire (surcouche)
K.debut('COL_CameraLampe')
blancC = M('BoitierCamera', 'EEF0F0', 0.03); noirC = M('ObjectifCamera', '262A2E', 0.03); led = M('LedCamera', 'D9473C', 0.02, nuit='FF3B30')
Z = 1.22
dx, dy = 0.7071, -0.7071          # tournée vers la rue (vers nous)
K.cyl('Collier', 0.045, 0.06, 0, 0, Z - 0.03, noirC, seg=12)
K.box('Bras', 0.03, 0.03, 0.03, dx * 0.06, dy * 0.06, Z, noirC, rz=-math.pi / 4)
K.box('Bras2', 0.22, 0.035, 0.035, dx * 0.1, dy * 0.1, Z + 0.005, noirC, rz=-math.pi / 4)
K.box('Boitier', 0.3, 0.12, 0.12, dx * 0.26, dy * 0.26, Z - 0.09, blancC, bev=0.015, rz=-math.pi / 4)
K.box('Visiere', 0.33, 0.15, 0.015, dx * 0.27, dy * 0.27, Z + 0.035, blancC, rz=-math.pi / 4)
K.cyl('Objectif', 0.04, 0.045, dx * 0.42, dy * 0.42, Z - 0.05, noirC, seg=12)
K.sphere('Led', 0.018, dx * 0.36, dy * 0.36 + 0.05, Z + 0.0, led, sub=1)
objs = K.objets()
A.nettoyer_encre(); A.encrer(objs, ep=0.008)
res['deco_camera_p0_r0'] = A.rendre('deco_camera_p0_r0', objs, k=4, ombre=False)
res['deco_camera_p0_r0_n'] = A.rendre_nuit('deco_camera_p0_r0_n', objs, k=4, ombre=False)

bpy.ops.wm.save_mainfile()
json.dump({'res': res, 'gyros': gyros}, open(os.path.join(AT, 'sprites', 'securite_meta.json'), 'w'))
