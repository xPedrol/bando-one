# Trata as cenas como filme diapositivo dos anos 80: menos saturação, preto levantado e quente, branco creme.
import cv2,glob,os,sys,numpy as np
if __name__=="__main__": O,D=sys.argv[1],sys.argv[2]
x=np.linspace(0,1,256)
s=x*.82+.18*(x*x*(3-2*x)); luts=[np.clip(lo+(hi-lo)*s**g,0,1)*255 for lo,hi,g in ((.052,.80,1.10),(.066,.925,1.0),(.088,.985,.93))]  # B,G,R
luts=np.stack(luts,1).round().astype(np.uint8)
def grade(b,sat=.70):
    f=b.astype(np.float32); y=(f@np.array([.114,.587,.299],np.float32))[...,None]; q=np.clip(y+(f-y)*sat,0,255).astype(np.uint8)
    return cv2.LUT(q,luts[None])
if __name__=='__main__':
    print('preto',grade(np.zeros((1,1,3),np.uint8))[0,0][::-1],'branco',grade(np.full((1,1,3),255,np.uint8))[0,0][::-1])
    n=0
    for f in glob.glob(O+'/**/*.webp',recursive=True):
        r=os.path.relpath(f,O)
        if 'gasto' in r: continue
        a=cv2.imread(f,-1); g=grade(a[...,:3],.85 if 'bando' in r else .70)
        if a.shape[2]==4: g=np.dstack([g,a[...,3]])
        os.makedirs(os.path.dirname(D+'/'+r) or '.',exist_ok=True); cv2.imwrite(D+'/'+r,g,[cv2.IMWRITE_WEBP_QUALITY,84]); n+=1
    print(n)
    # mesma conta para os filmes, em forma de cubo de cor
    with open(os.path.dirname(os.path.abspath(__file__))+'/filme.cube','w') as c:
        c.write('LUT_3D_SIZE 33\n'); v=np.linspace(0,255,33).round().astype(np.uint8)
        for b in v:
            R=np.stack([np.full(33*33,b),np.repeat(v,33),np.tile(v,33)],1)[None].astype(np.uint8); G=grade(R)[0]/255
            for p in G: c.write('%.5f %.5f %.5f\n'%(p[2],p[1],p[0]))
