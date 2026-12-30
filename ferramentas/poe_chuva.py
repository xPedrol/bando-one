# quadros renderizados -> cor de filme antigo -> webp do site. Enquanto o render não acaba, repete o quadro pronto mais perto.
import cv2,os,glob
from filme import grade
D='E:/bando/cenas/chuva'; os.makedirs(D,exist_ok=True)
for p,pre in (('fh',''),('fv','v')):
    q=sorted(int(os.path.basename(f)[:3]) for f in glob.glob(p+'/*.png'))[:-1] if len(glob.glob(p+'/*.png'))<48 else list(range(48))
    if not q: continue
    for i in range(48):
        im=cv2.imread(f'{p}/{min(q,key=lambda k:abs(k-i)):03d}.png'); cv2.imwrite(f'{D}/{pre}{i:03d}.webp',grade(im,.9),[cv2.IMWRITE_WEBP_QUALITY,80])
    print(p,len(q))
