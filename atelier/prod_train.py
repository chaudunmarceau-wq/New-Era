# prod_train.py (v222) — le train de la bulle Transports : trois voitures blanc et bleu, comme celui de la gare
import bpy, random
import ne_kit as K, ne_illustre as I, prod_gens as G, prod_transports as PT
from prod_ameliorations import T
profil, vitre, ell = PT.profil, PT.vitre, PT.ell
def train(P):
    W, w = 0.56, 0.28; bleu = T('trBleu', '2F5FA8'); bleuF = T('trBleuF', '24497F')
    for i, x in enumerate((-2.0, 0.0, 2.0)):
        a, b = x - 0.95, x + 0.95; bout = 1 if i == 2 else -1 if i == 0 else 0
        if bout > 0: pts = [(a, .14), (a, .84), (b - .3, .84), (b - .02, .62), (b + .16, .32), (b + .16, .14)]
        elif bout < 0: pts = [(a - .16, .14), (a - .16, .32), (a + .02, .62), (a + .3, .84), (b, .84), (b, .14)]
        else: pts = [(a, .14), (a, .84), (b, .84), (b, .14)]
        profil('Tc%d' % i, pts, W, P['bl'], bev=.05); profil('Tb%d' % i, [(p, z) for p, z in ((pts[0][0] - .004, .13), (pts[0][0] - .004, .32), (pts[-1][0] + .004, .32), (pts[-1][0] + .004, .13))], W + .014, bleu, bev=.03)
        I.bloc('Tj%d' % i, 1.6, .34, .1, x, 0, .04, P['no'], bev=.02)
        for s in (1, -1):
            for q in range(4): I.bloc('Tv%d%d%d' % (i, s, q), .3, .01, .22, x - .57 - bout * .06 + q * .38, s * (w + .003), .47, P['vi'], bev=.02)
            I.bloc('Tl%d%d' % (i, s), 1.8, .011, .035, x - bout * .02, s * (w + .007), .345, P['ja'], bev=0); I.bloc('Tp%d%d' % (i, s), .16, .014, .54, x - .82 * (1 if bout >= 0 else -1), s * (w + .006), .16, bleuF, bev=.01)
        if i < 2: I.bloc('Ts%d' % i, .13, W * .84, .6, x + 1.0, 0, .18, P['no'], bev=.02)
        I.bloc('Tt%d' % i, 1.2, .3, .05, x - bout * .1, 0, .835, P['gr'], bev=.015)
    vitre('Tpa', [(3.1, -w, .36), (3.1, w, .36), (2.93, w, .62), (2.93, -w, .62)], .1, .9, .1, .95, P['vi']); vitre('Tpb', [(-3.1, -w, .36), (-3.1, w, .36), (-2.93, w, .62), (-2.93, -w, .62)], .1, .9, .1, .95, P['vi'])
    for s in (1, -1): ell('Tph%d' % s, 3.11, s * .18, .25, .02, .05, .035, P['ph'], 2); I.bloc('Tfe%d' % s, .02, .08, .05, -3.12, s * .18, .23, P['fe'], bev=.008)
def etapes():
    def e():
        I.scene(); random.seed(3); K.debut('COL_veh'); train(PT.tons()); bpy.context.view_layer.update(); I.filtre(True); r = G.vues('v_train', 6); I.filtre(False); return list(r)
    return [e]
