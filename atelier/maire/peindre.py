# effet peint léger (Kuwahara) + grain, sur chaque couche, en gardant la transparence
import cv2, numpy as np
from PIL import Image
def kuwahara(im, r):
    f=im.astype(np.float32); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); k=r+1
    best=None; out=None
    for ax,ay in ((0,0),(r,0),(0,r),(r,r)):
        m=cv2.blur(f,(k,k),anchor=(ax,ay)); mg=cv2.blur(g,(k,k),anchor=(ax,ay)); v=cv2.blur(g*g,(k,k),anchor=(ax,ay))-mg*mg
        if best is None: best,out=v,m
        else:
            w=v<best; best=np.where(w,v,best); out=np.where(w[...,None],m,out)
    return out
def peindre(src,dst,larg):
    a=np.array(Image.open(src).convert('RGBA')); al=a[...,3]; rgb=a[...,:3][...,::-1].copy()
    # couleur etendue sous les bords pour eviter un lisere
    vide=(al<250).astype(np.uint8)
    rgb=cv2.inpaint(cv2.resize(rgb,None,fx=.5,fy=.5),cv2.resize(vide,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA) if False else rgb
    p=kuwahara(rgb,6); mix=.62*p+.38*rgb.astype(np.float32)
    rng=np.random.default_rng(4); h,w=al.shape
    n=cv2.resize(rng.normal(0,1,(h//7,w//16)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    n+=.6*cv2.resize(rng.normal(0,1,(h//3,w//5)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    mix=np.clip(mix*(1+.018*n[...,None]),0,255)
    m=np.where(al[...,None]>235,mix,rgb.astype(np.float32)).astype(np.uint8)
    o=np.dstack([m[...,::-1],al]); im=Image.fromarray(o)
    # alpha premultiplie pour une reduction propre
    f=np.asarray(im).astype(np.float32); f[...,:3]*=f[...,3:]/255
    H=round(larg*h/w); q=cv2.resize(f,(larg,H),interpolation=cv2.INTER_AREA); A=np.maximum(q[...,3:],1e-3); q[...,:3]=np.clip(q[...,:3]*255/A,0,255)
    Image.fromarray(q.round().astype(np.uint8)).save(dst)
if __name__=='__main__':
    for k in ('corps','tete','yeux','bouche'): peindre(k+'.png','p_'+k+'.png',640)
    c=Image.new('RGB',(1280,700),'#7FA96A')
    for i,L in enumerate((('corps','tete'),('corps','tete','yeux','bouche'))):
        for k in L:
            im=Image.open('p_'+k+'.png'); c.paste(im,(i*640,0),im)
    c.save('apercu.png')
