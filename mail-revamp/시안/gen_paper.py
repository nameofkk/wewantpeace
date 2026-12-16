"""편지지 질감 타일(이음매 없음): 크림색 바탕, 넓은 얼룩, 섬유, 고운 입자. 왼쪽 위 조명이라 섬유 그림자는 오른쪽 아래로."""
import numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(14)
N = 512
def wrapblur(a, r):
    t = np.tile(a, (3, 3))
    im = Image.fromarray(((t - t.min()) / (np.ptp(t) + 1e-9) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))
    b = np.asarray(im, dtype=float)[N:2 * N, N:2 * N] / 255
    return b - b.mean()
mott = wrapblur(rng.random((N, N)), 22) * 1.0 + wrapblur(rng.random((N, N)), 6) * .5
grain = rng.normal(0, 1, (N, N))
base = np.array([243, 238, 225], float)
img = np.ones((N, N, 3)) * base
img += mott[..., None] * np.array([36, 33, 28])
img += grain[..., None] * 3.0
# 종이 결(투스): 아주 작은 요철을 왼쪽 위 조명으로 비춘 명암. 손끝에 걸리는 거친 느낌
tooth = wrapblur(rng.normal(0, 1, (N, N)), .9) + wrapblur(rng.normal(0, 1, (N, N)), 2.2) * .6
ty, tx = np.gradient(tooth)
img += ((-tx * -.52 + -ty * -.62) * 260)[..., None] * np.array([1, 1, .95])
# 섬유 찌꺼기·작은 티: 드문드문 갈색 점 몇 개(반복이 티 나지 않게 적게)
for _ in range(9):
    x, y = rng.integers(2, N - 3, 2); r = rng.uniform(.6, 1.4)
    yy0, xx0 = np.mgrid[-3:4, -3:4]
    m = np.exp(-(xx0 ** 2 + yy0 ** 2) / (2 * r * r))
    img[y - 3:y + 4, x - 3:x + 4] -= m[..., None] * np.array([26, 30, 36]) * rng.uniform(.4, 1)
# 섬유: 짧은 굽은 선. 밝은 선 + 오른쪽 아래 1px 어두운 선
fib = np.zeros((N, N))
for _ in range(520):
    x, y = rng.random() * N, rng.random() * N
    a = rng.random() * np.pi; L = rng.integers(6, 22); k = (rng.random() - .5) * .25
    s = 1 if rng.random() < .6 else -1
    for i in range(L):
        a += k
        x = (x + np.cos(a)) % N; y = (y + np.sin(a)) % N
        fib[int(y), int(x)] += .55 * s
        fib[int(y + 1) % N, int(x + 1) % N] -= .25 * s
fib = np.asarray(Image.fromarray(((fib + 2) * 60).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.5)), float) / 60 - 2
img += fib[..., None] * np.array([10, 10, 9])
# 아주 옅은 체인 선(세로)과 레이드 결(가로): 항공우편 편지지 느낌
yy, xx = np.mgrid[0:N, 0:N]
img -= ((xx % 25) == 0)[..., None] * 2.2
img -= (np.sin(yy * np.pi / 2.0) > .6)[..., None] * .8
Image.fromarray(img.clip(0, 255).astype('uint8')).save('img/paper.jpg', quality=82, optimize=True)
# 봉투용(조금 더 희고 매끈한 종이)
env = np.ones((N, N, 3)) * np.array([246, 243, 235], float) + mott[..., None] * 9 + grain[..., None] * 1.6 + fib[..., None] * 4
Image.fromarray(env.clip(0, 255).astype('uint8')).save('img/envpaper.jpg', quality=82, optimize=True)
# 접힌 자국(가로 한 줄, 600x10 의 2배): 위는 밝게 들리고 아래는 그늘
W2, H2 = 1200, 20
cr = np.zeros((H2, W2, 4))
xs = np.arange(W2)
wob = (np.sin(xs / 97) * .6 + np.sin(xs / 31 + 1) * .3)
for y in range(H2):
    d = y - (9 + wob)
    hi = np.exp(-((d + 1.6) / 1.3) ** 2) * .55
    sh = np.exp(-((d - 1.8) / 2.2) ** 2) * .16
    cr[y, :, :3] = np.where(hi[:, None] > sh[:, None], 255, 80)
    cr[y, :, 3] = np.maximum(hi, sh) * 255 * (.75 + .25 * np.sin(xs / 53) ** 2)
Image.fromarray(cr.clip(0, 255).astype('uint8'), 'RGBA').save('img/crease.png', optimize=True)
# 별 바탕(어두운 우주): 드문드문, 밝기 제각각, 몇 개는 푸르게
st = np.zeros((300, 300, 3)) + np.array([5, 8, 14])
for _ in range(70):
    x, y = rng.integers(0, 300, 2); b = rng.random() ** 3
    col = np.array([200, 215, 255]) if rng.random() < .3 else np.array([235, 235, 228])
    st[y, x] = st[y, x] * (1 - b) + col * b * .9 + 10
Image.fromarray(st.clip(0, 255).astype('uint8')).save('img/stars.png', optimize=True)
print('ok')
