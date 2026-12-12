# máscara de persona del cuadro 4K real (rembg isnet), para corregir color solo en la remera
import sys, numpy as np
from PIL import Image
from rembg import remove, new_session
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
small = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
m = remove(small, session=new_session('isnet-general-use'), only_mask=True)
m.resize(im.size, Image.LANCZOS).save(out)
print('ok', np.asarray(m).mean())
