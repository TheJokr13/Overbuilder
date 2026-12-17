# Draws a white five-point star with soft edges into T_Icon_Star.png (tinted in UMG).
import math, struct, zlib

N = 256
SS = 4  # supersampling per axis


def star_poly(cx, cy, r_out, r_in):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def inside(x, y, poly):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


poly = star_poly(N / 2, N / 2 + 10, N * 0.47, N * 0.2)
rows = []
for py in range(N):
    row = bytearray([0])
    for px in range(N):
        hits = sum(inside(px + (sx + 0.5) / SS, py + (sy + 0.5) / SS, poly) for sx in range(SS) for sy in range(SS))
        a = round(255 * hits / (SS * SS))
        row += bytes((255, 255, 255, a))
    rows.append(bytes(row))
raw = b''.join(rows)


def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)


png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
open('T_Icon_Star.png', 'wb').write(png)
print('ok', len(png))
