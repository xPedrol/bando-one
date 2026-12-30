# "Bando" em letra de vagão: barras grossas, cantos quebrados, seta, sombra em bloco
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
E=3   # escala interna
def pol(m,pts): cv2.fillPoly(m,[np.round(np.array(pts,float)*16).astype(np.int32)],255,cv2.LINE_AA,4)
def curva(pts,n=14):
    P=np.array(pts,float); m=len(P); o=[]
    for i in range(m):
        a,b,c,d=P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
# caixa ~ 300 x 340 por letra, y para baixo. cada letra: (cheios, vazados)
L={
'B':([[(8,18),(70,-6),(118,8),(120,330),(96,352),(30,346),(44,300),(40,70),(0,62)],
      curva([(84,0),(170,-10),(240,22),(258,80),(232,132),(196,154),(120,166),(80,120)]),
      curva([(84,150),(180,136),(262,168),(296,238),(270,312),(190,350),(84,348),(70,250)])],
     [curva([(118,62),(160,58),(186,76),(180,100),(150,112),(118,112)]),curva([(120,212),(172,206),(206,230),(198,264),(160,284),(120,284)])]),
'A':([[(96,4),(210,-10),(232,30),(300,322),(318,352),(214,346),(158,120),(150,120),(112,300),(128,340),(60,356),(-34,330),(-10,300),(8,296)],
      [(60,196),(236,186),(250,250),(48,262)]],
     [[(140,132),(166,128),(178,186),(126,190)]]),
'N':([[(0,30),(60,-4),(120,6),(116,342),(40,352),(-8,334),(18,296),(22,84)],
      [(60,-2),(136,4),(262,250),(256,346),(192,352),(96,170)],
      [(190,48),(196,8),(180,10),(236,-66),(306,-4),(284,2),(288,320),(300,350),(214,350),(196,300)]],[]),
'D':([[(0,22),(66,-8),(124,4),(122,344),(40,352),(0,340),(28,298),(28,76)],
      curva([(90,-6),(190,-4),(270,52),(302,150),(286,256),(222,332),(96,350),(84,200)])],
     [curva([(122,82),(168,86),(204,130),(204,206),(176,254),(122,264)])]),
'O':([curva([(60,14),(150,-14),(248,10),(302,90),(306,220),(256,322),(150,354),(48,326),(-4,238),(2,96)])],
     [curva([(122,92),(170,84),(202,122),(204,210),(176,256),(130,254),(104,212),(100,128)])]),
}
POS=[('B',10,40,1.0,-3),('A',262,56,.96,2),('N',560,64,.95,-2),('D',838,38,1.02,2),('O',1112,46,1.02,-4)]
def letra(ch,x,y,s,r,W,H):
    m=np.zeros((H*E,W*E),np.uint8); v=m.copy(); a=np.radians(r); c,k=np.cos(a),np.sin(a)
    def t(P): P=(np.array(P,float)-[150,170])*s; return (np.stack([P[:,0]*c-P[:,1]*k,P[:,0]*k+P[:,1]*c],1)+[150+x,170+y])*E
    for p in L[ch][0]: pol(m,t(p))
    for p in L[ch][1]: pol(v,t(p))
    return cv2.subtract(m,v)
def elip(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def cresce(m,r): return cv2.dilate(m,elip(int(r*E)))
def mis(img,cor,a): a=a.astype(np.float32)[...,None]/255*(cor[3] if len(cor)>3 else 1); return img*(1-a)+np.array(cor[:3],np.float32)*a
def grad(H,W,pts):
    y=np.linspace(0,1,H); return np.stack([np.interp(y,[p[0] for p in pts],[p[1][i] for p in pts]) for i in range(3)],1)[:,None,:].repeat(W,1).astype(np.float32)
hexa=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
def peca(W=1500,H=460,esq=dict(fill=[(0,'#FFE23D'),(.38,'#FFB400'),(.62,'#FF6A2B'),(1,'#F0286E')],ext='#1B3FD6',ext2='#0C1E7A',cont='#0A0B14',halo='#F4F6F2'),semente=4):
    rng=np.random.default_rng(semente); ms=[letra(*p,W,H) for p in POS]; tudo=np.maximum.reduce(ms)
    dx,dy=-22,26; n=30; ext=np.zeros_like(tudo); base=cresce(tudo,5)
    for i in range(n+1): M=np.float32([[1,0,dx*E*i/n],[0,1,dy*E*i/n]]); ext=np.maximum(ext,cv2.warpAffine(base,M,(W*E,H*E)))
    halo=cresce(np.maximum(ext,base),13); halo=cv2.GaussianBlur(halo,(0,0),1.6*E)
    rgb=np.zeros((H*E,W*E,3),np.float32); al=np.zeros((H*E,W*E),np.float32)
    # névoa em volta
    nev=cv2.GaussianBlur(cresce(ext,22),(0,0),14*E).astype(np.float32)/255*.55; rgb[:]=hexa(esq['halo']); al=np.maximum(al,nev*(.6+.4*rng.random(al.shape,dtype=np.float32)))
    al=np.maximum(al,halo/255.)
    rgb=mis(rgb,hexa(esq['cont']),cresce(ext,3))
    ge=grad(H*E,W*E,[(0,hexa(esq['ext'])),(1,hexa(esq['ext2']))]); a=ext[...,None]/255.; rgb=rgb*(1-a)+ge*a
    # riscos claros no bloco
    g=grad(H*E,W*E,[(t,hexa(c)) for t,c in esq['fill']])
    # bolhas no fundo do preenchimento
    b=np.zeros((H*E,W*E),np.uint8)
    for _ in range(90):
        r=int(rng.integers(3,17)*E); cv2.circle(b,(int(rng.integers(0,W*E)),int(rng.integers(H*E*.45,H*E*.98))),r,int(rng.integers(90,200)),-1,cv2.LINE_AA)
    g=g*(1-b[...,None]/255.*.55)+np.array(hexa('#FFD12E'),np.float32)*(b[...,None]/255.*.55)
    # faixa clara no topo, borda recortada
    for m in ms:
        rgb=mis(rgb,hexa(esq['cont']),cresce(m,6)); a=m[...,None]/255.; rgb=rgb*(1-a)+g*a
        den=cv2.erode(m,elip(5*E)); up=cv2.warpAffine(den,np.float32([[1,0,4*E],[0,1,5*E]]),(W*E,H*E)); brilho=cv2.subtract(den,up); brilho=cv2.erode(brilho,elip(1)); 
        mask=np.zeros_like(brilho); yy=np.arange(H*E)[:,None]; mask=(yy<H*E*.62)*255; rgb=mis(rgb,[255,255,250,.95],np.minimum(brilho,mask.astype(np.uint8)))
        esc=cv2.warpAffine(cv2.bitwise_not(m),np.float32([[1,0,-10*E],[0,1,-9*E]]),(W*E,H*E)); so=cv2.GaussianBlur(np.minimum(m,esc),(0,0),3*E); rgb=mis(rgb,hexa('#8E1550')+[.42],np.minimum(so,m))
    # estrelas de brilho
    for x,y,r in ((228,74,30),(812,52,24),(1390,96,34)):
        s=np.zeros((H*E,W*E),np.uint8); p=[]
        for k in range(8): q=r if k%2==0 else r*.13; p.append(((x+np.sin(k*np.pi/4)*q)*E,(y-np.cos(k*np.pi/4)*q)*E))
        pol(s,p); gl=cv2.GaussianBlur(cresce(s,5),(0,0),5*E); rgb=mis(rgb,[255,255,255,.7],gl); rgb=mis(rgb,[255,255,255],s); al=np.maximum(al,s/255.)
    # escorridos curtos
    for x0,l in ((318,40),(905,56),(1290,34)):
        col=np.where(al[:,x0*E]>.9)[0]; y=col.max()-6*E; cv2.line(rgb,(x0*E,y),(x0*E,y+l*E),hexa(esq['halo']),4*E,cv2.LINE_AA); s=np.zeros((H*E,W*E),np.uint8); cv2.line(s,(x0*E,y),(x0*E,y+l*E),255,4*E,cv2.LINE_AA); al=np.maximum(al,s/255.)
    al*=1-.10*cv2.resize(rng.random((H//2,W//2),dtype=np.float32),(W*E,H*E))
    # grão de spray fora do contorno
    out=np.dstack([np.clip(rgb,0,255),np.clip(al*255,0,255)]).astype(np.uint8); return cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    o=peca(); Image.fromarray(o,'RGBA').save('faixa/bando.png'); bg=Image.new('RGBA',(1500,460),(150,135,110,255)); bg.alpha_composite(Image.fromarray(o,'RGBA')); bg.convert('RGB').save('faixa/bando_v.jpg')
