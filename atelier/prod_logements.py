# prod_logements.py — les logements dans la DA illustrée (3 palettes × 4 vues, + variantes à panneaux solaires)
# NE_QUOI : liste de types séparés par des virgules (vide = tous)
import bpy, bmesh, math, random, os
from mathutils import Vector
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B

OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')

def tronc_pyramide(nom, sx, sy, sx2, sy2, h, z, m, x=0, y=0):
    bm = bmesh.new()
    vs = [bm.verts.new((x + a * sx / 2, y + b * sy / 2, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vs += [bm.verts.new((x + a * sx2 / 2, y + b * sy2 / 2, z + h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K._obj(nom, bm, m, smooth=False, bev=0.02, seg=2)
    return o

def lucarne(nom, face, x, y, z, P, w=0.3, h=0.32, mtoit=None):
    nx, ny = I.FACES[face]
    I.bloc(nom, w + 0.1 if ny else 0.34, 0.34 if ny else w + 0.1, h, x - nx * 0.12, y - ny * 0.12, z, P['mur2'], bev=0.02)
    I.prisme(nom + '_t', [(-(w + 0.16) / 2, 0), ((w + 0.16) / 2, 0), (0, 0.2)], 0.42, 'X' if nx else 'Y', mtoit or P['toit'],
             x=x - nx * 0.12, y=y - ny * 0.12, z=z + h)
    I.fenetre(nom + '_f', face, x + nx * 0.05, y + ny * 0.05, z + 0.06, w * 0.62, h * 0.62, P, volets=False)

# ======================================================================= chalet
def chalet(P, sol=False):
    I.bloc('Socle', 1.72, 1.92, 0.1, 0, 0, 0, P['pierre'], bev=0.03)
    I.bloc('Rdc', 1.6, 1.8, 0.75, 0, 0, 0.1, P['mur'], bev=0.03)
    I.bloc('Etage', 1.66, 1.86, 0.6, 0, 0, 0.85, P['bois'], bev=0.02)
    for f, c, L, axe in B.faces_rect(1.66, 1.86):
        for k in range(5):
            z = 0.9 + k * 0.11; nx, ny = I.FACES[f]
            I.bloc('Pl%s%d' % (f, k), 0.02 if nx else L, L if nx else 0.02, 0.025, c[0] + nx * 0.01, c[1] + ny * 0.01, z, P['boisF'], bev=0)
    I.toit('Toit', 0, 0, 1.45, 1.66, 1.86, 0.46, P['toit'], P['toit2'], P['bois'], faite='Y', debord=0.32, rangs=6, tuile=0.22)
    B.cheminee('Chem', -0.35, -0.42, 1.55, 2.07, P)
    # le balcon du pignon (-y)
    I.bloc('BalDeck', 1.5, 0.34, 0.05, 0, -1.1, 0.85, P['boisF'], bev=0.015)
    for k in range(9): I.bloc('BalB%d' % k, 0.04, 0.03, 0.26, -0.7 + k * 0.175, -1.25, 0.9, P['bois'], bev=0.006)
    I.bloc('BalMain', 1.5, 0.05, 0.04, 0, -1.25, 1.16, P['boisF'], bev=0.008)
    for s in (1, -1):
        I.bloc('BalM%d' % s, 0.04, 0.3, 0.04, s * 0.74, -1.1, 1.16, P['boisF'], bev=0.008)
        I.bloc('Cons%d' % s, 0.06, 0.3, 0.06, s * 0.6, -1.08, 0.79, P['boisF'], rx=0.5, bev=0.008)
    I.porte('PF', '-y', 0.25, -0.93, 0.88, 0.3, 0.5, P, auvent=False)
    I.fenetre('Fe1', '-y', -0.35, -0.93, 0.98, 0.3, 0.34, P, jardiniere=True)
    for y in (-0.4, 0.4): I.fenetre('Fx%.1f' % y, '+x', 0.83, y, 0.98, 0.28, 0.32, P)
    I.porte('Porte', '+x', 0.8, 0.45, 0.1, 0.34, 0.6, P)
    I.fenetre('F1', '+x', 0.8, -0.4, 0.38, 0.32, 0.36, P, jardiniere=True)
    for x in (-0.4, 0.35): I.fenetre('G%.1f' % x, '-y', x, -0.9, 0.38, 0.3, 0.34, P)
    for y in (-0.45, 0.45): I.fenetre('B%.1f' % y, '-x', -0.8, y, 0.38, 0.3, 0.34, P)
    I.fenetre('H', '+y', 0, 0.9, 0.38, 0.3, 0.34, P)
    I.bloc('Bois1', 0.5, 0.22, 0.22, -0.98, 0.3, 0.0, P['bois'], bev=0.04)
    for k in range(4): I.cyl('Buche%d' % k, 0.05, 0.5, -1.23, 0.05 + k * 0.1, 0.05, P['bois'], seg=10, axis='X')
    I.pot('Pot', 0.98, 0.0, P)
    if sol: B.panneaux('Pan', 0.42, 0.25, 1.62, 1, 3, P, inclin=-0.65, pas=0.4)

PAL_CHALET = [dict(mur='CFC5B2', bois='B07A4A', boisF='7A5236', toit='8E5A3A', volet='5E8E4A', porte='7A5236'),
              dict(mur='D8D0C0', bois='C08A56', boisF='86603E', toit='5E6878', volet='B84A3E', porte='86603E'),
              dict(mur='C9BCA6', bois='9C6A40', boisF='6A4830', toit='A8553A', volet='4F7FAF', porte='6A4830')]

# ======================================================================= colombages
def colombage(P, sol=False):
    I.bloc('Socle', 1.62, 1.72, 0.12, 0, 0, 0, P['pierre'], bev=0.03)
    I.bloc('Rdc', 1.5, 1.6, 0.85, 0, 0, 0.12, P['mur'], bev=0.03)
    I.bloc('Etage', 1.64, 1.74, 0.8, 0, 0, 0.97, P['mur2'], bev=0.02)
    cb = P['colombage']
    for f, c, L, axe in B.faces_rect(1.64, 1.74):
        nx, ny = I.FACES[f]; ex, ey = c[0] + nx * 0.012, c[1] + ny * 0.012
        for zz in (0.97, 1.71): I.bloc('Sab%s%.2f' % (f, zz), 0.035 if nx else L, L if nx else 0.035, 0.06, ex, ey, zz, cb, bev=0)
        n = 5
        for k in range(n + 1):
            t = -L / 2 + 0.04 + k * (L - 0.08) / n
            I.bloc('Pot%s%d' % (f, k), 0.035 if nx else 0.06, 0.06 if nx else 0.035, 0.74, ex + axe[0] * t, ey + axe[1] * t, 0.97, cb, bev=0)
            if k < n and k % 2 == 0:
                t2 = t + (L - 0.08) / n / 2
                a = math.atan2((L - 0.08) / n, 0.74) * (1 if k % 4 == 0 else -1)
                I.bloc('Diag%s%d' % (f, k), 0.03 if nx else 0.045, 0.045 if nx else 0.03, 0.78, ex + axe[0] * t2, ey + axe[1] * t2, 0.99, cb,
                       rx=(a if nx else 0), ry=(0 if nx else -a), bev=0)
    I.toit('Toit', 0, 0, 1.77, 1.74, 1.64, 0.72, P['toit'], P['toit2'], P['mur2'], faite='X', debord=0.14, rangs=7, tuile=0.2)
    B.cheminee('Chem', -0.4, -0.45, 1.95, 2.51, P)
    lucarne('Luc', '-y', 0.35, -0.6, 1.92, P)
    I.porte('Porte', '+x', 0.75, 0.4, 0.12, 0.34, 0.62, P)
    I.fenetre('F1', '+x', 0.75, -0.4, 0.45, 0.3, 0.36, P, jardiniere=True)
    for y in (-0.42, 0.42): I.fenetre('E%.1f' % y, '+x', 0.82, y, 1.2, 0.26, 0.34, P, jardiniere=(y < 0))
    for x in (-0.42, 0.4):
        I.fenetre('G%.1f' % x, '-y', x, -0.8, 0.45, 0.3, 0.36, P)
        I.fenetre('Ge%.1f' % x, '-y', x, -0.87, 1.2, 0.26, 0.34, P, jardiniere=True)
    for y in (-0.4, 0.4): I.fenetre('B%.1f' % y, '-x', -0.75, y, 0.45, 0.3, 0.36, P)
    I.fenetre('H', '+y', 0, 0.8, 0.45, 0.3, 0.36, P)
    I.pot('Pot', 0.92, 0.78, P)
    if sol:
        pente = math.atan2(0.72, 0.87)
        for i in range(3):
            d = 0.45; zz = 1.77 + 0.72 * (1 - d / 0.87) + 0.04
            I.bloc('Pan%d' % i, 0.44, 0.34, 0.03, -0.5 + i * 0.48, d, zz, P['panneau'], rx=-pente, bev=0.006)

PAL_COLOMBAGE = [dict(mur='F2E8D4', mur2='F4E6C8', colombage='6A4630', toit='C86A40', volet='4F8FBF', porte='3F7A56'),
                 dict(mur='E8C9A8', mur2='F0D8B8', colombage='5A3A28', toit='9E5A3A', volet='5E9A5A', porte='7A4A2E'),
                 dict(mur='EFD6CF', mur2='F6E2DC', colombage='4E3A30', toit='5A6478', volet='B84A3E', porte='B84A3E')]

# ======================================================================= toit plat (moderne)
def plate(P, sol=False):
    I.bloc('Socle', 1.98, 1.68, 0.08, 0, 0, 0, P['beton'], bev=0.02)
    I.bloc('Rdc', 1.9, 1.6, 0.85, 0, 0, 0.08, P['mur'], bev=0.025)
    B.toit_plat('T1', 1.9, 1.6, 0.93, P, vert=True)
    I.bloc('Haut', 1.1, 1.0, 0.72, -0.35, 0.2, 0.99, P['bardage'], bev=0.02)
    for k in range(9):
        I.bloc('LamX%d' % k, 0.02, 0.03, 0.72, 0.21, -0.25 + k * 0.11, 0.99, P['bardageF'], bev=0)
    B.toit_plat('T2', 1.16, 1.06, 1.71, P, vert=False, ox=-0.35, oy=0.2)
    # baies vitrées
    for nm, face, x, y, w, h, z in (('Baie', '+x', 0.95, -0.35, 0.7, 0.6, 0.15), ('BaieH', '+x', 0.2, 0.25, 0.5, 0.48, 1.08),
                                    ('BaieG', '-y', 0.35, -0.8, 0.6, 0.55, 0.18), ('BaieGH', '-y', -0.4, -0.3, 0.6, 0.45, 1.1)):
        I.fenetre(nm, face, x, y, z, w, h, P, volets=False, croisillon=False)
    I.porte('Porte', '+x', 0.95, 0.4, 0.08, 0.32, 0.62, P, auvent=False)
    I.bloc('Auvent', 0.4, 0.6, 0.04, 1.05, 0.4, 0.78, P['metal'], bev=0.01)
    for y in (-0.4, 0.45): I.fenetre('B%.1f' % y, '-x', -0.95, y, 0.3, 0.36, 0.4, P, volets=False)
    # garde-corps vitré sur la terrasse
    I.bloc('GC1', 0.03, 1.5, 0.03, 0.92, 0, 1.22, P['alu'], bev=0); I.bloc('GC2', 0.7, 0.03, 0.03, 0.57, -0.77, 1.22, P['alu'], bev=0)
    for k in range(7): I.bloc('GCp%d' % k, 0.025, 0.025, 0.24, 0.92, -0.75 + k * 0.25, 0.99, P['alu'], bev=0)
    for k in range(3): I.bloc('GCq%d' % k, 0.025, 0.025, 0.24, 0.3 + k * 0.3, -0.77, 0.99, P['alu'], bev=0)
    for k in range(3): B.buisson('Bu%d' % k, 0.6, -0.45 + k * 0.32, r=0.1)
    I.bloc('Jard', 0.16, 0.6, 0.12, 0.75, 0.3, 0.99, P['bardageF'], bev=0.02)
    if sol: B.panneaux('Pan', -0.35, 0.2, 1.75, 2, 2, P, pas=0.42)

PAL_PLATE = [dict(mur='F4F2EC', bardage='B07A4A', bardageF='8A5C36', porte='3A3A40'),
             dict(mur='DCDDDA', bardage='4E535A', bardageF='3A3E44', porte='C8643C'),
             dict(mur='EADCC4', bardage='C26A44', bardageF='9A5034', porte='3F6A56')]

# ======================================================================= maison d'ouvriers
def ouvrier(P, sol=False):
    I.bloc('Plots', 1.42, 1.22, 0.1, 0, 0, 0, P['pierre'], bev=0.02)
    I.bloc('Murs', 1.3, 1.1, 0.68, 0, 0, 0.1, P['bois'], bev=0.02)
    for f, c, L, axe in B.faces_rect(1.3, 1.1):
        nx, ny = I.FACES[f]
        for k in range(6):
            I.bloc('Pl%s%d' % (f, k), 0.02 if nx else L, L if nx else 0.02, 0.022, c[0] + nx * 0.01, c[1] + ny * 0.01, 0.15 + k * 0.11, P['boisF'], bev=0)
    I.toit('Toit', 0, 0, 0.78, 1.3, 1.1, 0.42, P['toit'], P['toit2'], P['bois'], faite='Y', debord=0.16, rangs=5, tuile=0.26)
    I.bloc('Porche', 0.5, 1.1, 0.05, 0.92, 0, 0.1, P['boisF'], bev=0.012)
    for s in (1, -1): I.cyl('Pot%d' % s, 0.03, 0.62, 1.12, s * 0.5, 0.15, P['boisF'], seg=8)
    I.bloc('Auvent', 0.56, 1.2, 0.04, 0.95, 0, 0.76, P['toit'], ry=0.22, bev=0.01)
    I.porte('Porte', '+x', 0.65, 0.25, 0.1, 0.3, 0.56, P, auvent=False)
    I.fenetre('F', '+x', 0.65, -0.3, 0.35, 0.26, 0.28, P)
    I.fenetre('G', '-y', 0, -0.55, 0.35, 0.28, 0.28, P)
    I.fenetre('B', '-x', -0.65, 0, 0.35, 0.28, 0.28, P)
    I.bloc('Banc', 0.14, 0.4, 0.04, 1.02, -0.28, 0.32, P['bois'], bev=0.01)
    for s in (1, -1): I.bloc('BancP%d' % s, 0.1, 0.03, 0.17, 1.02, -0.28 + s * 0.16, 0.15, P['boisF'], bev=0)
    for k in range(3): I.cyl('Bott%d' % k, 0.045, 0.1, 1.0 - k * 0.05, 0.45, 0.15, P['bottes'], seg=10)

PAL_OUVRIER = [dict(bois='B88452', boisF='8A5C36', toit='D9A03A', volet='5E8E4A', porte='6E4E36', bottes='B84A3E')]

# ======================================================================= immeubles (2 à 6 étages)
def immeuble(n):
    def f(P, sol=False):
        sx = sy = 1.7; h0 = 0.72; he = 0.58
        I.bloc('Socle', sx + 0.08, sy + 0.08, 0.08, 0, 0, 0, P['pierre'], bev=0.02)
        I.bloc('Rdc', sx, sy, h0, 0, 0, 0.08, P['base'], bev=0.02)
        z1 = 0.08 + h0; H = z1 + n * he
        I.bloc('Corps', sx, sy, n * he, 0, 0, z1, P['mur'], bev=0.02)
        I.bloc('Bande', sx + 0.04, sy + 0.04, 0.06, 0, 0, z1 - 0.02, P['pierre'], bev=0.012)
        I.porte('Porte', '+x', sx / 2, 0.0, 0.08, 0.36, 0.6, P, auvent=False)
        I.bloc('Marquise', 0.3, 0.6, 0.04, sx / 2 + 0.12, 0, 0.74, P['metal'], bev=0.01)
        for s in (1, -1):
            I.fenetre('R%d' % s, '+x', sx / 2, s * 0.5, 0.25, 0.34, 0.4, P, volets=False, croisillon=False)
            I.fenetre('Rg%d' % s, '-y', s * 0.45, -sy / 2, 0.25, 0.4, 0.4, P, volets=False, croisillon=False)
            I.fenetre('Rb%d' % s, '-x', -sx / 2, s * 0.45, 0.25, 0.34, 0.4, P, volets=False, croisillon=False)
            I.fenetre('Rh%d' % s, '+y', s * 0.45, sy / 2, 0.25, 0.34, 0.4, P, volets=False, croisillon=False)
        for e in range(n):
            z = z1 + e * he + 0.12
            for f_, c, L, axe in B.faces_rect(sx, sy):
                if f_ == '+x':
                    for s in (1, -1): I.fenetre('E%d%s%d' % (e, f_, s), f_, c[0], s * 0.55, z, 0.26, 0.34, P, volets=True)
                    I.fenetre('E%dmid' % e, f_, c[0], 0, z, 0.36, 0.38, P, volets=False)
                    B.balcon_fer('Bal%d' % e, '+x', c[0], 0, z - 0.04, 0.6, P, prof=0.2)
                    B.store('St%d' % e, '+x', c[0], 0, z + 0.4, 0.56, P, prof=0.22)
                else:
                    B.rangee('E%d%s' % (e, f_), f_, c, L, axe, 3, z, 0.26, 0.34, P, volets=(f_ in ('-y', '-x')))
            I.bloc('Cor%d' % e, sx + 0.03, sy + 0.03, 0.03, 0, 0, z1 + (e + 1) * he - 0.02, P['mur2'], bev=0.008)
        if n <= 3:
            I.toit('Toit', 0, 0, H, sx, sy, 0.62, P['toit'], P['toit2'], P['mur2'], faite='Y', debord=0.12, rangs=6, tuile=0.21)
            B.cheminee('Chem', -0.4, 0.5, H + 0.2, H + 0.72, P)
            lucarne('Luc', '+x', 0.55, -0.3, H + 0.05, P)
            if sol:
                pente = math.atan2(0.62, 0.85)
                for i in range(3):
                    d = 0.42; zz = H + 0.62 * (1 - d / 0.85) + 0.04
                    I.bloc('Pan%d' % i, 0.34, 0.44, 0.03, d, -0.1 + i * 0.4, zz, P['panneau'], ry=pente, bev=0.006)
        else:
            B.toit_plat('TP', sx, sy, H, P, vert=True, acro=0.14)
            I.bloc('Edicule', 0.5, 0.45, 0.4, -0.45, 0.45, H + 0.06, P['mur2'], bev=0.02)
            I.bloc('EdT', 0.56, 0.51, 0.05, -0.45, 0.45, H + 0.46, P['beton'], bev=0.01)
            if sol: B.panneaux('Pan', 0.35, -0.15, H + 0.08, 2, 2, P, pas=0.44)
            else:
                for k in range(3): B.buisson('Toit%d' % k, 0.45 - k * 0.3, -0.55, r=0.12)
        B.buisson('Pied1', sx / 2 + 0.12, -0.72, r=0.12); B.buisson('Pied2', 0.6, -sy / 2 - 0.12, r=0.1)
    return f

PAL_IMMEUBLE = [dict(mur='F2E6CE', base='CDBFA6', toit='5A6478', volet='C24A3E', porte='3F5A6A'),
                dict(mur='F2D8CC', base='C8B4A4', toit='C86A40', volet='3F7A56', porte='6E4E36'),
                dict(mur='DCE4E4', base='B8C0C0', toit='4E5868', volet='E0A63A', porte='3A3A40')]

# ======================================================================= haussmannien (2×2)
def haussmann(P, sol=False):
    S = 3.9; h0 = 0.95; he = 0.6; n = 5
    I.bloc('Socle', S + 0.1, S + 0.1, 0.08, 0, 0, 0, P['pierre'], bev=0.02)
    I.bloc('Rdc', S, S, h0, 0, 0, 0.08, P['pierre'], bev=0.02)
    z1 = 0.08 + h0; H = z1 + n * he
    I.bloc('Corps', S, S, n * he, 0, 0, z1, P['mur'], bev=0.02)
    for f, c, L, axe in B.faces_rect(S, S):
        nx, ny = I.FACES[f]
        # boutiques au rez-de-chaussée : vitrines et stores
        for i in range(4):
            t = (i + 0.5) / 4 - 0.5; x = c[0] + axe[0] * L * t; y = c[1] + axe[1] * L * t
            if f == '+x' and i == 2:
                I.porte('Porte%s' % f, f, x, y, 0.08, 0.42, 0.72, P, auvent=False)
                continue
            I.fenetre('V%s%d' % (f, i), f, x, y, 0.18, 0.62, 0.6, P, volets=False, croisillon=False)
            if f in ('+x', '-y'): B.store('S%s%d' % (f, i), f, x, y, 0.84, 0.66, P, m=P['volet'], prof=0.26)
        # étages : 6 hautes fenêtres par face, balcons filants au 2e et au 5e
        for e in range(n):
            z = z1 + e * he + 0.1
            B.rangee('E%d%s' % (e, f), f, c, L, axe, 6, z, 0.24, 0.42, P, volets=False)
            if e in (1, 4): B.balcon_fer('BF%d%s' % (e, f), f, c[0], c[1], z - 0.03, L - 0.2, P, prof=0.18)
            else:
                for i in range(6):
                    t = (i + 0.5) / 6 - 0.5
                    pp, tl = I._surface(f, c[0] + axe[0] * L * t, c[1] + axe[1] * L * t)
                    cx, cy = pp(0, 0.03); sx_, sy_ = tl(0.3, 0.06)
                    I.bloc('Gc%d%s%d' % (e, f, i), sx_, sy_, 0.14, cx, cy, z - 0.02, P['ferronnerie'], bev=0)
        I.bloc('Corn%s' % f, 0.12 if nx else L + 0.1, L + 0.1 if nx else 0.12, 0.1, c[0] + nx * 0.04, c[1] + ny * 0.04, H - 0.05, P['pierre'], bev=0.02)
        I.bloc('Band%s' % f, 0.08 if nx else L + 0.06, L + 0.06 if nx else 0.08, 0.07, c[0] + nx * 0.02, c[1] + ny * 0.02, z1 - 0.03, P['pierre'], bev=0.015)
    # le comble à la Mansart, en zinc, avec ses lucarnes
    tronc_pyramide('Mansarde', S, S, S - 0.7, S - 0.7, 0.62, H + 0.05, P['zinc'])
    tronc_pyramide('Terrasson', S - 0.7, S - 0.7, S - 1.3, S - 1.3, 0.22, H + 0.67, P['zinc'])
    for f, c, L, axe in B.faces_rect(S, S):
        nx, ny = I.FACES[f]
        for i in range(5):
            t = (i + 0.5) / 5 - 0.5
            x = c[0] - nx * 0.2 + axe[0] * L * 0.85 * t; y = c[1] - ny * 0.2 + axe[1] * L * 0.85 * t
            I.bloc('Luc%s%d' % (f, i), 0.3 if nx else 0.32, 0.32 if nx else 0.3, 0.36, x, y, H + 0.12, P['mur'], bev=0.02)
            I.prisme('LucT%s%d' % (f, i), [(-0.2, 0), (0.2, 0), (0, 0.14)], 0.34, 'X' if nx else 'Y', P['zinc'], x=x, y=y, z=H + 0.48)
            I.fenetre('LucF%s%d' % (f, i), f, x + nx * 0.15, y + ny * 0.15, H + 0.18, 0.16, 0.22, P, volets=False)
    for x, y in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2), (0, -1.25), (0, 1.25)):
        B.cheminee('Ch%.1f%.1f' % (x, y), x, y, H + 0.5, H + 1.25, P, l=0.3)
    for i, (x, y) in enumerate(((2.25, -1.3), (2.25, 0.0), (2.25, 1.3), (-1.3, -2.25), (0.0, -2.25))):
        I.arbre('Arb%d' % i, x, y, h=1.3, r=0.36)

PAL_HAUSSMANN = [dict(mur='F2E6CC', pierre='E2D4B6', volet='3F6A56', porte='3A3A40', zinc='7C8896'),
                 dict(mur='F0E0C8', pierre='DCCBAA', volet='8A2E3A', porte='5A3A28', zinc='8A94A0'),
                 dict(mur='F4ECDC', pierre='E6DCC8', volet='2F4A6E', porte='2F4A6E', zinc='6E7A88')]

TYPES = [
    ('fr_chalet', chalet, PAL_CHALET, True, 4),
    ('fr_colombage', colombage, PAL_COLOMBAGE, True, 4),
    ('fr_plate', plate, PAL_PLATE, True, 4),
    ('maison_ouvrier', ouvrier, PAL_OUVRIER, False, 4),
    ('immeuble_2', immeuble(2), PAL_IMMEUBLE, True, 4),
    ('immeuble_3', immeuble(3), PAL_IMMEUBLE, True, 4),
    ('immeuble_4', immeuble(4), PAL_IMMEUBLE, True, 3),
    ('immeuble_5', immeuble(5), PAL_IMMEUBLE, True, 3),
    ('immeuble_6', immeuble(6), PAL_IMMEUBLE, True, 3),
    ('fr_haussmann', haussmann, PAL_HAUSSMANN, False, 3),
]

def etapes(quoi=''):
    """Une étape par (type, variante) : pour conv.fond."""
    Q = [q for q in quoi.split(',') if q]
    out = []
    for cle, f, pals, a_sol, k in TYPES:
        if Q and cle not in Q: continue
        for sol in ((False, True) if a_sol else (False,)):
            def e(cle=cle, f=f, pals=pals, sol=sol, k=k):
                I.scene(); random.seed(7)
                K.debut('COL_' + cle)
                P = B.Pal(cle, B.couleurs_derivees(pals[0])); f(P, sol)
                return B.rendre(cle + ('_s' if sol else ''), P, pals, n_vues=4, k=k, dossier=OUTD)
            out.append(e)
    return out
