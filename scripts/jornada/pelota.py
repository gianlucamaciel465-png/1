# Detecta la pelota del saque (amarilla) cuadro a cuadro en el clip 1 de J30-A, en el original y en el limpio.
# Uso: python3 pelota.py ORIGINAL.mp4 LIMPIO.mp4 C0 C1
import sys, subprocess, numpy as np, cv2
W, H = 1080, 1920
def leer(src, c0, c1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-frames:v", str(c1), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[c0:c1]
def buscar(f, roi=(420, 480, 800, 900)):
    x0, y0, x1, y1 = roi
    a = f[y0:y1, x0:x1].astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    m = ((R > 140) & (G > 150) & (B < 120) & (G > R - 40) & (G - B > 70)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    out = [(int(cen[i][0] + x0), int(cen[i][1] + y0), int(st[i][4])) for i in range(1, n) if 3 <= st[i][4] <= 300]
    return out
if __name__ == "__main__":
    o, l, c0, c1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    A, B = leer(o, c0, c1), leer(l, c0, c1)
    for k in range(len(A)):
        print(c0 + k, round((c0 + k) / 30, 3), "orig", buscar(A[k]), "limpio", buscar(B[k]))
