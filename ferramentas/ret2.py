import cv2,numpy as np
S=360
def mapa(f=820,yaw=4.0,roll=0.0,S=S,XM=1.9,Y0=-1.05,Y1=1.05):
    X,Y=np.meshgrid(np.arange(-XM,XM,1/S),np.arange(Y0,Y1,1/S)); a=np.radians(roll); X,Y=X*np.cos(a)-Y*np.sin(a),X*np.sin(a)+Y*np.cos(a)
    b=np.radians(yaw); x=X*np.cos(b)-np.sin(b); z=X*np.sin(b)+np.cos(b); y=Y
    R=np.hypot(x,y); th=np.arctan2(R,z); k=np.where(R>1e-6,f*th/np.maximum(R,1e-6),f)
    return (x*k+960).astype(np.float32),(y*k+540).astype(np.float32)
def quadros():
    c=cv2.VideoCapture('v/4431.mp4'); fs=[]
    while 1:
        ok,f=c.read()
        if not ok: return fs
        fs.append(f)
