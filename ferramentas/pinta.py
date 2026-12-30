import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
im=cv2.imread('faixa/carro.png'); H,W=im.shape[:2]; seams=[0,269,705,1563,2706,3556,4304,W]; dy=[0,0,0,-23,-5,24,0]
o=np.zeros_like(im,np.float32); w=np.zeros((1,W,1),np.float32)
for i in range(7): # corrige o degrau vertical de cada trecho
    a,b=seams[i],seams[i+1]; s=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,dy[i]]]),(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); x=np.arange(W); al=np.clip(np.minimum((x-a+20)/40,(b+20-x)/40),0,1).astype(np.float32)[None,:,None]; o+=s*al; w+=al
im=np.clip(o/np.maximum(w,1e-3),0,255).astype(np.uint8)
# some com os logotipos do metrô
mk=np.zeros((H,W),np.uint8); cv2.ellipse(mk,(502,345),(104,112),0,0,360,255,-1); cv2.ellipse(mk,(2276+1514,330),(98,108),0,0,360,255,-1); im=cv2.inpaint(im,mk,5,cv2.INPAINT_TELEA); bl=cv2.GaussianBlur(im,(0,0),9); a=cv2.GaussianBlur(mk,(0,0),6)[...,None]/255.; im=(im*(1-a)+bl*a).astype(np.uint8)
rng=np.random.default_rng(2); im=im.astype(np.float32); lum=cv2.GaussianBlur(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),3)
fino=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)-lum
def cola(rgba,x,y,forca=1.):
    global im
    h,w=rgba.shape[:2]; y0=max(0,y); h=min(h,H-y); c=rgba[y0-y:h,:,:3][...,::-1].astype(np.float32); al=rgba[y0-y:h,:,3:].astype(np.float32)/255*forca; R=im[y0:y+h,x:x+w]
    l=lum[y0:y+h,x:x+w]; k=np.clip(l/135.,.34,1.5)**.72; c=c*k[...,None]*np.array([.80,.93,1.02])+fino[y0:y+h,x:x+w,None]*.55+np.maximum(l-205,0)[...,None]*.7
    ruido=cv2.resize(rng.random((h//3+1,w//3+1),dtype=np.float32),(w,h)); al=al*(1-.16*ruido[...,None]); im[y0:y+h,x:x+w]=R*(1-al)+np.clip(c,0,255)*al
def marca(txt,tam,cor,ang=0,jato=2.2):
    f=ImageFont.truetype('nm/sedgwick.ttf',tam*2); b=f.getbbox(txt); g=Image.new('L',(b[2]+120,b[3]+120),0); ImageDraw.Draw(g).text((60,40),txt,font=f,fill=255,stroke_width=max(2,tam//26)); g=g.rotate(ang,expand=True,resample=Image.BICUBIC); m=np.array(g); m=cv2.resize(m,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32)/255
    s=cv2.GaussianBlur(m,(0,0),jato); nev=cv2.GaussianBlur(m,(0,0),9)*.5*(rng.random(m.shape)>.55); a=np.clip(np.maximum(s*1.25,nev),0,1); return np.dstack([np.full(m.shape,c) for c in cor]+[a*255]).astype(np.float32)
A=(20,20,26); cola(marca('Kilo 9',150,A,6),292,170); cola(marca('Dona',150,(196,28,60),-5),330,560)
cola(marca('Fuá',190,(24,60,190),7),3600,150); cola(marca('Lince',150,A,3),3560,590); cola(marca('71',150,(240,240,236),-6),4010,640)
cola(marca('Bando',170,A,4),800,560); cola(marca('Zé 90',150,(24,60,190),-4),2960,590)
p=np.array(Image.open('faixa/bando.png')); cola(p,1462,H-462)
im=np.clip(im,0,255).astype(np.uint8)
# fecha as bordas pretas de cima e de baixo, que o olho de peixe deixou
g=im.max(2); vao=np.zeros(W,bool); vao[:60]=1; vao[-60:]=1
for x in range(W):
    c=np.where(g[H-190:H,x]>26)[0]
    if len(c) and not vao[x]:
        y=H-190+c.max()-5
        for k in range(y,H): im[k,x]=im[y,x]*max(.12,1-(k-y)/70)
    c=np.where(g[:120,x]>40)[0]
    if len(c) and 330<x<4290:
        y=c.min()+5; im[:y,x]=im[y,x]
im=cv2.resize(im,(4096,int(H*4096/W)),interpolation=cv2.INTER_AREA); W=4096
cv2.imwrite('faixa/trem.png',im); cv2.imwrite('E:/bando/cenas/trem.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); from ret2 import quadros; cv2.imwrite('E:/bando/cenas/tunel.webp',quadros()[100],[cv2.IMWRITE_WEBP_QUALITY,86]); print(im.shape); v=cv2.resize(im,None,fx=.7,fy=.7); h=v.shape[1]//2; cv2.imwrite('faixa/trem_v.jpg',np.vstack([v[:,:h],v[:,h:2*h]]))
