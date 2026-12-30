from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=690,1518; f=Image.open('v1/cenas/skate/fundo.webp').convert('RGB'); import json,sys
sys.path.insert(0,'.'); P=json.load(open('v1/cenas/skate/pos.json'))
for k in (60,69,79,91,5,13,23,33,43):
    q=Image.open(f'v1/cenas/skate/{k:03d}.webp').convert('RGBA'); f.paste(q,(P[k][0],P[k][1]),q)
s=H/900; f=f.resize((int(1600*s),H)); cx=int(.47*1600*s); f=f.crop((cx-W//2,0,cx-W//2+W,H)); d=np.asarray(f).astype(float); y=np.linspace(0,1,H)[:,None,None]; d*=np.clip(.42+1.1*np.minimum(y,1-y)*1.3,0,1); im=Image.fromarray(d.astype(np.uint8)); g=ImageDraw.Draw(im)
def F(t,w): a=ImageFont.truetype('nm/franklin.ttf',t); a.set_variation_by_axes([w]); return a
g.text((W/2,190),'quinta, 14 de maio',font=F(42,600),fill='#F1E5CB',anchor='mm'); g.text((W/2,325),'2:07',font=F(250,900),fill='#F1E5CB',anchor='mm')
g.rounded_rectangle((44,H-330,W-44,H-170),28,fill='#E5A01C'); g.text((84,H-272),'Bando',font=F(40,800),fill='#1F1812',anchor='lm'); g.text((84,H-220),'3 fotos novas salvas',font=F(36,500),fill='#1F1812',anchor='lm'); im.save('chuva_tela.png')
