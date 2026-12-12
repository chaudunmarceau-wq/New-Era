# sprites_dechets.py — deux bâtiments de la gestion des déchets, dans la DA du jeu (caméra isométrique de l'atelier)
#   incinerateur      : l'usine d'incinération de la commune (emprise 2×2), avec sa haute cheminée
#   centre_compostage : le centre de compostage (emprise 2×2), un hangar ouvert et des andains
import bpy, math, os, sys, json
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
T = A.T
def M(nom, hexc, grain=0.08, **kw): return A.mat('NE_' + nom, hexc, grain, **kw)
dalle  = M('Dalle', 'C9C3B6', 0.06); bord = M('BordSable', 'E6CF9C', 0.06)
gris   = M('BardageGris', 'B9C4CC', 0.06); grisF = M('BardageGrisF', '8E9AA5', 0.06)
bleu   = M('BardageBleu', '5C8DB8', 0.06); blanc = M('BlancUsine', 'EEF0EE', 0.04)
toit   = M('ToitUsine', '7F8A93', 0.06); rouge = M('RougeBalise', 'D9473C', 0.04)
vitreN = M('VitreUsine', '8FB8D0', 0.03, nuit='FFD37A'); cadre = M('CadreUsine', 'E8ECEE', 0.03)
porteM = M('PorteQuai', '6F7880', 0.05); jaune = M('JauneEngin', 'F2C14A', 0.05); noir = M('PneuNoir', '33373C', 0.05)
herbe  = M('HerbeBord', '7FBF62', 0.10); feuil = M('FeuilArbre', '5FA84E', 0.12); tronc = M('TroncArbre', '7A5034', 0.08)
bois   = M('BoisHangar', 'B07A4A', 0.10); boisF = M('BoisHangarF', '8C5A34', 0.10); toleV = M('ToleVerte', '6E9A5A', 0.06)
compost = M('Compost', '6B4A30', 0.16); compostC = M('CompostClair', '8A6440', 0.16); vert = M('DechetsVerts', '7FAE4E', 0.14)
panneau = M('PanneauVert', '3E8A5A', 0.04)

# ------------------------------------------------------------------ l'incinérateur
K.debut('COL_Incinerateur')
S = 2 * T
K.plaque(S, S, dalle, bord=bord)
# le hall de réception (bardage gris, bande bleue) et la fosse
K.box('Hall', 2.9, 2.2, 1.55, -0.55, 0.55, 0.03, gris, bev=0.02)
K.box('Hall_bande', 2.92, 2.22, 0.18, -0.55, 0.55, 1.15, bleu)
K.toit2pans('Hall_toit', 2.9, 2.2, 1.58, 0.35, toit, faite='X', debord=0.06)
for i in range(3):
    K.box('Quai%d' % i, 0.04, 0.5, 0.7, 0.92, -0.05 + i * 0.6, 0.03, porteM)          # portes de quai, face +x
    K.box('QuaiCadre%d' % i, 0.03, 0.58, 0.76, 0.91, -0.05 + i * 0.6, 0.0, blanc)
# la chaudière (bloc haut, bleu) et la salle de commande vitrée
K.box('Chaudiere', 1.5, 1.6, 2.6, -0.9, -1.05, 0.03, bleu, bev=0.02)
K.box('Chaudiere_haut', 1.56, 1.66, 0.12, -0.9, -1.05, 2.63, grisF)
K.box('Commande', 1.3, 0.9, 0.9, 0.75, -1.35, 0.03, blanc, bev=0.02)
K.rangee('CommandeF', '+x', (1.4, -1.75), (1.4, -0.95), 3, 0.35, 0.22, 0.32, vitreN, cadre)
K.rangee('CommandeG', '-y', (0.15, -1.8), (1.35, -1.8), 3, 0.35, 0.22, 0.32, vitreN, cadre)
K.rangee('HallF', '-y', (-1.95, -0.55), (0.85, -0.55), 5, 1.2, 0.24, 0.16, vitreN, cadre, croisillon=False)
# le traitement des fumées : un caisson et une gaine vers la cheminée
K.box('Filtres', 0.9, 0.9, 1.6, 0.35, -0.2, 0.03, grisF, bev=0.02)
K.cyl('Gaine', 0.12, 1.3, -0.15, -0.2, 1.5, gris, seg=12, axis='X')
# la cheminée, haute, avec ses bandes rouges et blanches
CX, CY = 1.55, 0.95
K.cyl('Chem_socle', 0.42, 0.35, CX, CY, 0.03, grisF, seg=20)
K.cyl('Cheminee', 0.26, 5.2, CX, CY, 0.38, blanc, seg=20, r2=0.2)
for i, z in enumerate([4.55, 4.95, 5.3]):
    K.cyl('Chem_bande%d' % i, 0.235 - i * 0.008, 0.2, CX, CY, z, rouge if i != 1 else blanc, seg=20)
K.cyl('Chem_bord', 0.23, 0.08, CX, CY, 5.55, grisF, seg=20)
K.cyl('Passerelle', 0.32, 0.05, CX, CY, 3.3, grisF, seg=20)
K.cyl('Gaine2', 0.1, 1.2, 0.55, 0.95, 1.6, gris, seg=12, axis='X')
# un peu de vert en bordure
K.box('Talus', 0.35, 4.2, 0.12, -2.1, 0.1, 0.03, herbe, bev=0.04)
K.arbre('ArbreI1', -2.05, 1.7, h=1.1, r=0.32, m_feuille=feuil, m_tronc=tronc)
K.arbre('ArbreI2', -2.05, -1.6, h=1.0, r=0.28, m_feuille=feuil, m_tronc=tronc)
inc = K.rendre_vues('incinerateur', n_vues=2, k=3)

# ------------------------------------------------------------------ le centre de compostage
K.debut('COL_Compostage')
K.plaque(S, S, M('DalleBeton', 'CFC8B8', 0.07), bord=bord)
# le hangar ouvert : poteaux en bois, toit de tôle verte
HX, HY = -1.0, -0.6
for i in range(4):
    for j in (-1, 1):
        K.box('Poteau%d_%d' % (i, j), 0.12, 0.12, 1.25, HX - 0.9 + i * 0.6, HY + j * 0.85, 0.03, boisF)
K.toit2pans('Hangar_toit', 2.1, 2.0, 1.28, 0.42, toleV, x=HX, y=HY, faite='X', debord=0.12)
K.box('Hangar_fond', 2.0, 0.08, 1.2, HX, HY + 0.9, 0.03, bois, bev=0.01)
# sous le hangar : le compost mûr, en tas
K.sphere('Tas_mur1', 0.55, HX - 0.45, HY, 0.15, compost, sx=1.1, sy=1.2, sz=0.75)
K.sphere('Tas_mur2', 0.5, HX + 0.45, HY + 0.1, 0.15, compostC, sx=1.1, sy=1.2, sz=0.7)
# dehors : les andains qui fermentent, et les déchets verts qui arrivent
for i in range(3):
    K.prisme('Andain%d' % i, [(-0.27, 0), (0.27, 0), (0.17, 0.3), (0.06, 0.38), (-0.06, 0.38), (-0.17, 0.3)], 2.6, 'Y',
             compost if i % 2 else compostC, x=0.25 + i * 0.62, y=0.65, z=0.03, bev=0.05)
K.sphere('Verts1', 0.55, 1.45, -1.3, 0.1, vert, sx=1.2, sy=1.0, sz=0.8)
K.sphere('Verts2', 0.35, 0.95, -1.55, 0.08, vert, sx=1.0, sy=1.0, sz=0.8)
for i in range(5):
    K.sphere('Branche%d' % i, 0.12, 1.3 + (i % 3) * 0.18, -1.0 - (i // 3) * 0.25, 0.55, M('Branches', '6E8A3E', 0.14), sx=2.0, sz=0.5)
# la chargeuse jaune
LX, LY = 0.55, -0.55
K.box('Chargeuse', 0.7, 0.42, 0.32, LX, LY, 0.18, jaune, bev=0.06)
K.box('Chargeuse_cab', 0.32, 0.36, 0.32, LX - 0.12, LY, 0.5, jaune, bev=0.04)
K.box('Chargeuse_vitre', 0.34, 0.38, 0.18, LX - 0.12, LY, 0.6, vitreN)
K.box('Chargeuse_godet', 0.12, 0.5, 0.22, LX + 0.48, LY, 0.08, grisF, bev=0.02)
for dx in (-0.22, 0.22):
    for dy in (-0.24, 0.24): K.cyl('Roue%.2f%.2f' % (dx, dy), 0.15, 0.1, LX + dx, LY + dy - 0.05 * (1 if dy > 0 else -1), 0.0, noir, seg=14, axis='Y')
# le panneau, une haie
K.box('Panneau_pied', 0.05, 0.05, 0.6, 2.05, -2.05, 0.03, grisF)
K.box('Panneau', 0.05, 0.6, 0.35, 2.05, -2.05, 0.55, panneau)
K.box('Haie', 0.3, 4.0, 0.42, -2.1, 0.1, 0.03, M('Haie', '5FA552', 0.12), bev=0.12)
K.arbre('ArbreC1', 2.0, 2.0, h=1.0, r=0.3, m_feuille=feuil, m_tronc=tronc)
com = K.rendre_vues('centre_compostage', n_vues=2, k=3)

bpy.ops.wm.save_mainfile()
json.dump({'incinerateur': inc, 'centre_compostage': com}, open(os.path.join(AT, 'sprites', 'dechets_meta.json'), 'w'))
