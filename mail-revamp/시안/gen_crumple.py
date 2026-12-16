"""구겨진 자국 겹침 그림(투명 PNG, 2배 크기).

원리: 종이를 구기면 접힌 선마다 '산'이나 '골'이 생긴다. 접힌 선 하나를 |거리| 모양의 텐트로 보고,
가까운 곳에만 영향을 주도록 가우스 창을 곱해 여러 개를 더하면 구겨진 면(작은 평면 조각들)이 된다.
그 높이로 왼쪽 위 조명(모든 화면 공통 광원)을 비춰 밝은 면은 흰색, 그늘 면은 갈색으로 칠한다.
- 날카로운 산등성이는 섬유가 꺾여 하얗게 일어난다(응력 백화).
- 골에는 손때와 먼지가 조금 낀다(구석 어둠). 낡음 정도는 약 25%.
메일에서는 칸(td)의 배경 그림으로 깔아, 밑의 종이 타일이 비쳐 보이게 한다.
"""
import numpy as np
from PIL import Image, ImageFilter

L = np.array([-0.52, -0.62, 0.59]); L /= np.linalg.norm(L)


def field(W, H, centers, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    h = np.zeros((H, W))
    for cx, cy, R, n, amp in centers:
        for i in range(n):
            big = i < n * .2
            r = R * (rng.uniform(.3, .6) if big else rng.uniform(.06, .22))
            c0 = cx + rng.normal() * R * .45
            c1 = cy + rng.normal() * R * .45
            t = rng.random() * np.pi
            d = (x - c0) * np.cos(t) + (y - c1) * np.sin(t)
            w = np.exp(-((x - c0) ** 2 + (y - c1) ** 2) / (2 * r * r))
            a = rng.choice([-1, 1]) * rng.uniform(.5, 1.0) * amp * (1.0 if big else .55)
            h += a * w * np.abs(d)
    # 산등성이를 아주 조금 둥글게(종이는 칼날처럼 접히지 않음)
    k = np.exp(-np.arange(-4, 5) ** 2 / (2 * .65 ** 2)); k /= k.sum()
    hb = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), 1, h)
    hb = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, hb)
    return hb


def shade_rgba(h, mask, k_hi=1.0, k_lo=1.0, slope=1.0):
    hy, hx = np.gradient(h * slope)
    n = np.dstack([-hx, -hy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    s = (n @ L) - L[2]
    lap = np.abs(np.gradient(hx, axis=1) + np.gradient(hy, axis=0))
    ridge = np.clip((lap - .006) * 26, 0, 1)                  # 꺾인 곳: 하얗게 일어난 섬유
    cav = np.clip(-(np.gradient(hx, axis=1) + np.gradient(hy, axis=0)) * 9, 0, 1)  # 오목한 곳: 먼지
    hi = np.clip(s, 0, None) * 3.4 * k_hi * mask
    lo = np.clip(-s, 0, None) * 2.9 * k_lo * mask
    wr = ridge * .30 * mask
    du = cav * .10 * mask
    H, W = h.shape
    out = np.zeros((H, W, 4))
    # 밝은 쪽(흰)과 어두운 쪽(갈색)을 하나의 색+투명도로 합친다
    a_hi = np.clip(hi + wr, 0, .42)
    a_lo = np.clip(lo + du, 0, .30)
    alpha = np.clip(a_hi + a_lo, 0, .42)
    wgt = a_hi / (a_hi + a_lo + 1e-6)
    col = wgt[..., None] * np.array([255, 253, 246]) + (1 - wgt[..., None]) * np.array([92, 70, 46])
    out[..., :3] = col
    out[..., 3] = alpha * 255
    return out


def save(a, path):
    # 색을 줄이면(256색) 투명도에 띠가 생기므로 RGBA 그대로 저장
    Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').save(path, optimize=True)


def radial(W, H, cx, cy, r0, r1):
    y, x = np.mgrid[0:H, 0:W]
    d = np.hypot(x - cx, y - cy)
    t = np.clip((r1 - d) / (r1 - r0), 0, 1)
    return t * t * (3 - 2 * t)


# 1) 편지지 오른쪽 위 모서리: 봉투에서 꺼낼 때 잡혀 구겨진 곳 (600x230 표시)
W, H = 1200, 460
h = field(W, H, [(1100, 70, 230, 90, .030), (1170, 25, 120, 40, .040)], 3)
save(shade_rgba(h, radial(W, H, 1200, 0, 60, 440)), 'img/crumple-tr.png')

# 2) 편지지 왼쪽 아래 모서리: 손에 쥐고 읽던 곳, 더 많이 구겨지고 손때 (600x260 표시)
W, H = 1200, 720
h = field(W, H, [(120, 620, 340, 110, .028), (40, 690, 160, 46, .038)], 7)
save(shade_rgba(h, radial(W, H, 0, 720, 90, 680), k_lo=1.1), 'img/crumple-bl.png')

# 3) 편지지 오른쪽 가장자리 한가운데: 접힌 채 눌린 작은 주름 (600x200 표시)
W, H = 1200, 600
h = field(W, H, [(1180, 300, 220, 60, .026)], 11)
save(shade_rgba(h, radial(W, H, 1200, 300, 60, 290), .9, .9), 'img/crumple-r.png')

# 4) 봉투 전체: 우편 배달 중 생긴 약한 구김 + 오른쪽 아래 모서리 꺾임 (600x292 표시)
W, H = 1200, 584
h = field(W, H, [(600, 292, 700, 120, .014), (1140, 530, 240, 60, .040), (60, 40, 180, 40, .030)], 21)
m = np.clip(.55 + radial(W, H, 1200, 584, 60, 460) * .9 + radial(W, H, 0, 0, 40, 300) * .6, 0, 1)
save(shade_rgba(h, m, .9, .85), 'img/env-crumple.png')
print('crumple ok')
