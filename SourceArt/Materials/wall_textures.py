# Tileable 50 x 50 cm textures for the brick and cement wall blocks (base colour, normal, roughness).
# python -I wall_textures.py  ->  T_Brick_{BC,N,R}.png, T_Concrete_{BC,N,R}.png next to this file.
import os
import numpy as np
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
S = 1024                      # pixels per 50 cm tile
PX_CM = S / 50.0
rng = np.random.default_rng(7)


def tile_noise(size, cells, octaves=4, persistence=0.5):
    """Tileable value noise in [0, 1]."""
    out = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        n = cells * (2 ** o)
        g = rng.random((n, n))
        x = np.linspace(0, n, size, endpoint=False)
        i0 = np.floor(x).astype(int)
        f = x - i0
        f = f * f * (3 - 2 * f)
        i1 = (i0 + 1) % n
        a = g[np.ix_(i0, i0)] * (1 - f)[None, :] + g[np.ix_(i0, i1)] * f[None, :]
        b = g[np.ix_(i1, i0)] * (1 - f)[None, :] + g[np.ix_(i1, i1)] * f[None, :]
        out += amp * (a * (1 - f)[:, None] + b * f[:, None])
        total += amp
        amp *= persistence
    return out / total


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def save(name, arr):
    Image.fromarray(arr).save(os.path.join(OUT, name))


def srgb(hexc):
    h = hexc.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


# ------------------------------------------------------------------ brick: 2 bricks x 8 courses per tile
def brick():
    rows, per_row, mortar = 8, 2, 1.0 * PX_CM
    rh, bw = S / rows, S / per_row
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    row = np.floor(yy / rh).astype(int)
    shift = (row % 2) * bw / 2
    xs = (xx + shift) % S
    col = np.floor(xs / bw).astype(int)
    fx, fy = xs - col * bw, yy - row * rh
    edge = np.minimum.reduce([fx, bw - fx, fy, rh - fy])            # distance to the brick edge (px)
    is_brick = edge > mortar / 2
    bevel = np.clip((edge - mortar / 2) / (0.6 * PX_CM), 0, 1)
    # per-brick colour
    ids = row * per_row + (col % per_row)
    pal = np.array([srgb(c) for c in ('#8f3b28', '#a3472f', '#7e3322', '#9a4a34', '#b0573a', '#86402e', '#6f2d20')])
    pick = rng.integers(0, len(pal), rows * per_row)
    tint = rng.uniform(0.85, 1.12, rows * per_row)
    base = pal[pick[ids]] * tint[ids][..., None]
    n1 = tile_noise(S, 8, 5)
    n2 = tile_noise(S, 32, 3)
    base = base * (0.82 + 0.3 * n1[..., None]) * (0.92 + 0.12 * n2[..., None])
    soot = tile_noise(S, 2, 3)
    base *= (0.85 + 0.2 * soot[..., None])
    mortar_c = srgb('#b9b1a3') * (0.85 + 0.25 * tile_noise(S, 24, 3)[..., None])
    bc = np.where(is_brick[..., None], base, mortar_c)
    height = np.where(is_brick, 0.6 + 0.4 * bevel + 0.08 * (n2 - 0.5), 0.15 * tile_noise(S, 40, 2))
    rough = np.where(is_brick, 0.78 + 0.15 * n2, 0.95)
    save('T_Brick_BC.png', np.clip(bc, 0, 255).astype(np.uint8))
    save('T_Brick_N.png', normal_from_height(height, 6.0))
    save('T_Brick_R.png', (np.clip(rough, 0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------ concrete: cast block with chamfered edges and pores
def concrete():
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    edge = np.minimum.reduce([xx, S - 1 - xx, yy, S - 1 - yy])
    cham = np.clip(edge / (1.2 * PX_CM), 0, 1)
    n1 = tile_noise(S, 3, 5)
    n2 = tile_noise(S, 20, 4)
    n3 = tile_noise(S, 96, 2)
    base = srgb('#9a968e') * (0.86 + 0.2 * n1[..., None]) * (0.94 + 0.1 * n2[..., None]) * (0.96 + 0.06 * n3[..., None])
    # formwork bands and a couple of tie holes per block face
    band = 0.97 + 0.03 * np.cos(yy / S * 2 * np.pi * 4)
    base *= band[..., None]
    pores = (n3 > 0.82).astype(float) * (n2 > 0.5)
    holes = np.zeros((S, S))
    for cx, cy in ((0.25, 0.5), (0.75, 0.5)):
        d = np.hypot(xx - cx * S, yy - cy * S)
        holes = np.maximum(holes, np.clip(1 - d / (0.9 * PX_CM), 0, 1))
    base *= (1 - 0.35 * pores[..., None]) * (1 - 0.55 * holes[..., None])
    base *= (0.8 + 0.2 * cham[..., None])
    height = 0.5 * cham + 0.05 * n2 - 0.2 * pores - 0.4 * holes
    rough = 0.82 + 0.12 * n2
    save('T_Concrete_BC.png', np.clip(base, 0, 255).astype(np.uint8))
    save('T_Concrete_N.png', normal_from_height(height, 4.0))
    save('T_Concrete_R.png', (np.clip(rough, 0, 1) * 255).astype(np.uint8))


def planks():
    """Oak floor boards, 200 x 200 cm tile, boards 20 cm wide running along X."""
    px = S / 200.0
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    rows = 10
    rh = S / rows
    row = np.floor(yy / rh).astype(int)
    offs = rng.random(rows) * S
    lens = rng.choice([0.5, 1.0], rows) * S
    xs = (xx + offs[row]) % S
    seg = np.floor(xs / lens[row]).astype(int)
    fx = xs - seg * lens[row]
    fy = yy - row * rh
    gap = (np.minimum(fx, lens[row] - fx) < 0.25 * px) | (np.minimum(fy, rh - fy) < 0.25 * px)
    board_id = row * 7 + seg
    pal = np.array([srgb(c) for c in ('#7a4e2c', '#8b5a33', '#6e4426', '#93633a', '#805230')])
    tint = rng.uniform(0.88, 1.1, rows * 7)
    base = pal[board_id % len(pal)] * tint[board_id][..., None]
    grain = tile_noise(S, 4, 4)
    streak = 0.5 + 0.5 * np.sin((yy / rh) * 40.0 + grain * 12.0)
    base = base * (0.85 + 0.15 * streak[..., None]) * (0.9 + 0.15 * tile_noise(S, 16, 3)[..., None])
    base = np.where(gap[..., None], base * 0.35, base)
    height = np.where(gap, 0.0, 0.6 + 0.05 * streak)
    rough = np.where(gap, 0.95, 0.55 + 0.2 * grain)
    save('T_Planks_BC.png', np.clip(base, 0, 255).astype(np.uint8))
    save('T_Planks_N.png', normal_from_height(height, 3.0))
    save('T_Planks_R.png', (np.clip(rough, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    brick()
    concrete()
    planks()
    print('ok')
