"""Cây thông Noel 3D vẽ bằng ký tự.
Cài đặt:  pip install pygame numpy
Phím:     R = chạy lại, Space = tạm dừng, Esc = thoát
"""
import numpy as np
import pygame

W, H = 900, 760
CW, CH = 5, 7                      # kích thước 1 ô ký tự (nhỏ hơn = mịn hơn)
COLS, ROWS = W // CW, H // CH
CHARS = "#%&@8WM0"
rng = np.random.default_rng(7)
SPEED = 2.5                        # tốc độ xuất hiện
SPIN = 0.698                       # tốc độ xoay (radian/giây), ~9 giây một vòng

parts = []                         # (điểm, màu, lúc bắt đầu, thời gian mọc, tâm phóng)


def add(p, color, t0, dur=0.4, anchor=None, shade=0.25):
    p = np.asarray(p, float)
    c = np.array(color, float) * rng.uniform(1 - shade, 1 + shade, (len(p), 1))
    delay = np.full(len(p), float(t0))
    parts.append((p, np.clip(c, 0, 255), delay, dur, anchor))


def radius(y):                     # bán kính tán cây theo độ cao y (0..3)
    tier = (y * 2.6) % 1
    return (3.0 - y) * 0.34 * (1.12 - 0.24 * tier) + 0.03


def ring(y, a, r):
    return np.stack([r * np.cos(a), y, r * np.sin(a)], axis=1)


def sphere(center, r, n):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return np.array(center) + v * r, v


# 1) Tán lá mọc từ dưới lên
n = 26000
y = 3 * (1 - np.sqrt(rng.random(n)))
a = rng.random(n) * 2 * np.pi
r = radius(y) * rng.uniform(0.7, 0.97, n)
add(ring(y, a, r), (35, 150, 60), 0, shade=0.45)
parts[-1] = (*parts[-1][:2], 0.3 + y * 0.75, 0.5, None)

# 2) Nền tuyết
n = 7000
rr, a = 1.85 * np.sqrt(rng.random(n)), rng.random(n) * 2 * np.pi
add(ring(rng.uniform(-0.12, -0.04, n), a, rr), (170, 185, 200), 2.6, 0.8, (0, -0.08, 0), 0.15)

# 3) Ngôi sao 5 cánh trên đỉnh
pts = []
while len(pts) < 700:
    x, yy = rng.uniform(-0.22, 0.22, 2)
    ang = (np.arctan2(x, yy) % (2 * np.pi / 5)) / (np.pi / 5)
    t = ang if ang < 1 else 2 - ang            # 0 = đầu cánh, 1 = khe
    if np.hypot(x, yy) < 0.22 - 0.125 * t:
        pts.append((x, 3.1 + yy, rng.uniform(-0.04, 0.04)))
add(pts, (255, 205, 50), 2.7, 0.5, (0, 3.1, 0), 0.15)

# 4) Dải ruy băng đỏ xoắn ốc (vẽ dần)
n = 6000
s = np.linspace(0, 1, n)
y = 0.25 + 2.5 * s + rng.uniform(-0.022, 0.022, n)
a = s * 2 * np.pi * 5.5
add(ring(y, a, radius(0.25 + 2.5 * s) + 0.1), (225, 45, 40), 0, shade=0.2)
parts[-1] = (*parts[-1][:2], 3.6 + s * 2.0, 0.25, None)

# 5) Hộp quà: (góc, bán kính, cỡ, cao, màu hộp, màu nơ)
gifts = [(20, 1.35, .34, .34, (205, 45, 40), (240, 190, 60)),
         (65, 1.25, .30, .26, (40, 80, 200), (235, 200, 70)),
         (112, 1.35, .32, .36, (45, 140, 70), (230, 180, 50)),
         (158, 1.30, .26, .38, (110, 60, 170), (240, 200, 80)),
         (245, 1.30, .32, .28, (200, 60, 50), (230, 230, 230)),
         (315, 1.35, .30, .32, (40, 110, 190), (230, 90, 90))]
for i, (deg, dist, w, h, col, bow) in enumerate(gifts):
    cx, cz = (dist + .1) * np.cos(np.radians(deg)), (dist + .1) * np.sin(np.radians(deg))
    p = rng.uniform(-0.5, 0.5, (1600, 3))
    face = rng.integers(0, 3, len(p))
    p[np.arange(len(p)), face] = np.where(rng.random(len(p)) < 0.5, -0.5, 0.5)
    stripe = (np.abs(p[:, 0]) < 0.09) | (np.abs(p[:, 2]) < 0.09)
    q = p * (w, h, w) + (cx, h / 2, cz)
    t0, anchor = 4.0 + i * 0.35, (cx, 0, cz)
    add(q[~stripe], col, t0, 0.45, anchor)
    add(q[stripe], bow, t0, 0.45, anchor)
    for dx in (-0.06, 0.06):
        add(sphere((cx + dx, h + 0.04, cz), 0.055, 90)[0], bow, t0 + 0.2, 0.3, anchor)

# 6) Quả châu xuất hiện lần lượt
colors = [(225, 45, 45), (240, 185, 40), (50, 110, 230),
          (235, 110, 160), (215, 220, 230), (240, 120, 35)]
count = 85
for i in range(count):
    yy = 0.15 + 2.5 * (1 - np.sqrt((i * 0.754878) % 1 * 0.97))
    a = i * 0.569840 * 2 * np.pi
    c = (1.1 * radius(yy) * np.cos(a), yy, 1.1 * radius(yy) * np.sin(a))
    p, v = sphere(c, rng.uniform(0.1, 0.125), 420)
    light = 0.55 + 0.65 * np.clip(v @ (-0.4, 0.6, 0.7), 0, 1)
    t0 = 6.0 + rng.random() * 6.0
    add(p, colors[i % 6], t0, 0.35, c, 0.08)
    col = parts[-1][1]
    col[:] = np.clip(col * light[:, None], 0, 255)
    col[light > 1.13] = 255            # đốm sáng phản chiếu

# Gộp tất cả thành mảng lớn
P = np.concatenate([x[0] for x in parts])
C = np.concatenate([x[1] for x in parts])
T = np.concatenate([x[2] for x in parts])
D = np.concatenate([np.full(len(x[0]), x[3]) for x in parts])
A = np.concatenate([x[0] if x[4] is None else np.tile(x[4], (len(x[0]), 1)) for x in parts])
G = rng.integers(0, len(CHARS), len(P))
PHASE = rng.random(len(P)) * 6.28


def render(t):
    """Trả về danh sách (ký tự, màu, vị trí) của khung hình tại giây t."""
    k = np.clip((t * SPEED - T) / D, 0, 1)
    on = k > 0
    k = k[on]
    grow = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2        # nảy nhẹ
    p = A[on] + (P[on] - A[on]) * grow[:, None]

    yaw = t * SPIN                                             # xoay liên tục
    cy, sy = np.cos(yaw), np.sin(yaw)
    x = p[:, 0] * cy - p[:, 2] * sy
    z = p[:, 0] * sy + p[:, 2] * cy
    y = p[:, 1] - 1.30
    tilt = 0.24                                               # nhìn hơi từ trên
    y2 = y * np.cos(tilt) - z * np.sin(tilt)
    z2 = y * np.sin(tilt) + z * np.cos(tilt)

    persp = 7.0 / (7.0 - z2)
    col = ((W / 2 + x * persp * 165) // CW).astype(int)
    row = ((H / 2 - y2 * persp * 165) // CH).astype(int)
    ok = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS)

    order = np.argsort(z2[ok])                                # xa trước, gần sau
    idx = np.flatnonzero(ok)[order]
    cell = row[idx] * COLS + col[idx]
    _, first = np.unique(cell[::-1], return_index=True)       # giữ điểm gần nhất
    keep = idx[len(idx) - 1 - first]

    bright = np.clip(0.8 + 0.22 * z2[keep], 0.45, 1.15)
    bright *= 1 + 0.18 * np.sin(t * 4 + PHASE[on][keep])      # lấp lánh
    rgb = np.clip(C[on][keep] * bright[:, None], 0, 255).astype(int) // 16 * 16
    return zip(G[on][keep], map(tuple, rgb.tolist()),
               zip((col[keep] * CW).tolist(), (row[keep] * CH).tolist()))


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Christmas Tree")
    font = pygame.font.SysFont("consolas,couriernew,monospace", 9, bold=True)
    cache, clock = {}, pygame.time.Clock()
    snow = rng.random((420, 3)) * (W, H, 1)
    t, paused = 0.0, False

    while True:
        dt = clock.tick(30) / 1000
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t = 0.0
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                paused = not paused
        if not paused:
            t += dt
            snow[:, 1] = (snow[:, 1] + dt * (12 + 30 * snow[:, 2])) % H

        screen.fill((3, 4, 8))
        for sx, sy_, s in snow:
            g = int(90 + 140 * s)
            screen.fill((g, g, g), (int(sx + 6 * np.sin(t + s * 20)), int(sy_), 1 + int(s > 0.7), 1 + int(s > 0.7)))

        for ch, color, pos in render(t):
            key = (int(ch), color)
            if key not in cache:
                cache[key] = font.render(CHARS[key[0]], True, color)
            screen.blit(cache[key], pos)
        pygame.display.flip()


if __name__ == "__main__":
    main()
