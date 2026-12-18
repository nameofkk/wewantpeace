# Stutter check for a folder of rendered frames: python3 motion-check.py <frames dir> <count> <out.npy>
# Prints "static a-b" for 5+ nearly still frames and "spike t" for a frame that jumps far more than its neighbours.
import sys, numpy as np
from PIL import Image
d = sys.argv[1]; n = int(sys.argv[2])
prev = None; out = []
for i in range(n):
    im = Image.open(f"{d}/{i:05d}.jpg").convert('L').resize((240,135), Image.BILINEAR)
    a = np.asarray(im, dtype=np.float32)
    if prev is not None: out.append(np.abs(a-prev).mean())
    else: out.append(0)
    prev = a
D = np.array(out); np.save(sys.argv[3], D)
FPS = 30
# static runs
run = []
for i in range(1, n):
    if D[i] < .3: run.append(i)
    else:
        if len(run) >= 5: print(f"static {run[0]/FPS:.2f}-{run[-1]/FPS:.2f}")
        run = []
if len(run) >= 5: print(f"static {run[0]/FPS:.2f}-{run[-1]/FPS:.2f}")
for i in range(3, n-3):
    nb = np.r_[D[i-3:i], D[i+1:i+4]].mean()
    if D[i] > 2.5 and D[i] > 3*nb: print(f"spike {i/FPS:.2f} d={D[i]:.1f} nb={nb:.1f}")
