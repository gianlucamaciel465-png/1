# L05 (Roma doc 17, cambio 2): G−(R+B)/2 ≥ −3 en las sombras de la tela. La placa de metal (y 31 px alrededor) no es tela: se excluye.
import subprocess, numpy as np, json, cv2
W,H=1080,1350
C="/home/user/1/TRABAJO/jornada4/ig29/carrusel_v02/"; C3="/home/user/1/TRABAJO/jornada4/ig29/carrusel_v03_L05/"
def frames(p, ks):
    sel="+".join(f"eq(n\\,{k})" for k in ks)
    b=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf",f"select='{sel}'","-vsync","0","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
def placa(f):
    x=f.astype(np.float32); r,g,b=x[...,0],x[...,1],x[...,2]
    cel=((b-r>25)&(g-r>15)&(0.2126*r+0.7152*g+0.0722*b>120)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(cel,8); m=np.zeros(cel.shape,np.uint8)
    if n>1:
        k=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); cnts,_=cv2.findContours((lab==k).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        cv2.fillPoly(m,[cv2.convexHull(max(cnts,key=cv2.contourArea))],1)
    return cv2.dilate(m,np.ones((45,45),np.uint8))>0
KS=[0,10,20,30,43,60,75,89]
F2=frames(C+"ROCCE_FEED_ANTES_DE_PAGAR_05_v02.mp4",KS); F3=frames(C3+"ROCCE_FEED_ANTES_DE_PAGAR_05_v03.mp4",KS)
res={}
for k,a,c in zip(KS,F2,F3):
    pl=placa(a[:1110])
    for nm,f in (("v02",a),("v03",c)):
        x=f[:1110].astype(np.float32); r,g,b=x[...,0],x[...,1],x[...,2]; lum=0.2126*r+0.7152*g+0.0722*b
        ch=(x.max(2)-x.min(2))/np.maximum(x.max(2),1)
        m=(lum>=60)&(lum<170)&(ch<0.25)&(np.abs(r-g)<14)&~pl
        res.setdefault(k,{})[nm]=[round(float((g-(r+b)/2)[m].mean()),2), round(float((b-r)[m].mean()),2), int(m.sum())]
    d=np.abs(a.astype(int)-c.astype(int)).max(2); res[k]["dif_placa_media"]=round(float(d[:1110][placa(a[:1110]) & (np.zeros_like(d[:1110],bool)|True)].mean()),2)
print(json.dumps(res))
json.dump(res, open(C3+"L05_v03_medicion.json","w"), indent=1)
