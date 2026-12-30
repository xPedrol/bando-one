# Recorte do dançarino pela própria parede: onde o fundo é claro e conhecido, a transparência sai da conta I = a.F + (1-a).B, sem halo no cabelo.
import cv2,json,sys,numpy as np
from filme import grade
V='v1/cenas/danca/'; D=sys.argv[1]; P=json.load(open(V+'pos.json')); novo=list(P)
H,W=810,1440
for i in range(48):
    I=cv2.imread(f'{V}{i:03d}.webp').astype(np.float32); p=cv2.imread(f'{V}p{i:03d}.webp',-1); x,y,w,h=P[i]; h,w=p.shape[:2]
    A=np.zeros((H,W),np.float32); A[y:y+h,x:x+w]=p[...,3]/255.
    # fica só a maior mancha: some a sujeira de parede que vinha junto
    n,l,st,_=cv2.connectedComponentsWithStats((A>.35).astype(np.uint8)); k=1+np.argmax(st[1:,4]); perto=cv2.dilate((l==k).astype(np.uint8),np.ones((41,41),np.uint8)); A*=perto
    corpo=cv2.dilate((A>.02).astype(np.uint8),np.ones((37,37),np.uint8)); ok=(1-corpo).astype(np.float32)[...,None]
    B=np.zeros_like(I); peso=np.zeros((H,W,1),np.float32)
    for s in (12,30,80):
        k2=(cv2.GaussianBlur(I*ok,(0,0),s)); q=cv2.GaussianBlur(ok,(0,0),s)[...,None]; est=k2/np.maximum(q,1e-4); r=np.clip(q*6,0,1)*(1-peso); B+=est*r; peso+=r
    B=np.where(ok>0,I,B/np.maximum(peso,1e-3)); B=cv2.GaussianBlur(B,(0,0),1.2)
    parede=(B.min(2)>150).astype(np.float32); parede=cv2.GaussianBlur(cv2.erode(parede,np.ones((9,9))),(0,0),6)      # só vale contra a parede clara
    dif=np.clip((B-I)/np.maximum(B-14,1),0,1); chave=dif.max(2); chave=np.clip((chave-.07)/.72,0,1)*perto                 # quanto a parede foi encoberta
    miolo=cv2.erode((A>.9).astype(np.uint8),np.ones((9,9),np.uint8)); miolo=cv2.GaussianBlur(miolo.astype(np.float32),(0,0),2)
    a1=np.maximum(chave,miolo); a2=np.clip((A-.12)/.8,0,1); a=a1*parede+a2*(1-parede); a[a<.03]=0
    F=(I-(1-a[...,None])*B)/np.maximum(a[...,None],.06); F=np.clip(F,0,255); F=np.where(a[...,None]>.97,I,F)
    # a cor da borda vem de dentro do corpo: nada da parede sobra no contorno
    dentro=cv2.erode(((A>.95)&(a>.95)).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32)[...,None]; C=np.zeros_like(I); fal=np.ones((H,W,1),np.float32)
    for s in (3,7,16,40):
        q=cv2.GaussianBlur(dentro,(0,0),s)[...,None]; e=cv2.GaussianBlur(I*dentro,(0,0),s)/np.maximum(q,1e-5); r_=np.clip(q*8,0,1)*fal; C+=e*r_; fal=fal-r_
    C=C/np.maximum(1-fal,1e-3); lim_=C.max(2,keepdims=True)*1.12+6; F=np.where(dentro>0,F,np.where(F.max(2,keepdims=True)>lim_,C,F)); mb=cv2.GaussianBlur(1-dentro[...,0],(0,0),1.5)[...,None]*.7; F=F*(1-mb)+C*mb; F=np.clip(F,0,255)
    ys0=np.where(A>.35)[0]; cab=ys0.min()+int((ys0.max()-ys0.min())*.27); junto=cv2.GaussianBlur(cv2.dilate((A>.12).astype(np.float32),np.ones((7,7))),(0,0),1.5); junto[:cab]=1; a=a*np.clip(junto,0,1); a[a<.03]=0
    ys,xs=np.where(a>.03); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; novo[i]=[int(x0),int(y0),int(x1-x0),int(y1-y0)]
    g=grade(F.astype(np.uint8)); cv2.imwrite(f'{D}/p{i:03d}.webp',np.dstack([g,(a*255).round().astype(np.uint8)])[y0:y1,x0:x1],[cv2.IMWRITE_WEBP_QUALITY,88])
    if i in (4,12,20,24,33,40):
        c=slice(max(0,y0-10),y0+300); m=(x0+x1)//2; e=slice(max(0,m-190),max(0,m-190)+380); f=np.zeros((310,380,3)); t=np.full((H,W,3),(18,24,31),np.float32); o=(t*(1-a[...,None])+grade(F.astype(np.uint8)).astype(np.float32)*a[...,None]); q=o[c,e]; f[:q.shape[0],:q.shape[1]]=q; cv2.imwrite(f'o/c{i}.png',f)
json.dump(novo,open(D+'/pos.json','w'))
cv2.imwrite('o/rec2.jpg',np.hstack([cv2.imread(f'o/c{i}.png') for i in (4,12,20,24,33,40)]))
