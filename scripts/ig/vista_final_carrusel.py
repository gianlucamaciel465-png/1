# Vista a 360 px y hashes del carrusel, decodificando los archivos finales (Roma doc 17, cambio 1).
import subprocess, numpy as np, hashlib, os
from PIL import Image, ImageDraw
C="/home/user/1/TRABAJO/jornada4/ig29/carrusel_v02/"; C3="/home/user/1/TRABAJO/jornada4/ig29/carrusel_v03_L05/"
W,H=1080,1350
def frames(p, ks):
    sel="+".join(f"eq(n\\,{k})" for k in ks)
    b=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf",f"select='{sel}'","-vsync","0","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fr=np.frombuffer(b,np.uint8).reshape(-1,H,W,3); assert len(fr)==len(ks),(p,len(fr)); return fr
def nf(p): return int(subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v","-show_entries","stream=nb_read_frames","-of","csv=p=0",p],capture_output=True,text=True).stdout)
filas=[("L01",C+"ROCCE_FEED_ANTES_DE_PAGAR_01_v02.mp4",[0,45,89]),("L03",C+"ROCCE_FEED_ANTES_DE_PAGAR_03_v02.mp4",[0,26,51,52,103]),
       ("L04",C+"ROCCE_FEED_ANTES_DE_PAGAR_04_v02.mp4",[0,35,69,70,139]),("L05 v03",C3+"ROCCE_FEED_ANTES_DE_PAGAR_05_v03.mp4",[0,43,44,89])]
tiles=[]; cnt={}
for nm,p,ks in filas:
    cnt[nm]=nf(p)
    for k,f in zip(ks,frames(p,ks)): tiles.append((f"{nm} · c{k}",f))
for nm,p in (("L02",C+"ROCCE_FEED_ANTES_DE_PAGAR_02_v02.png"),("L06",C+"ROCCE_FEED_ANTES_DE_PAGAR_06_v02.png")):
    tiles.append((nm,np.asarray(Image.open(p).convert("RGB"))))
cols=6; tw,th=360,450; rows=(len(tiles)+cols-1)//cols
sheet=Image.new("RGB",(cols*tw,rows*(th+26)),(24,24,24)); d=ImageDraw.Draw(sheet)
for i,(lab,f) in enumerate(tiles):
    x=(i%cols)*tw; y=(i//cols)*(th+26)
    sheet.paste(Image.fromarray(f).resize((tw,th),Image.LANCZOS),(x,y+26)); d.text((x+6,y+6),lab,fill=(255,255,255))
sheet.save(C+"carrusel_final_360.jpg",quality=84)
lines=[f"cuadros decodificados: {cnt}"]
for p in sorted(os.listdir(C)):
    if p.startswith("ROCCE_FEED"):
        lines.append(f"{hashlib.sha256(open(C+p,'rb').read()).hexdigest()}  {p}  {os.path.getsize(C+p)} B")
p="ROCCE_FEED_ANTES_DE_PAGAR_05_v03.mp4"; lines.append(f"{hashlib.sha256(open(C3+p,'rb').read()).hexdigest()}  {p}  {os.path.getsize(C3+p)} B  (carrusel_v03_L05/)")
open(C+"SHA256_carrusel.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
