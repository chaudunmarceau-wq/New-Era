# réduit les rendus k = 24 en masques k = 6 (classe majoritaire, lumière moyenne, bord adouci) et prépare les entrées de gens-ne
import json, sys, io, base64, zipfile, os
import numpy as np
from PIL import Image
CL = np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,0,1],[0,1,1]], np.float32)
def lin(a): return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def srgb(a): return np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a,1e-6),1/2.4)-.055)
def reduire(im, m, F=4):
    w, h, ax, ay, k = m[:5]; a = np.asarray(im.convert('RGBA')).astype(np.float32)/255
    # marge pour tomber juste
    W, H = -(-w//F)*F, -(-h//F)*F; b = np.zeros((H, W, 4), np.float32); b[:h, :w] = a; c = lin(b[..., :3]); al = b[..., 3]
    mx = c.max(-1); on = c > .5*mx[..., None]; cl = np.full((H, W), 6)
    for i, v in enumerate(CL): cl[(on == v.astype(bool)).all(-1)] = i
    cl[(mx < .1)] = 6; cl[al < .5] = -1
    n = lambda x: x.reshape(H//F, F, W//F, F).transpose(0, 2, 1, 3).reshape(H//F, W//F, F*F)
    C, V = n(cl), n(mx); cov = (C >= 0).mean(-1)
    # l'encre compte un peu plus : les yeux restent lisibles
    votes = np.stack([(C == i).sum(-1) * (1.25 if i == 6 else 1) for i in range(7)], -1); g = votes.argmax(-1)
    out = np.zeros((H//F, W//F, 4), np.float32)
    s = (C == g[..., None]); v = (V * s).sum(-1) / np.maximum(1, s.sum(-1))
    for i in range(6): out[g == i, :3] = v[g == i, None] * CL[i]
    out[g == 6, 0] = .02
    out[..., :3] = srgb(out[..., :3]); out[..., 3] = cov
    return Image.fromarray(np.clip(out*255+.5, 0, 255).astype(np.uint8), 'RGBA'), [W//F, H//F, round(ax/F, 2), round(ay/F, 2), k//F]
def uri(im, **kw): b = io.BytesIO(); im.save(b, 'WEBP', method=6, **kw); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def tout(zp):
    z = zipfile.ZipFile(zp); idx = json.loads(z.read('index.json')); D, I = {}, {}
    for k, m in idx.items():
        im = Image.open(io.BytesIO(z.read(k + '.png'))).convert('RGBA')
        if k.startswith(('v_police', 'v_benne')): im = im.resize((round(m[0]*2/3), round(m[1]*2/3)), Image.LANCZOS); D[k] = [im.width, im.height, round(m[2]*2/3, 2), round(m[3]*2/3, 2), 6, uri(im, quality=92)]; I[k] = im
        else: r, mm = reduire(im, m); D[k] = mm + [uri(r, lossless=True, exact=True)]; I[k] = r
    return D, I
if __name__ == '__main__':
    D, I = tout(sys.argv[1]); json.dump(D, open(sys.argv[2], 'w')); print(len(D), sum(len(v[5]) for v in D.values()))
    # aperçu recoloré comme dans le jeu
    HX = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
    def ton(c):
        C = HX(c); d = np.array([22, 26, 48.]); f = np.array([255, 250, 235.]); g = np.array([255, 248, 225.]); return np.array([C+(d-C)*.5, C+(d-C)*.22, C, C+(f-C)*.2, C+(g-C)*.42])
    def col(im, cols):
        a = np.asarray(im).astype(np.float32); c = lin(a[..., :3]/255); mx = c.max(-1); on = c > .5*mx[..., None]; o = np.zeros(a.shape, np.float32); o[..., 3] = a[..., 3]; o[..., :3] = (26, 24, 34)
        t = np.clip((mx-.24)/.76, 0, 1)*4
        for i, v in enumerate(CL):
            s = (on == v.astype(bool)).all(-1) & (mx >= .1); L = ton(cols[i])
            for q in range(3): o[..., q][s] = np.interp(t[s], range(5), L[:, q])
        return Image.fromarray(o.astype(np.uint8), 'RGBA')
    ks = [k for k in D]; S = 3; W = Image.new('RGB', (1800, 1500), (150, 190, 110)); x = y = hh = 0; import random; random.seed(2)
    for k in ks:
        if k.startswith(('v_police', 'v_benne')): i = I[k]; i = i.resize((i.width*2, i.height*2))
        elif k[0] == 'v': i = col(I[k], [random.choice(['#C8443C', '#4F7FB8', '#EDEDE8', '#5E8A5A']), '#A8AEB4', '#2E4A62', '#FFF4C8', '#E8433A', '#888888']); i = i.resize((i.width*2, i.height*2), Image.LANCZOS)
        else: i = col(I[k], [random.choice(['#D86A5A', '#5A8AC0', '#F0C860', '#6AA878']), random.choice(['#3E5A82', '#6A5A4A', '#8A8F98']), random.choice(['#4A3222', '#C89A50', '#2A2226']), random.choice(['#F2C8A4', '#C89070', '#8A5A40']), '#3A4A6A', '#8A5A3A']); i = i.resize((i.width*S, i.height*S), Image.LANCZOS)
        if x + i.width > 1800: x = 0; y += hh + 6; hh = 0
        W.paste(i, (x, y), i); x += i.width + 6; hh = max(hh, i.height)
    W.crop((0, 0, 1800, min(1500, y + hh))).save('/tmp/gens.png')
