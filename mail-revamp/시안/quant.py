# 구운 부품 PNG를 256색으로 줄여 메일 용량을 낮춘다: python3 quant.py
# 원본은 img_raw/ 에 보관. 구김 PNG(crumple-*, env-crumple)는 투명도 띠가 생기므로 줄이지 않는다.
import os, shutil
from PIL import Image
IDS = ['strip', 'env', 'dear', 'photo', 'postcard', 'polaIL', 'printTX', 'graph', 'stampv', 'sign', 'ps']
os.makedirs('img_raw', exist_ok=True)
tot = 0
for i in IDS:
    for lang in ('en', 'ko'):
        f = f'img/{i}.{lang}.png'
        shutil.copy(f, f'img_raw/{i}.{lang}.png')
        im = Image.open(f).convert('RGBA')
        q = im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
        q.save(f, optimize=True)
        tot += os.path.getsize(f)
print('quantized', tot // 1024, 'KB')
