# prod_maison.py — la maison « house » dans la DA illustrée : 3 palettes × 4 vues (+ la variante à panneaux solaires)
# Façade (porte) vers +x en vue r0 ; cheminée en (-0.35, 0.55), sommet ≈ 1.99 (repris par la fumée du jeu).
import bpy, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre') if hasattr(A, 'OUT') else os.path.expanduser('~/Documents/NewEra/atelier/rendus/illustre')
QUOI = os.environ.get('NE_QUOI', 'tout')    # 'tout' ou 'p0' (essai)

PALS = [
    dict(mur='EEE6D6', mur2='E4D8C2', volet='4F8FBF', volet_f='3E76A2', toit='DE7A4E', toit2='C6643C', porte='3F7A56', porte_f='336548'),
    dict(mur='F1D8C4', mur2='E8C9B0', volet='5E9A5A', volet_f='4B8048', toit='5A6A8C', toit2='48577A', porte='8A5634', porte_f='744528'),
    dict(mur='F3EBDA', mur2='E8DCC4', volet='C24A3E', volet_f='A33C32', toit='B56A3E', toit2='9A5632', porte='C24A3E', porte_f='A33C32'),
]

def palette(p):
    P = {k: I.mat(k, v, patine=k.startswith('mur')) for k, v in p.items()}
    P.update(cadre=I.mat('cadre', 'FBF7EE', peint=False), vitre=I.mat('vitre', '9CCCE0', nuit='FFD37A', peint=False, rugo=0.15),
             pierre=I.mat('pierre', 'CFC5B2', patine=True), bois=I.mat('bois', 'A87650'), metal=I.mat('metal', '5A5048', peint=False),
             pot=I.mat('pot', 'C8724A'), feuille=I.mat('feuille', '5E9A48'),
             fleurs=[I.mat('fl1', 'F2708E', peint=False), I.mat('fl2', 'F6D45A', peint=False), I.mat('fl3', 'FFFFFF', peint=False)],
             cheminee=I.mat('chem', 'D8CDBB', patine=True), panneau=I.mat('panneau', '2C4A78', peint=False, rugo=0.3), alu=I.mat('alu', 'D8DEE4', peint=False))
    return P

def maison(P, solaire=False):
    random.seed(11)
    # le socle et les murs
    I.bloc('Socle', 1.62, 1.98, 0.18, 0, 0, 0.0, P['pierre'], bev=0.04)
    I.bloc('Murs', 1.46, 1.82, 1.05, 0, 0, 0.18, P['mur'], bev=0.035)
    I.bloc('Bandeau', 1.5, 1.86, 0.05, 0, 0, 1.2, P['mur2'], bev=0.015)
    for sx in (1, -1):
        for sy in (1, -1): I.bloc('Chaine%d%d' % (sx, sy), 0.12, 0.12, 1.05, sx * 0.71, sy * 0.89, 0.18, P['pierre'], bev=0.02)
    # le toit à deux pans (faîtage selon y), tuile par tuile ; pignons à ±y
    I.toit('Toit', 0, 0, 1.23, 1.46, 1.82, 0.76, P['toit'], P['toit2'], P['mur2'], faite='Y', debord=0.13, rangs=6, tuile=0.2)
    # la cheminée (sur le pan arrière)
    I.bloc('Chem', 0.24, 0.24, 0.58, -0.35, 0.55, 1.36, P['cheminee'], bev=0.025)
    I.bloc('ChemC', 0.3, 0.3, 0.06, -0.35, 0.55, 1.92, P['pierre'], bev=0.015)
    I.cyl('ChemPot', 0.05, 0.08, -0.35, 0.55, 1.97, P['pot'], seg=10)
    # la façade : porte et deux fenêtres, la porte avec son auvent, des pots de fleurs
    I.porte('Porte', '+x', 0.73, 0.42, 0.18, 0.36, 0.72, P)
    I.fenetre('F1', '+x', 0.73, -0.42, 0.52, 0.34, 0.42, P, jardiniere=True)
    I.pot('Pot1', 0.9, 0.73, P); I.pot('Pot2', 0.92, 0.12, P, r=0.055)
    # les pignons : une fenêtre en bas, un œil-de-bœuf en haut
    for s, f in ((-1, '-y'), (1, '+y')):
        I.fenetre('G%d' % s, f, 0.0, s * 0.91, 0.52, 0.32, 0.42, P, jardiniere=(s < 0))
        I.fenetre('Og%d' % s, f, 0.0, s * 0.91, 1.36, 0.2, 0.22, P, volets=False)
    # l'arrière : deux fenêtres
    for y in (-0.45, 0.4): I.fenetre('B%.1f' % y, '-x', -0.73, y, 0.52, 0.32, 0.42, P)
    if solaire:   # six panneaux sur le pan avant
        pente = math.atan2(0.76, 0.73)
        for i in range(3):
            for j in range(2):
                d = 0.5 - j * 0.3; zz = 1.23 + 0.76 * (1 - d / 0.73) + 0.03
                I.bloc('Pan%d%d' % (i, j), 0.3, 0.46, 0.035, d, -0.55 + i * 0.5, zz, P['panneau'], ry=pente, bev=0.008)
                I.bloc('PanC%d%d' % (i, j), 0.32, 0.48, 0.025, d, -0.55 + i * 0.5, zz - 0.012, P['alu'], ry=pente, bev=0.006)

def lancer():
    I.scene()
    os.makedirs(OUTD, exist_ok=True)
    out = {}
    for pi, p in enumerate(PALS):
        if QUOI == 'p0' and pi: break
        for sol in (False, True):
            if QUOI == 'p0' and sol: continue
            K.debut('COL_house')
            P = palette(p); maison(P, solaire=sol)
            bpy.context.view_layer.update()
            out.update(I.rendre_vues('house_s' if sol else 'house', n_vues=4, k=4, pal=pi, dossier=OUTD))
    return out
