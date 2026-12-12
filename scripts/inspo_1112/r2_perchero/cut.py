import sys
from rembg import remove, new_session
from PIL import Image
s=new_session('isnet-general-use')
for n in sys.argv[1:]:
    im=Image.open(f'/tmp/w/r2/{n}.png').convert('RGB')
    m=remove(im, session=s, only_mask=True)
    m.save(f'/tmp/w/r2/{n}_mask.png')
    print(n, m.size, flush=True)
