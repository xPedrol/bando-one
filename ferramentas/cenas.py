import cv2,numpy as np,json,sys,os
from concurrent.futures import ThreadPoolExecutor
OUT='E:/bando/cenas/'; Wd,Hd=1600,900
def le(v,idx):
    c=cv2.VideoCapture(v); d={}; m=max(idx); s=set(idx); i=0
    while i<=m:
        ok=c.grab()
        if not ok: break
        if i in s: d[i]=c.retrieve()[1]
        i+=1
    return d
def nivel(f,ganho=1.,gama=1.,sat=1.,rgb=(1,1,1),preto=0.):
    x=f.astype(np.float32)/255; x=np.clip((x-preto)/(1-preto)*ganho,0,None)*np.array(rgb[::-1],np.float32); x=np.clip(x,0,None)**gama; l=x.mean(2,keepdims=True); x=l+(x-l)*sat; x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x); return np.clip(x*255,0,255)
def salva(n,im,q=74): cv2.imwrite(OUT+n,np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def recorte(n,rgb,a,q=72,meta=None):
    m=a>10; ys,xs=np.where(m)
    if len(xs)<60: return None
    x0,x1,y0,y1=max(0,xs.min()-2),min(a.shape[1],xs.max()+3),max(0,ys.min()-2),min(a.shape[0],ys.max()+3); salva(n,np.dstack([rgb,a])[y0:y1,x0:x1],q); return [int(x0),int(y0),int(x1-x0),int(y1-y0)]
def skate():
    os.makedirs(OUT+'skate',exist_ok=True); fps=23.976; a1,a2=round(1.2*fps),round(8.7*fps); g=dict(ganho=1.5,gama=.92,sat=1.12,rgb=(1.05,1.0,.93),preto=.02)
    med=le('v/1370.mp4',list(range(0,600,13))); pl=np.median(np.stack([cv2.resize(x,(Wd,Hd),interpolation=cv2.INTER_AREA) for x in med.values()]),0).astype(np.uint8); salva('skate/fundo.webp',nivel(pl,**g),82); L=cv2.GaussianBlur(cv2.cvtColor(pl,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2)
    idx=[(a1+k,f'a/sk1/{k:04d}.png') for k in range(0,96,2)]+[(a2+k,f'a/sk2/{k:04d}.png') for k in range(0,100,2)]; fr=le('v/1370.mp4',[i for i,_ in idx]); P=nivel(pl,**g)
    def um(t):
        n,(i,ap)=t; f=cv2.resize(fr[i],(Wd,Hd),interpolation=cv2.INTER_AREA); a=cv2.resize(cv2.imread(ap,0),(Wd,Hd)).astype(np.float32)/255; a=np.clip((a-.08)/.84,0,1)
        l=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2); sh=np.clip((1-l/np.maximum(L,6)-.16)/.55,0,1)*.86; b=(np.maximum(sh,a)>.25).astype(np.uint8); b=cv2.dilate(b,np.ones((9,9))); k,lab=cv2.connectedComponents(b)
        if a.max()>.5:
            bons=np.unique(lab[a>.5]); sh*=np.isin(lab,bons[bons>0])
        else: sh*=0
        al=a+(1-a)*sh; rgb=nivel(f,**g)*a[...,None]/np.maximum(al,1e-3)[...,None]; return recorte(f'skate/{n:03d}.webp',rgb,al*255,72)
    with ThreadPoolExecutor(8) as ex: m=list(ex.map(um,enumerate(idx)))
    json.dump(m,open(OUT+'skate/pos.json','w')); print('skate',len(m))
def muro():
    os.makedirs(OUT+'muro',exist_ok=True); fps=24; a0=round(.6*fps); med=le('v/326.mp4',list(range(0,208,7))); pl=np.median(np.stack([cv2.resize(x,(Wd,Hd),interpolation=cv2.INTER_AREA) for x in med.values()]),0).astype(np.uint8); g=dict(ganho=.98,gama=1.06,sat=.96); salva('muro/fundo.webp',nivel(pl,**g),80)
    n=len(os.listdir('a/muro')); fr=le('v/326.mp4',[a0+k for k in range(n)]); L=cv2.GaussianBlur(cv2.cvtColor(pl,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),3)
    def um(k):
        f=cv2.resize(fr[a0+k],(Wd,Hd),interpolation=cv2.INTER_AREA); a=cv2.resize(cv2.imread(f'a/muro/{k:04d}.png',0),(Wd,Hd)).astype(np.float32)/255; a=np.clip((a-.08)/.84,0,1); l=cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),3); sh=np.clip((1-l/np.maximum(L,6)-.1)/.6,0,1)*.8; sh[:680]=0
        if a.max()>.5: xs=np.where((a>.5).any(0))[0]; x=np.arange(Wd); sh*=((x>xs.min()-60)&(x<xs.max()+60))[None]
        else: sh*=0
        al=a+(1-a)*sh; return recorte(f'muro/{k//2:03d}.webp',nivel(f,**g)*a[...,None]/np.maximum(al,1e-3)[...,None],al*255,72)
    with ThreadPoolExecutor(8) as ex: m=list(ex.map(um,range(0,n,2)))
    json.dump(m,open(OUT+'muro/pos.json','w')); print('muro',len(m))
def seq(nome,vid,t0,dur,passo,afim,g,q=70,W=1440,H=810):
    os.makedirs(OUT+nome,exist_ok=True); fps=cv2.VideoCapture(vid).get(5); i0=round(t0*fps); ks=list(range(0,int(dur*fps),passo)); fr=le(vid,[i0+k for k in ks])
    def um(t):
        n,k=t
        if i0+k not in fr: return None
        f=nivel(cv2.resize(fr[i0+k],(W,H),interpolation=cv2.INTER_AREA),**g); salva(f'{nome}/{n:03d}.webp',f,q)
        if k>=afim: return None
        a=cv2.resize(cv2.imread(f'a/{nome}/{i0+k:04d}.png',0),(W,H)).astype(np.float32); return recorte(f'{nome}/p{n:03d}.webp',f,np.clip((a-20)*1.1,0,255),66)
    with ThreadPoolExecutor(8) as ex: m=list(ex.map(um,enumerate(ks)))
    json.dump(m,open(OUT+nome+'/pos.json','w')); print(nome,len(m),fps)
{'skate':skate,'muro':muro,'danca':lambda:seq('danca','v/449.mp4',.6,22.6,4,190,dict(ganho=1.04,gama=1.0,sat=1.08,preto=.03)),'radio':lambda:seq('radio','v/453.mp4',0,7.4,4,9999,dict(ganho=1.0,gama=1.04,sat=1.06))}[sys.argv[1]]()
