import sys, os
from PIL import Image, ImageDraw
d, step, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4
fs = sorted(os.listdir(d))[::step]
W, H = 480, 270
rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (W * cols, H * rows), 'black'); dr = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(os.path.join(d, f)).convert('RGB').resize((W, H))
    S.paste(im, ((i % cols) * W, (i // cols) * H)); dr.text(((i % cols) * W + 6, (i // cols) * H + 4), f, fill='yellow')
S.save(sys.argv[4] if len(sys.argv) > 4 else 'sheet.png')
