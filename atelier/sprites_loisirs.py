# sprites_loisirs.py — les équipements de loisirs de la commune, dans la DA du jeu
# (NE_QUOI = liste de clés séparées par des virgules pour n'en rendre qu'une partie)
import bpy, os, sys, json, random, math
AT = os.path.expanduser('~/Documents/NewEra/atelier')
sys.path.insert(0, AT)
import importlib, ne_atelier as A, ne_kit as K
importlib.reload(A); importlib.reload(K)
A.scene()
T = A.T
random.seed(11)
def M(nom, hexc, grain=0.08, **kw): return A.mat('NE_L_' + nom, hexc, grain, **kw)
bord = M('Bord', 'E6CF9C', 0.06); dalle = M('Dalle', 'D9D2C2', 0.07); pave = M('Pave', 'C9B79A', 0.1)
herbe = M('Herbe', '8DBE5E', 0.14); herbeF = M('HerbeFonce', '6FA34A', 0.14); gazon = M('Gazon', '78B550', 0.1)
allee = M('Allee', 'E3D3AE', 0.1); sable = M('Sable', 'E9D9A8', 0.12); terre = M('Manege', 'B79A72', 0.14)
feuille = M('Feuillage', '5E9A4A', 0.16); feuille2 = M('Feuillage2', '7AAE52', 0.16); tronc = M('Tronc', '7A5A3C', 0.1)
blanc = M('Blanc', 'EEF0EE', 0.04); creme = M('Creme', 'F1E6CC', 0.05); brique = M('Brique', 'B8654A', 0.1)
gris = M('Gris', '8E9AA5', 0.06); grisC = M('GrisClair', 'C7CDD2', 0.05); ardoise = M('Ardoise', '56606B', 0.06)
tuile = M('Tuile', 'C8643C', 0.08); bois = M('Bois', 'A87B50', 0.1); boisF = M('BoisFonce', '7A5A3C', 0.1)
rouge = M('Rouge', 'C9483A', 0.05); bleu = M('Bleu', '3E6FA8', 0.05); jaune = M('Jaune', 'F2C14A', 0.05); vert = M('Vert', '4E9A6A', 0.05)
eau = M('EauPiscine', '5FB8D8', 0.02); bordeaux = M('Bordeaux', '8A2E3A', 0.05); or_ = M('Or', 'D9B04A', 0.03)
vitre = M('Vitre', '8FB8D0', 0.03, nuit='FFD37A'); cadre = M('Cadre', 'E8ECEE', 0.03)
vitreT = M('VitreTheatre', '8FB8D0', 0.03, nuit='FFC85A'); enseigne = M('Enseigne', 'F2C14A', 0.03, nuit='FFE08A')
noir = M('Noir', '33373C', 0.05); cheval = M('Cheval', '8A5A3A', 0.08); chevalB = M('ChevalBlanc', 'E8E2D6', 0.06)
lampe = M('Lampe', 'FFF4C8', 0.02, nuit='FFE9A6')

QUOI = [x for x in os.environ.get('NE_QUOI', '').split(',') if x]
res = {}
def fini(cle, n=2, k=3):
    if QUOI and cle not in QUOI: return
    res.update(K.rendre_vues(cle, n_vues=n, k=k))

def arbres(pts, h=1.1, r=0.36):
    for i, (x, y) in enumerate(pts): K.arbre('Arbre%d' % i, x, y, h=h, r=r, m_feuille=random.choice([feuille, feuille2]), m_tronc=tronc)
def banc(nom, x, y, rz=0):
    K.box(nom, 0.34, 0.1, 0.04, x, y, 0.12, bois, rz=rz); K.box(nom + 'd', 0.34, 0.03, 0.1, x, y + (0.05 if rz == 0 else 0), 0.16, bois, rz=rz)
def lampadaire(nom, x, y):
    K.cyl(nom, 0.025, 0.7, x, y, 0.03, noir, seg=8); K.sphere(nom + 'g', 0.05, x, y, 0.76, lampe, sub=1)
def cloture(nom, x0, y0, x1, y1, n, m=boisF, h=0.22):
    for i in range(n + 1):
        t = i / n; K.box('%s%d' % (nom, i), 0.04, 0.04, h, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.03, m)
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
    K.box(nom + 'L', L, 0.025, 0.025, (x0 + x1) / 2, (y0 + y1) / 2, h - 0.03, m, rz=a)
    K.box(nom + 'L2', L, 0.025, 0.025, (x0 + x1) / 2, (y0 + y1) / 2, h * 0.5, m, rz=a)

# ------------------------------------------------ le parc (2×2)
if not QUOI or 'loisir_parc' in QUOI:
    K.debut('COL_L_Parc'); S = 2 * T
    K.plaque(S, S, herbe, bord=bord)
    K.box('Allee1', S - 0.3, 0.38, 0.02, 0, 0, 0.035, allee); K.box('Allee2', 0.38, S - 0.3, 0.02, 0, 0, 0.036, allee)
    K.cyl('Rond', 0.7, 0.02, 0, 0, 0.037, allee, seg=28)
    K.cyl('Bassin', 0.45, 0.1, 0, 0, 0.04, grisC, seg=24); K.cyl('BassinEau', 0.39, 0.02, 0, 0, 0.13, eau, seg=24)
    K.cyl('Jet', 0.05, 0.28, 0, 0, 0.13, grisC, seg=10)
    arbres([(-1.5, -1.5), (-1.55, 1.4), (1.5, -1.45), (1.45, 1.5), (-0.9, -1.6), (1.6, 0.85)], h=1.2, r=0.42)
    for i, (x, y) in enumerate([(-1.0, 1.0), (1.0, 0.9), (0.9, -1.1), (-1.1, -0.8)]): K.buisson('Massif%d' % i, x, y, 0.22, random.choice([feuille2, jaune, rouge]))
    banc('Banc1', 0.6, 0.35); banc('Banc2', -0.6, -0.35, rz=math.pi)
    lampadaire('Lp1', 0.32, 1.2); lampadaire('Lp2', -0.32, -1.2)
    fini('loisir_parc')

# ------------------------------------------------ l'aire de jeux (1×1)
if not QUOI or 'loisir_jeux' in QUOI:
    K.debut('COL_L_Jeux'); S = T
    K.plaque(S, S, herbe, bord=bord)
    K.box('SolSouple', 1.6, 1.6, 0.02, 0.05, 0, 0.035, M('SolSouple', 'D9734E', 0.08))
    # le toboggan
    K.box('Tour', 0.32, 0.32, 0.5, -0.35, -0.35, 0.04, bois); K.box('TourToit', 0.4, 0.4, 0.05, -0.35, -0.35, 0.78, rouge)
    for dx in (-0.14, 0.14):
        for dy in (-0.14, 0.14): K.box('Pilier%.1f%.1f' % (dx, dy), 0.04, 0.04, 0.25, -0.35 + dx, -0.35 + dy, 0.54, bois)
    K.prisme('Tobog', [(0, 0.5), (0.55, 0.06), (0.55, 0.02), (0, 0.46)], 0.18, 'Y', jaune, x=-0.19, y=-0.35, z=0.0)
    # la balançoire
    K.box('BalA', 0.04, 0.04, 0.55, 0.15, 0.35, 0.04, bleu); K.box('BalB', 0.04, 0.04, 0.55, 0.65, 0.35, 0.04, bleu)
    K.box('BalBarre', 0.56, 0.04, 0.04, 0.4, 0.35, 0.58, bleu)
    for x in (0.28, 0.52): K.box('Siege%.2f' % x, 0.1, 0.06, 0.02, x, 0.35, 0.22, rouge)
    K.sphere('Ressort', 0.08, 0.4, -0.4, 0.15, vert, sz=0.8, sub=1)
    banc('BancJ', -0.55, 0.55)
    fini('loisir_jeux', k=4)

# ------------------------------------------------ le terrain de foot (3×3)
if not QUOI or 'loisir_foot' in QUOI:
    K.debut('COL_L_Foot'); S = 3 * T
    K.plaque(S, S, herbe, bord=bord)
    K.box('Pelouse', 4.6, 6.0, 0.02, 0.4, 0, 0.035, gazon)
    for i in range(6): K.box('Bande%d' % i, 4.6, 0.5, 0.004, 0.4, -2.75 + i * 1.0, 0.056, herbeF)
    ligne = M('Ligne', 'F4F4F0', 0.02)
    for (sx, sy, x, y) in [(4.4, 0.04, 0.4, 2.9), (4.4, 0.04, 0.4, -2.9), (0.04, 5.8, -1.8, 0), (0.04, 5.8, 2.6, 0), (4.4, 0.04, 0.4, 0)]:
        K.box('L%.1f%.1f' % (x, y), sx, sy, 0.006, x, y, 0.058, ligne)
    K.cyl('Rond', 0.6, 0.006, 0.4, 0, 0.058, ligne, seg=32); K.cyl('RondI', 0.56, 0.008, 0.4, 0, 0.059, gazon, seg=32)
    for s in (-1, 1):
        y = s * 2.9
        K.box('PoteauG%d' % s, 0.05, 0.05, 0.45, -0.25, y, 0.04, ligne); K.box('PoteauD%d' % s, 0.05, 0.05, 0.45, 1.05, y, 0.04, ligne)
        K.box('Barre%d' % s, 1.35, 0.05, 0.05, 0.4, y, 0.48, ligne)
        K.box('Filet%d' % s, 1.3, 0.02, 0.42, 0.4, y + s * 0.25, 0.06, grisC)
    # les vestiaires et la petite tribune
    K.box('Vestiaires', 0.75, 2.2, 0.55, -2.85, -1.6, 0.03, creme, bev=0.02); K.box('VestToit', 0.85, 2.3, 0.05, -2.85, -1.6, 0.58, tuile)
    K.rangee('VestF', '+x', (-2.47, -2.5), (-2.47, -0.7), 3, 0.25, 0.18, 0.18, vitre, cadre)
    K.prisme('Tribune', [(0, 0), (0.6, 0), (0.6, 0.12), (0.4, 0.12), (0.4, 0.24), (0.2, 0.24), (0.2, 0.36), (0, 0.36)], 2.4, 'Y', grisC, x=-3.2, y=1.6, z=0.03)
    for i in range(3): K.box('Sieges%d' % i, 0.12, 2.3, 0.04, -3.1 + i * 0.2, 1.6, 0.15 + i * 0.12, bleu)
    for x, y in [(-1.9, 3.1), (2.7, 3.1), (-1.9, -3.1), (2.7, -3.1)]:
        K.cyl('Proj%.1f%.1f' % (x, y), 0.04, 1.6, x, y, 0.03, gris, seg=8); K.box('ProjT%.1f%.1f' % (x, y), 0.22, 0.12, 0.12, x, y, 1.62, lampe)
    fini('loisir_foot')

# ------------------------------------------------ le gymnase (2×2)
if not QUOI or 'loisir_gymnase' in QUOI:
    K.debut('COL_L_Gymnase'); S = 2 * T
    K.plaque(S, S, dalle, bord=bord)
    K.box('Salle', 3.0, 3.4, 1.1, -0.35, 0, 0.03, M('BardageGym', 'D8DEE2', 0.05), bev=0.02)
    K.prisme('Toit', [(-1.6, 0), (1.6, 0), (1.6, 0.06), (0, 0.42), (-1.6, 0.06)], 3.5, 'X', ardoise, x=-0.35, y=0, z=1.13)
    K.box('Bande', 3.02, 3.42, 0.2, -0.35, 0, 0.72, bleu)
    K.rangee('GymF', '+x', (1.16, -1.3), (1.16, 1.3), 5, 0.75, 0.32, 0.2, vitre, cadre)
    K.box('Entree', 0.5, 1.1, 0.55, 1.4, 0.6, 0.03, blanc, bev=0.02); K.box('EntreeToit', 0.6, 1.2, 0.05, 1.4, 0.6, 0.58, gris)
    K.fenetre('Porte', '+x', 1.66, 0.6, 0.05, 0.5, 0.38, vitre, cadre, croisillon=False)
    K.box('Parking', 0.9, 1.4, 0.02, 1.55, -1.2, 0.035, gris)
    for i in range(3): K.box('Place%d' % i, 0.6, 0.02, 0.004, 1.55, -1.75 + i * 0.45, 0.057, M('LigneP', 'F4F4F0', 0.02))
    arbres([(1.9, 1.75), (-1.95, 1.9)], h=1.0, r=0.32)
    fini('loisir_gymnase')

# ------------------------------------------------ la piscine municipale (3×3)
if not QUOI or 'loisir_piscine' in QUOI:
    K.debut('COL_L_Piscine'); S = 3 * T
    K.plaque(S, S, dalle, bord=bord)
    # le bâtiment couvert, verrière en voûte
    K.box('Hall', 3.6, 5.6, 0.75, -1.2, 0, 0.03, blanc, bev=0.02)
    verriere = M('Verriere', '9CC4DA', 0.02, nuit='FFE0A0')
    K.prisme('Voute', [(-1.8, 0), (-1.4, 0.45), (-0.6, 0.72), (0.6, 0.72), (1.4, 0.45), (1.8, 0)], 5.6, 'Y', verriere, x=-1.2, y=0, z=0.78)
    for i in range(6): K.box('Arc%d' % i, 3.65, 0.06, 0.06, -1.2, -2.6 + i * 1.04, 1.44, grisC)
    K.rangee('HallF', '+x', (0.6, -2.4), (0.6, 2.4), 6, 0.2, 0.42, 0.32, vitre, cadre, croisillon=False)
    # le bassin d'été, dehors
    K.box('Plage', 2.2, 4.2, 0.03, 2.1, 0.4, 0.035, M('Plage', 'E8E0CC', 0.06))
    K.box('BassinExt', 1.5, 3.2, 0.04, 2.1, 0.4, 0.05, eau)
    for i in range(4): K.box('Ligne%d' % i, 0.02, 3.1, 0.01, 1.55 + i * 0.37, 0.4, 0.092, rouge)
    for i, y in enumerate([-1.6, -1.0, 2.2]): K.box('Transat%d' % i, 0.18, 0.4, 0.04, 3.05, y, 0.1, M('Transat', 'F2F4F0', 0.03))
    K.box('Parasol', 0.04, 0.04, 0.5, 3.05, 1.6, 0.04, blanc); K.cyl('ParasolT', 0.32, 0.05, 3.05, 1.6, 0.52, rouge, seg=12, r2=0.04)
    K.box('Plongeoir', 0.2, 0.5, 0.06, 2.1, -1.35, 0.3, bleu)
    arbres([(-3.0, 3.0), (3.0, 3.05), (3.05, -3.0)], h=1.1, r=0.36)
    fini('loisir_piscine')

# ------------------------------------------------ le centre équestre (3×3)
if not QUOI or 'loisir_equestre' in QUOI:
    K.debut('COL_L_Equestre'); S = 3 * T
    K.plaque(S, S, herbe, bord=bord)
    K.box('Carriere', 3.4, 3.8, 0.02, 1.4, 0.7, 0.035, terre)
    cloture('Lice1', -0.3, -1.2, 3.1, -1.2, 8, m=blanc); cloture('Lice2', -0.3, 2.6, 3.1, 2.6, 8, m=blanc)
    cloture('Lice3', -0.3, -1.2, -0.3, 2.6, 8, m=blanc); cloture('Lice4', 3.1, -1.2, 3.1, 2.6, 8, m=blanc)
    for i, (x, y, m) in enumerate([(1.0, 0.2, cheval), (2.2, 1.5, chevalB)]):
        K.box('ChCorps%d' % i, 0.42, 0.16, 0.18, x, y, 0.24, m, bev=0.04)
        K.box('ChCou%d' % i, 0.1, 0.1, 0.22, x + 0.2, y, 0.38, m, bev=0.02); K.box('ChTete%d' % i, 0.18, 0.08, 0.08, x + 0.27, y, 0.56, m, bev=0.02)
        for dx in (-0.15, 0.15):
            for dy in (-0.05, 0.05): K.box('ChPatte%d%.2f%.2f' % (i, dx, dy), 0.04, 0.04, 0.22, x + dx, y + dy, 0.04, m)
    for i, x in enumerate([0.6, 1.6, 2.4]): K.box('Obstacle%d' % i, 0.04, 0.5, 0.04, x, -0.3 + i * 0.8, 0.2, rouge)
    # les écuries
    K.box('Ecurie', 1.5, 3.6, 0.6, -2.4, 0.4, 0.03, bois, bev=0.02)
    K.toit2pans('EcurieToit', 1.5, 3.6, 0.63, 0.45, tuile, x=-2.4, y=0.4, faite='Y')
    for i in range(5): K.box('Box%d' % i, 0.02, 0.5, 0.36, -1.64, -1.1 + i * 0.72, 0.03, boisF)
    for i in range(5): K.box('BoxP%d' % i, 0.02, 0.28, 0.2, -1.63, -1.1 + i * 0.72, 0.34, noir)
    K.box('Foin', 0.5, 0.6, 0.4, -1.3, -2.8, 0.03, jaune, bev=0.04)
    K.box('ClubHouse', 1.0, 1.0, 0.5, 2.6, -2.6, 0.03, creme, bev=0.02); K.toit2pans('ClubToit', 1.0, 1.0, 0.53, 0.3, tuile, x=2.6, y=-2.6, faite='X')
    K.fenetre('ClubF', '+x', 3.1, -2.6, 0.18, 0.3, 0.22, vitre, cadre)
    arbres([(-3.0, -3.0), (0.4, -3.1), (-3.1, 3.1)], h=1.1, r=0.38)
    fini('loisir_equestre')

# ------------------------------------------------ la médiathèque (2×2)
if not QUOI or 'loisir_mediatheque' in QUOI:
    K.debut('COL_L_Mediatheque'); S = 2 * T
    K.plaque(S, S, pave, bord=bord)
    K.box('Corps', 2.6, 3.2, 0.95, -0.4, 0, 0.03, M('BoisClair', 'D8B98A', 0.1), bev=0.02)
    K.box('Toit', 2.7, 3.3, 0.06, -0.4, 0, 0.98, gris)
    K.box('ToitVert', 2.4, 3.0, 0.04, -0.4, 0, 1.04, herbeF)
    K.box('Vitrine', 0.04, 2.6, 0.7, 0.92, 0, 0.1, vitre)
    for i in range(7): K.box('Montant%d' % i, 0.05, 0.05, 0.72, 0.94, -1.3 + i * 0.43, 0.1, boisF)
    K.box('Auvent', 0.5, 1.2, 0.05, 1.15, -0.2, 0.85, boisF)
    K.box('Livres', 0.06, 0.6, 0.3, 0.93, 0.9, 0.12, M('Livres', 'C9583A', 0.1))
    banc('BancM', 1.6, 1.4, rz=math.pi / 2)
    arbres([(1.7, -1.7), (-1.9, 1.9)], h=1.0, r=0.34)
    fini('loisir_mediatheque')

# ------------------------------------------------ le cinéma (2×2)
if not QUOI or 'loisir_cinema' in QUOI:
    K.debut('COL_L_Cinema'); S = 2 * T
    K.plaque(S, S, dalle, bord=bord)
    K.box('Salle', 2.4, 3.4, 1.25, -0.6, 0, 0.03, M('Enduit', 'E4D6C0', 0.06), bev=0.02)
    K.box('SalleToit', 2.5, 3.5, 0.06, -0.6, 0, 1.28, ardoise)
    K.box('Hall', 0.8, 2.4, 0.7, 0.95, 0, 0.03, bordeaux, bev=0.02)
    K.fenetre('HallP', '+x', 1.35, 0, 0.05, 1.2, 0.45, vitre, cadre, croisillon=False)
    K.box('Marquise', 0.4, 2.6, 0.08, 1.45, 0, 0.72, noir)
    K.box('Enseigne', 0.06, 1.8, 0.35, 0.6, 0, 1.02, enseigne)
    K.box('EnseigneCadre', 0.08, 1.9, 0.43, 0.59, 0, 0.98, bordeaux)
    for i, y in enumerate([-0.85, 0.85]): K.box('Affiche%d' % i, 0.03, 0.3, 0.42, 1.36, y, 0.12, random.choice([bleu, jaune, rouge]))
    for y in (-1.0, -0.4, 0.4, 1.0): K.sphere('Ampoule%.1f' % y, 0.03, 1.66, y, 0.7, lampe, sub=1)
    fini('loisir_cinema')

# ------------------------------------------------ le théâtre (2×2)
if not QUOI or 'loisir_theatre' in QUOI:
    K.debut('COL_L_Theatre'); S = 2 * T
    K.plaque(S, S, pave, bord=bord)
    pierre = M('Pierre', 'E8DCC2', 0.07)
    K.box('Corps', 2.6, 3.4, 1.15, -0.5, 0, 0.03, pierre, bev=0.02)
    K.box('Cage', 1.4, 2.4, 0.5, -1.0, 0, 1.18, pierre); K.box('CageToit', 1.5, 2.5, 0.05, -1.0, 0, 1.68, ardoise)
    K.box('Toit', 2.7, 3.5, 0.06, -0.5, 0, 1.18, ardoise)
    # la façade à colonnes et son fronton
    K.box('Perron', 0.6, 2.6, 0.12, 1.1, 0, 0.03, pierre)
    for i in range(5): K.cyl('Colonne%d' % i, 0.07, 0.85, 1.2, -1.0 + i * 0.5, 0.15, blanc, seg=12)
    K.box('Entablement', 0.4, 2.7, 0.12, 1.15, 0, 1.0, blanc)
    K.prisme('Fronton', [(-1.35, 0), (1.35, 0), (0, 0.45)], 0.35, 'X', blanc, x=1.15, y=0, z=1.12)
    K.rangee('TheaF', '+x', (0.82, -1.0), (0.82, 1.0), 3, 0.2, 0.3, 0.55, vitreT, or_, croisillon=False)
    K.box('Rideau', 0.02, 0.5, 0.25, 0.84, 0, 0.84, bordeaux)
    for y in (-1.5, 1.5): K.cyl('Reverb%.1f' % y, 0.03, 0.6, 1.45, y, 0.03, noir, seg=8);
    for y in (-1.5, 1.5): K.sphere('RevG%.1f' % y, 0.06, 1.45, y, 0.66, lampe, sub=1)
    fini('loisir_theatre')

# ------------------------------------------------ la salle des fêtes (2×2)
if not QUOI or 'loisir_salle_fetes' in QUOI:
    K.debut('COL_L_SalleFetes'); S = 2 * T
    K.plaque(S, S, dalle, bord=bord)
    K.box('Salle', 2.6, 3.4, 0.8, -0.4, 0, 0.03, creme, bev=0.02)
    K.toit2pans('SalleToit', 2.6, 3.4, 0.83, 0.6, tuile, x=-0.4, y=0, faite='Y')
    K.rangee('SalleF', '+x', (0.91, -1.3), (0.91, 1.3), 4, 0.2, 0.35, 0.42, vitre, cadre)
    K.box('Auvent', 0.6, 3.0, 0.05, 1.2, 0, 0.7, bois)
    for y in (-1.4, 0, 1.4): K.box('AuventP%.1f' % y, 0.05, 0.05, 0.67, 1.45, y, 0.03, bois)
    # une guirlande de fanions
    for i in range(9): K.prisme('Fanion%d' % i, [(-0.06, 0), (0.06, 0), (0, -0.1)], 0.01, 'X', random.choice([rouge, jaune, bleu, vert]), x=1.48, y=-1.4 + i * 0.35, z=0.68)
    K.box('Parking', 0.8, 1.6, 0.02, 1.6, -1.2, 0.035, gris)
    arbres([(1.8, 1.8), (-1.9, -1.9)], h=1.0, r=0.34)
    fini('loisir_salle_fetes')

bpy.ops.wm.save_mainfile()
old = {}
p = os.path.join(AT, 'sprites', 'loisirs_meta.json')
if os.path.exists(p): old = json.load(open(p))
old.update(res)
json.dump(old, open(p, 'w'))
