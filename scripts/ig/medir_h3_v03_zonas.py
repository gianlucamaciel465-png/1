# H3 v03 (Roma doc 21): cuello y hombro derecho en las zonas que marcó Roma, SIN excluir croma: G−(R+B)/2 ≥ −3.
# Máscara: lum > 60 y B−R > −3 (fuera la madera cálida). Además: color del estampado (cursiva celeste y letras azul marino) v02 → v03.
import subprocess, numpy as np, json
from PIL import Image
D="/home/user/1/TRABAJO/jornada4/ig29/hist/"
W,H=1080,1920
Z={0:{"cuello":(400,620,650,700),"hombro":(900,730,990,770)},40:{"cuello":(380,400,700,440),"hombro":(870,470,960,560)},
   75:{"cuello":(380,455,700,525),"hombro":(900,590,960,650)},149:{"cuello":(380,455,700,525),"hombro":(900,590,960,650)}}
def fr(v,k):
    b=subprocess.run(["ffmpeg","-v","error","-i",D+f"historias/ROCCE_IG_29_HISTORIA_3_REVELACION_{v}.mp4","-vf",f"select=eq(n\\,{k})","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(H,W,3)
res={}
for k,zz in Z.items():
    A,B=fr("v02",k),fr("v03",k)
    for nm,(x0,y0,x1,y1) in zz.items():
        for v,f in (("v02",A),("v03",B)):
            x=f[y0:y1,x0:x1].astype(np.float32); r,g,b=x[...,0],x[...,1],x[...,2]; lum=0.2126*r+0.7152*g+0.0722*b
            m=(lum>60)&(b-r>-3)
            res.setdefault(f"c{k}_{nm}",{})[v]=dict(G=round(float((g-(r+b)/2)[m].mean()),2), BR=round(float((b-r)[m].mean()),2), px=int(m.sum()), px_azul=int(((b-r>15)&(lum>60)).sum()))
    xa=A.astype(np.float32); r,g,b=xa[...,0],xa[...,1],xa[...,2]; lum=0.2126*r+0.7152*g+0.0722*b; ch=(xa.max(2)-xa.min(2))/np.maximum(xa.max(2),1)
    nav=(lum<100)&(ch>0.3)&(b>r); nav[:420]=0; nav[:, :150]=0; nav[:, 950:]=0   # letras de ROCCÉ (sin la madera de los costados)
    fil=np.convolve(nav.sum(1).astype(np.float32),np.ones(9)/9,"same"); pk=int(fil.argmax()); th=0.2*fil[pk]; yb=pk
    while yb<H-1 and fil[yb+1]>th: yb+=1
    cel=(g-r>15)&(b-r>35)&(ch>0.25); cel[:yb]=0; cel[1060:]=0   # cursiva: debajo de ROCCÉ (arriba están el cuello y el hombro)
    res[f"c{k}_estampado"]={"cursiva_desde_y":int(yb),"cursiva_v02":xa[cel].mean(0).round(1).tolist(),"cursiva_v03":B.astype(np.float32)[cel].mean(0).round(1).tolist(),"cursiva_px":int(cel.sum()),
                          "letras_v02":xa[nav].mean(0).round(1).tolist(),"letras_v03":B.astype(np.float32)[nav].mean(0).round(1).tolist(),"letras_px":int(nav.sum())}
    if k in (0,75): Image.fromarray(np.hstack([A,B])[380:1100]).resize((1080,360)).save(f"/tmp/claude-0/-home-user/6afea3a5-92a4-5f67-a069-041d77369805/scratchpad/h3_v02_v03_c{k}_zona.jpg",quality=88)
json.dump(res,open(D+"guia/H3_v03_zonas.json","w"),indent=1); print(json.dumps(res))
