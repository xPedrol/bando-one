# recorta pessoas: rvm.py video.mp4 saida_dir ini dur [ratio] -> pasta com alpha PNG numerado (todos os quadros)
import sys,os,cv2,numpy as np,onnxruntime as ort
v,out,ini,dur=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); ratio=float(sys.argv[5]) if len(sys.argv)>5 else .4
os.makedirs(out,exist_ok=True); so=ort.SessionOptions(); so.intra_op_num_threads=3
s=ort.InferenceSession('rvm.onnx',so,providers=['CPUExecutionProvider']); c=cv2.VideoCapture(v); fps=c.get(5); a,b=round(ini*fps),round((ini+dur)*fps)
rec=[np.zeros([1,1,1,1],np.float32)]*4; i=0; pre=max(0,a-12)
c.set(1,pre); i=pre
while i<b:
    ok,f=c.read()
    if not ok: break
    x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255
    fg,ph,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([ratio],np.float32)})
    if i>=a: cv2.imwrite(f'{out}/{i-a:04d}.png',(ph[0,0]*255).astype(np.uint8))
    i+=1
print(out,i-a,'quadros',fps)
