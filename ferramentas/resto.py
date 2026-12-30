import cv2,numpy as np,json
from ret2 import *
B='E:/bando/cenas/'
# pista: apaga a marca pintada na borda
p=cv2.imread(B+'skate/fundo.webp'); m=np.zeros(p.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(188,84),(272,92),(272,130),(188,124)])],255); q=p.copy(); q[80:134,186:276]=p[86:140,86:176]; a=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.; p=(p*(1-a)+q*a).astype(np.uint8); cv2.imwrite(B+'skate/fundo.webp',p,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite('q/borda.jpg',p[40:200,60:480])
# porta: quadro 38, bem no meio da tela
f=quadros()[38]; mp=mapa(f=750,yaw=2.4,S=1000,XM=1.0,Y0=-.84,Y1=.80); r=cv2.remap(f,*mp,cv2.INTER_CUBIC); r=cv2.bilateralFilter(r,5,18,5); cv2.imwrite('q/porta.jpg',cv2.resize(r,None,fx=.5,fy=.5)); cv2.imwrite('faixa/porta.png',r)
# retângulo de luz no fim da dança
n=len(json.load(open(B+'danca/pos.json'))); R=[]
for i in range(60,n):
    g=cv2.cvtColor(cv2.imread(B+f'danca/{i:03d}.webp'),cv2.COLOR_BGR2GRAY); xs=np.where((g>90).mean(0)>.12)[0]; ys=np.where((g>90).mean(1)>.05)[0]; R.append([int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())])
print(n,R[::10],R[-1]); json.dump(R,open('q/ret.json','w'))
cv2.imwrite('q/radio.jpg',np.hstack([cv2.resize(cv2.imread(B+f'radio/{i:03d}.webp'),(720,405)) for i in (24,30,55)]))
