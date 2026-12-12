# sprites_energie.py — la centrale géothermique (2×2) et la centrale nucléaire (3×3), dans la DA du jeu
import bpy, os, sys, json, random
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
T = A.T
random.seed(7)
def M(nom, hexc, grain=0.08, **kw): return A.mat('NE_' + nom, hexc, grain, **kw)
bord = M('BordSableE', 'E6CF9C', 0.06); sol = M('DalleBeton', 'C9C6BC', 0.08)
blanc = M('BlancUsineE', 'EEF0EE', 0.04); beton = M('BetonClair', 'D8D4CA', 0.07); betonF = M('BetonFonce', 'A9A59B', 0.08)
grisF = M('BardageGrisE', '8E9AA5', 0.06); bleu = M('BardageBleu', '4E7FA8', 0.05); vert = M('BardageVert', '5E9A6A', 0.05)
vitreN = M('VitreUsineE', '8FB8D0', 0.03, nuit='FFD37A'); cadre = M('CadreUsineE', 'E8ECEE', 0.03)
tuyau = M('TuyauInox', 'C7CDD2', 0.03); rouge = M('RougeBaliseE', 'D9473C', 0.04); jaune = M('JauneTuyau', 'F2C14A', 0.05)
noir = M('GrilleVentilo', '3A3F46', 0.05); herbe = M('HerbeSite', '8DBE5E', 0.14); grillage = M('GrillageE', 'B8BFC4', 0.03)
piquet = M('PiquetE', '8A6A48', 0.08)

# ---------------------------------------------------------------- la géothermie
K.debut('COL_Geothermie')
S = 2 * T
K.plaque(S, S, sol, bord=bord)
# la salle des machines (turbine à cycle binaire)
K.box('Salle', 1.9, 1.2, 0.9, -0.95, -0.9, 0.03, blanc, bev=0.02)
K.box('Salle_toit', 2.0, 1.3, 0.06, -0.95, -0.9, 0.93, grisF)
K.box('Salle_bande', 1.92, 1.22, 0.14, -0.95, -0.9, 0.62, vert)
K.rangee('SalleF', '+x', (0.0, -1.4), (0.0, -0.4), 3, 0.3, 0.22, 0.22, vitreN, cadre)
K.rangee('SalleF2', '-y', (-1.8, -1.5), (-0.2, -1.5), 4, 0.3, 0.22, 0.22, vitreN, cadre)
# les aérocondenseurs : une table de ventilateurs sur pieds
for i in range(2):
    for j in range(3):
        x = 0.55 + i * 0.68; y = -1.45 + j * 0.62
        K.box('Aero_%d%d' % (i, j), 0.64, 0.58, 0.16, x, y, 0.62, grisF, bev=0.02)
        K.cyl('Ventilo_%d%d' % (i, j), 0.22, 0.04, x, y, 0.78, noir, seg=16)
for x in (0.25, 1.85):
    for y in (-1.75, 0.15): K.box('Pied%.1f%.1f' % (x, y), 0.06, 0.06, 0.6, x, y, 0.03, grisF)
# les deux puits (forage et réinjection), les têtes de puits rouges
for k, (x, y) in enumerate([(-1.35, 1.2), (0.9, 1.35)]):
    K.box('Puits_dalle%d' % k, 0.55, 0.55, 0.05, x, y, 0.03, betonF)
    K.cyl('Puits_tete%d' % k, 0.12, 0.32, x, y, 0.08, rouge, seg=12)
    K.cyl('Puits_vanne%d' % k, 0.07, 0.3, x, y, 0.3, tuyau, seg=10, axis='X')
    K.cyl('Puits_volant%d' % k, 0.1, 0.03, x, y, 0.42, jaune, seg=12)
# les tuyaux qui relient les puits à la salle
K.box('TuyauA', 0.09, 2.0, 0.09, -1.35, 0.15, 0.22, tuyau)
K.box('TuyauB', 0.09, 1.25, 0.09, 0.9, 0.75, 0.22, tuyau)
K.box('TuyauC', 2.25, 0.09, 0.09, -0.22, 0.12, 0.22, jaune)
for x in (-1.6, -0.8, 0.0, 0.7):
    K.box('Support%.1f' % x, 0.05, 0.12, 0.2, x, 0.12, 0.03, grisF)
# un carré d'herbe, une clôture
K.box('Herbe', 0.8, 0.7, 0.03, -0.25, 1.4, 0.035, herbe)
for i in range(9): K.box('PiquetG%d' % i, 0.05, 0.05, 0.42, -2.15, -2.0 + i * 0.5, 0.03, piquet)
K.box('GrillageG', 0.02, 4.0, 0.36, -2.15, 0.0, 0.08, grillage)
resG = K.rendre_vues('centrale_geothermie', n_vues=2, k=3)

# ---------------------------------------------------------------- le nucléaire (petit réacteur)
K.debut('COL_Nucleaire')
S = 3 * T
K.plaque(S, S, sol, bord=bord)
# la tour de refroidissement : un hyperboloïde en trois anneaux
TX, TY = -1.55, 1.3
K.cyl('Tour_bas', 1.25, 1.4, TX, TY, 0.03, beton, seg=40, r2=0.88)
K.cyl('Tour_mil', 0.88, 1.1, TX, TY, 1.43, beton, seg=40, r2=0.82)
K.cyl('Tour_haut', 0.82, 0.6, TX, TY, 2.53, beton, seg=40, r2=0.92)
K.cyl('Tour_levre', 0.95, 0.08, TX, TY, 3.1, betonF, seg=40)
for i in range(16):
    import math
    a = i / 16 * 6.283
    K.box('Tour_pied%d' % i, 0.08, 0.08, 0.22, TX + 1.22 * math.cos(a), TY + 1.22 * math.sin(a), 0.03, betonF)
# le bâtiment réacteur : un cylindre et son dôme
RX, RY = 1.15, 1.05
K.cyl('Reacteur', 0.95, 1.5, RX, RY, 0.03, beton, seg=36)
K.sphere('Reacteur_dome', 0.95, RX, RY, 1.53, beton, sz=0.55, sub=3)
K.cyl('Reacteur_socle', 1.02, 0.12, RX, RY, 0.03, betonF, seg=36)
# la salle des turbines
K.box('Turbines', 1.8, 1.25, 1.0, 0.9, -1.35, 0.03, blanc, bev=0.02)
K.box('Turbines_toit', 1.9, 1.35, 0.06, 0.9, -1.35, 1.03, grisF)
K.box('Turbines_bande', 1.82, 1.27, 0.16, 0.9, -1.35, 0.72, bleu)
K.rangee('TurbF', '+x', (1.8, -1.85), (1.8, -0.85), 3, 0.32, 0.22, 0.24, vitreN, cadre)
K.rangee('TurbF2', '-y', (0.2, -1.98), (1.6, -1.98), 4, 0.32, 0.22, 0.24, vitreN, cadre)
# les bureaux, le poste électrique, la cheminée de ventilation
K.box('Bureaux', 1.1, 0.8, 0.55, -1.7, -1.65, 0.03, blanc, bev=0.02)
K.box('Bureaux_toit', 1.16, 0.86, 0.05, -1.7, -1.65, 0.58, grisF)
K.rangee('BurF', '-y', (-2.15, -2.05), (-1.25, -2.05), 3, 0.22, 0.2, 0.18, vitreN, cadre)
K.cyl('Cheminee', 0.12, 2.3, -0.05, 0.35, 0.03, blanc, seg=14)
K.cyl('Cheminee_bande', 0.13, 0.18, -0.05, 0.35, 2.0, rouge, seg=14)
for i in range(3):
    K.box('Transfo%d' % i, 0.3, 0.3, 0.35, -0.65 + i * 0.45, -0.35, 0.03, grisF, bev=0.02)
    K.cyl('Isolateur%d' % i, 0.04, 0.25, -0.65 + i * 0.45, -0.35, 0.38, rouge, seg=8)
# la clôture
for i in range(13): K.box('PiquetN%d' % i, 0.05, 0.05, 0.45, -3.3, -3.0 + i * 0.5, 0.03, piquet)
K.box('GrillageN', 0.02, 6.0, 0.38, -3.3, 0.0, 0.08, grillage)
resN = K.rendre_vues('centrale_nucleaire', n_vues=2, k=3)

bpy.ops.wm.save_mainfile()
res = dict(resG); res.update(resN)
json.dump(res, open(os.path.join(AT, 'sprites', 'energie_meta.json'), 'w'))
