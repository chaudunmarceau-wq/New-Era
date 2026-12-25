# prod_ponts.py (v205) — un pont de pierre tout simple, par travées d'une case, dans l'axe y (d'une rive à l'autre).
#   po_arche : une travée au-dessus de l'eau (une arche) · po_culee : l'appui sur la berge, deux bornes de chaque côté
import bpy, bmesh, math, random, os
import ne_atelier as A, ne_kit as K, ne_illustre as I, ne_bati as B, prod_commerces as C
from prod_ameliorations import T
OUTD = os.path.join(os.path.dirname(A.OUT), 'illustre')
L, W, H = 2.2, 2.2, 0.78          # une case, la largeur du pont, la hauteur sous la chaussée
def mats(): return T('ponp', 'F3E6C8'), T('ponf', 'CDB88E'), T('pong', 'A3A19C'), T('pons', 'EDE3CB'), T('pontO', '4E5A60')
def tablier(p, f, g, s, L=2.27):
    I.bloc('Ch', 1.5, L, 0.04, 0, 0, 0.0, g, bev=0)                                             # la chaussée
    for k in (1, -1):
        I.bloc('Tr%d' % k, 0.28, L, 0.09, k * .88, 0, 0.0, s, bev=0)                            # les trottoirs
        I.bloc('Pa%d' % k, 0.13, L, 0.26, k * 1.05, 0, 0.0, p, bev=0); I.bloc('Pc%d' % k, 0.19, L, 0.06, k * 1.05, 0, 0.26, f, bev=0)     # le parapet et son couronnement
def arche(P):
    p, f, g, s, o = mats(); tablier(p, f, g, s); n = 20; R = 0.8
    # le mur percé d'une arche surbaissée
    pts = [(-L / 2, -H), (-R, -H)] + [(-math.cos(i * math.pi / n) * R, -H + math.sin(i * math.pi / n) * .56) for i in range(1, n)] + [(R, -H), (L / 2, -H), (L / 2, 0.02), (-L / 2, 0.02)]
    I.prisme('Mu', pts, W - .12, 'X', p)
    ar = [(-math.cos(i * math.pi / 20) * (R + .1), -H + math.sin(i * math.pi / 20) * .66) for i in range(21)] + [(-math.cos(i * math.pi / 20) * R, -H + math.sin(i * math.pi / 20) * .56) for i in range(20, -1, -1)]
    I.prisme('Arc', ar, 0.06, 'X', f, x=W / 2 - .04)          # le bandeau de l'arche
    for k in (1, -1): I.bloc('Pi%d' % k, 0.14, 0.32, H, W / 2 - .02, k * (L / 2 - .16), -H, f, bev=0.02)
def culee(P):
    p, f, g, s, o = mats(); tablier(p, f, g, s)
    I.bloc('Mu', W - .1, L, 0.2, 0, 0, -0.18, p, bev=0)
    for k in (1, -1): I.bloc('Bo%d' % k, 0.3, 0.3, 0.46, k * 1.02, 0, 0.0, p, bev=0.03); I.bloc('Bc%d' % k, 0.38, 0.38, 0.08, k * 1.02, 0, 0.46, f, bev=0.02)
def etapes():
    out = []
    for cle, fn in (('po_arche', arche), ('po_culee', culee)):
        def e(cle=cle, fn=fn):
            I.scene(); random.seed(5); K.debut('COL_' + cle); P = B.Pal(cle, B.couleurs_derivees(C.cpal())); fn(P); bpy.context.view_layer.update()
            return list(I.rendre_vues(cle, n_vues=1, k=4, dossier=OUTD))
        out.append(e)
    return out
