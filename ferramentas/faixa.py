from ret2 import *
import sys
F=float(sys.argv[1]) if len(sys.argv)>1 else 750; S=480; XM=2.4; YM=.92
fs=quadros(); m=mapa(f=F,yaw=2.4,S=S,XM=XM,Y0=-YM,Y1=YM)
g=lambda x: np.tan(np.arctan(x)*820/F)
seg=[(29,.10,.60),(34,-.56,.26),(38,-.62,.95),(0,-.95,1.10),(14,-.55,1.0),(26,-1.03,.33),(29,-.37,.10)]
R={i:cv2.remap(fs[i],*m,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT).astype(np.float32) for i in {s[0] for s in seg}}
FE=22; tot=sum(int((g(b)-g(a))*S) for _,a,b in seg); H=R[0].shape[0]; out=np.zeros((H,tot,3),np.float32); w=np.zeros((1,tot,1),np.float32); x=0; seams=[]
for i,a,b in seg:
    n=int((g(b)-g(a))*S); x0=int((g(a)+XM)*S); r=R[i]
    idx=np.arange(-FE,n+FE); src=np.clip(x0+idx,0,r.shape[1]-1); al=np.clip(np.minimum((idx+FE)/(2*FE),(n+FE-idx)/(2*FE)),0,1).astype(np.float32)[None,:,None]
    dst=(x+idx)%tot; out[:,dst]+=r[:,src]*al; w[:,dst]+=al; x+=n; seams.append(x)
out=np.clip(out/np.maximum(w,1e-3),0,255).astype(np.uint8); print(out.shape,seams); cv2.imwrite('faixa/carro.png',out)
v=out.copy(); [cv2.line(v,(s,0),(s,30),(0,255,0),3) for s in seams]; h=tot//2; cv2.imwrite('faixa/carro_v.jpg',np.vstack([v[:,:h],v[:,h:h*2]]))
