# sprite_enfouissement.py — le centre d'enfouissement de la commune (emprise 2×2), dans la DA du jeu
import bpy, os, sys, json, random
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
T = A.T
random.seed(5)
def M(nom, hexc, grain=0.08, **kw): return A.mat('NE_' + nom, hexc, grain, **kw)
bord = M('BordSable', 'E6CF9C', 0.06); piste = M('PisteTerre', 'B79A72', 0.12)
terre = M('TerreDecharge', '9A8062', 0.16); terreF = M('TerreDechargeF', '7E6650', 0.16)
herbe = M('HerbeCouverture', '8DBE5E', 0.14); bache = M('Geomembrane', '3A3F46', 0.05)
sacs = [M('Sac%d' % i, h, 0.06) for i, h in enumerate(['3C4148', '5A6068', '2F7A4A', 'D8D2C2', '3E6FA8', 'C9583A'])]
jaune = M('JauneEngin', 'F2C14A', 0.05); noir = M('PneuNoir', '33373C', 0.05); grisF = M('BardageGrisF', '8E9AA5', 0.06)
blanc = M('BlancUsine', 'EEF0EE', 0.04); vitreN = M('VitreUsine', '8FB8D0', 0.03, nuit='FFD37A'); cadre = M('CadreUsine', 'E8ECEE', 0.03)
piquet = M('Piquet', '8A6A48', 0.08); grillage = M('Grillage', 'B8BFC4', 0.03); rouge = M('RougeBalise', 'D9473C', 0.04)
flamme = M('Flamme', 'FFB347', 0.02, emit='FFB347', estr=2.0)

K.debut('COL_Enfouissement')
S = 2 * T
K.plaque(S, S, piste, bord=bord)
# le casier fermé, recouvert d'herbe (un tertre en gradins)
K.prisme('Tertre1', [(-1.9, 0), (0.2, 0), (0.0, 0.45), (-1.7, 0.45)], 3.4, 'Y', terreF, x=0.0, y=0.25, z=0.03, bev=0.04)
K.prisme('Tertre2', [(-1.65, 0), (-0.05, 0), (-0.25, 0.4), (-1.45, 0.4)], 3.0, 'Y', herbe, x=0.0, y=0.25, z=0.48, bev=0.04)
for i in range(5):
    K.box('Puits%d' % i, 0.06, 0.06, 0.28, -1.5 + (i % 3) * 0.55, -0.9 + (i // 3) * 1.6, 0.86, grisF)     # puits de biogaz
# le casier en exploitation : la géomembrane noire et les déchets qu'on y étale
K.prisme('Casier', [(0.25, 0), (2.05, 0), (1.9, 0.12), (0.4, 0.12)], 2.6, 'Y', bache, x=0.0, y=0.55, z=0.03)
K.box('CasierFond', 1.5, 2.3, 0.05, 1.15, 0.55, 0.12, terre)
for i in range(34):
    x = random.uniform(0.55, 1.8); y = random.uniform(-0.45, 1.6)
    K.sphere('Sac%d' % i, random.uniform(0.09, 0.15), x, y, 0.2, random.choice(sacs), sz=0.7, sub=1)
# le compacteur jaune sur les déchets
CX, CY = 1.2, 0.3
K.box('Compacteur', 0.62, 0.36, 0.28, CX, CY, 0.28, jaune, bev=0.05)
K.box('Compacteur_cab', 0.26, 0.3, 0.3, CX - 0.12, CY, 0.56, jaune, bev=0.04)
K.box('Compacteur_vitre', 0.28, 0.32, 0.16, CX - 0.12, CY, 0.66, vitreN)
K.box('Compacteur_lame', 0.08, 0.5, 0.2, CX + 0.38, CY, 0.2, grisF)
for dx in (-0.2, 0.2): K.cyl('Compacteur_roue%.1f' % dx, 0.15, 0.44, CX + dx, CY + 0.22, 0.13, grisF, seg=14, axis='Y')
# la torchère du biogaz
K.cyl('Torchere', 0.06, 0.9, -1.85, -1.75, 0.03, grisF, seg=10)
K.cyl('Torchere_haut', 0.09, 0.12, -1.85, -1.75, 0.93, rouge, seg=10)
K.sphere('Flamme', 0.08, -1.85, -1.75, 1.12, flamme, sz=1.6, sub=1)
# le bungalow d'accueil, le pont-bascule
K.box('Bungalow', 0.9, 0.55, 0.5, 1.6, -1.65, 0.03, blanc, bev=0.02)
K.box('Bungalow_toit', 0.96, 0.61, 0.05, 1.6, -1.65, 0.53, grisF)
K.rangee('BungalowF', '-y', (1.2, -1.93), (2.0, -1.93), 2, 0.2, 0.2, 0.18, vitreN, cadre)
K.box('PontBascule', 0.7, 0.4, 0.04, 0.7, -1.7, 0.03, grisF)
# la clôture
for i in range(9):
    K.box('Piquet%d' % i, 0.05, 0.05, 0.45, -2.15, -2.0 + i * 0.5, 0.03, piquet)
K.box('Grillage', 0.02, 4.0, 0.38, -2.15, 0.0, 0.08, grillage)
res = K.rendre_vues('centre_enfouissement', n_vues=2, k=3)
bpy.ops.wm.save_mainfile()
json.dump(res, open(os.path.join(AT, 'sprites', 'enfouissement_meta.json'), 'w'))
