# Track 03 «En todo» v06: misma pieza que la v05 (cuadros decodificados del máster aprobado) y cierre re-renderizado con
# la receta común del álbum, cambiando solo la línea: «Viene con tu compra.» (Gianluca 12/12: «Con dos remeras sale 1 placa»).
# Uso: python3 t03.py ORIGEN_v05.mp4 SALIDA.mp4 [--probar]
import sys, os, subprocess, numpy as np
sys.path.insert(0, '/tmp/w/alb/scripts/album')
import comun_album as ca
from comun_album import cierre, grano, W, H, FPS
FIN_LLEGADA, N_CIERRE, K_TEXTO = 251, 78, 16      # de en_todo.py; la línea entra desde k=16 (alfa 0 antes)
src, out = sys.argv[1], sys.argv[2]
probar = '--probar' in sys.argv
NUEVA = 'Viene con tu compra.'
if not probar:
    ca.LINEAS[3] = NUEVA
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=in_color_matrix=bt709:in_range=tv',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
frames = []
n = 0
if not probar:
    enc = ca.Codificador(out, crf=16)
crudos = {}
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    k = n - FIN_LLEGADA
    if k >= K_TEXTO:
        if probar:
            viejo = grano(cierre(k, 3, desde=None), 2.0, FIN_LLEGADA + k)
            ca.LINEAS[3] = 'Viene con tu compra.'
            nuevo = grano(cierre(k, 3, desde=None), 2.0, FIN_LLEGADA + k)
            ca.LINEAS[3] = 'Viene con cada remera.'
            if k in (20, 40, 77):
                d = np.abs(viejo.astype(int) - a.astype(int))
                mse = (d.astype(float) ** 2).mean(); psnr = 10 * np.log10(255 ** 2 / mse)
                dn = np.abs(nuevo.astype(int) - viejo.astype(int)).max(axis=2)
                ys, xs = np.nonzero(dn)
                print(f'k={k} re-render viejo vs v05: PSNR {psnr:.1f} dB, max {d.max()} | cambio nuevo-viejo filas {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()}')
                from PIL import Image
                Image.fromarray(nuevo).save(f'/tmp/w/fix/t03_k{k}.png')
        else:
            a = grano(cierre(k, 3, desde=None), 2.0, FIN_LLEGADA + k)
    if not probar:
        enc.poner(a)
    n += 1
dec.wait()
print('cuadros', n)
if not probar:
    enc.p.stdin.close(); enc.p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', enc.tmp, '-i', src, '-map', '0:v', '-map', '1:a', '-c', 'copy',
                    '-t', f'{n / FPS:.6f}', '-movflags', '+faststart', '-map_metadata', '-1', out], check=True)
    os.remove(enc.tmp)
