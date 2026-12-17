# grid.py clip sec x0 y0 x1 y1 out  -- coordinates in 1920x1080 space; draws a 20px grid with labels every 100
import sys
from PIL import Image, ImageDraw
clip, sec = sys.argv[1], float(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7]); out = sys.argv[7]
im = Image.open('frames/%s/%05d.jpg' % (clip, round(sec * 30))).convert('RGB'); k = im.size[0] / 1920
c = im.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k)))
z = 1600 / c.size[0]; c = c.resize((1600, int(c.size[1] * z))); d = ImageDraw.Draw(c)
for x in range((x0 // 20) * 20, x1, 20):
    X = (x - x0) * k * z
    if X < 0: continue
    d.line([(X, 0), (X, c.size[1])], fill=(255, 255, 0) if x % 100 == 0 else (90, 90, 0), width=1)
    if x % 100 == 0: d.text((X + 2, 2), str(x), fill='yellow')
for y in range((y0 // 20) * 20, y1, 20):
    Y = (y - y0) * k * z
    if Y < 0: continue
    d.line([(0, Y), (c.size[0], Y)], fill=(0, 255, 255) if y % 100 == 0 else (0, 90, 90), width=1)
    if y % 100 == 0: d.text((2, Y + 2), str(y), fill='cyan')
c.save(out)
