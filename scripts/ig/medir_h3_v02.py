# H3 v02 (Roma doc 17): sombras de la tela G−(R+B)/2 ≥ −3 y ≥ 20 px entre el trazo más bajo de la cursiva y la sombra de la placa (54–149).
import subprocess, numpy as np, json
from PIL import Image
D="/home/user/1/TRABAJO/jornada4/ig29/hist/"
import os
VA, VB = os.environ.get("VA", "v01"), os.environ.get("VB", "v02")
F2=D+f"historias/ROCCE_IG_29_HISTORIA_3_REVELACION_{VB}.mp4"; F1=D+f"historias/ROCCE_IG_29_HISTORIA_3_REVELACION_{VA}.mp4"
W,H=1080,1920; S="/home/user/1/TRABAJO/jornada4/ig29/hist/guia/"
alpha=np.asarray(Image.open(D+f"guia/H3_capa_placa_{VB}.png"))[...,3]
rows=np.nonzero((alpha>8).any(1))[0]; placa_top=int(rows.min())
def dec(p):
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",p,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=pr.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
res={"lila":{}, "cursiva_fondo":{}}; keep={}
for k,(a,c) in enumerate(zip(dec(F1),dec(F2))):
    for nm,f in (("v01",a),("v02",c)):
        x=f.astype(np.float32); r,g,b=x[...,0],x[...,1],x[...,2]; lum=0.2126*r+0.7152*g+0.0722*b
        mx=x.max(2); mn=x.min(2); ch=(mx-mn)/np.maximum(mx,1)
        if k%10==0 or k in (54,149):
            m=(lum>=60)&(lum<160)&(ch<0.25)&(np.abs(r-g)<14); m[:450]=0; m[1020:1290]=0
            res["lila"].setdefault(k,{})[nm]=[round(float((g-(r+b)/2)[m].mean()),2), round(float((b-r)[m].mean()),2), int(m.sum())]
        if nm=="v02" and k>=54:
            cel=(b-r>30)&(g-r>8)&(ch>0.2); cel[:700]=0; cel[placa_top:]=0; cel[:, :120]=0; cel[:, 960:]=0
            ys=np.nonzero(cel.sum(1)>3)[0]; res["cursiva_fondo"][k]=int(ys.max()) if len(ys) else None
    if k in (0,40,75,149): keep[k]=(a.copy(),c.copy())
ll=res["lila"]; cf=[v for v in res["cursiva_fondo"].values() if v]
res["resumen"]=dict(placa_sombra_desde=placa_top, cursiva_fondo_max=max(cf), aire_min=placa_top-max(cf),
  sombras_v01_G=[min(ll[k]["v01"][0] for k in ll), max(ll[k]["v01"][0] for k in ll)],
  sombras_v02_G=[min(ll[k]["v02"][0] for k in ll), max(ll[k]["v02"][0] for k in ll)],
  sombras_v01_BR=[min(ll[k]["v01"][1] for k in ll), max(ll[k]["v01"][1] for k in ll)],
  sombras_v02_BR=[min(ll[k]["v02"][1] for k in ll), max(ll[k]["v02"][1] for k in ll)])
json.dump(res, open(D+f"guia/H3_{VB}_medicion.json","w"), indent=1)
print(json.dumps(res["resumen"]))
for k,(a,c) in keep.items():
    Image.fromarray(c).save(D+f"guia/h3{VB}_c{k}_1080.jpg",quality=88)
    Image.fromarray(np.hstack([a,c])).resize((1080,960)).save(S+f"h3_{VA}_{VB}_c{k}.jpg",quality=86)
