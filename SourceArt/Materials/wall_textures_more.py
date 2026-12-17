# More tileable 50 x 50 cm wall textures (2026-12-16 expansion): timber cladding, cut stone, plaster,
# riveted copper and carnival tiles.  python -I wall_textures_more.py  ->  T_<Name>_{BC,N,R}.png
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__name__': 'wt', '__file__': os.path.join(HERE, 'wall_textures.py')}
exec(open(os.path.join(HERE, 'wall_textures.py'), encoding='utf-8').read(), ns)
S, PX_CM, rng = ns['S'], ns['PX_CM'], ns['rng']
tile_noise, normal_from_height, save, srgb = ns['tile_noise'], ns['normal_from_height'], ns['save'], ns['srgb']


def out(name, bc, height, rough, strength):
    save('T_%s_BC.png' % name, np.clip(bc, 0, 255).astype(np.uint8))
    save('T_%s_N.png' % name, normal_from_height(height, strength))
    save('T_%s_R.png' % name, (np.clip(rough, 0, 1) * 255).astype(np.uint8))


def timber():
    """Vertical shiplap boards, 12.5 cm wide (4 per tile), painted barn red-brown."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    bw = S / 4
    col = np.floor(xx / bw).astype(int)
    fx = xx - col * bw
    lip = np.clip(fx / (1.5 * PX_CM), 0, 1)                       # shadow lip on the left of each board
    pal = np.array([srgb(c) for c in ('#7b4a2a', '#8a5632', '#71432a', '#86522f')])
    tint = rng.uniform(0.9, 1.08, 4)
    grain = tile_noise(S, 6, 4)
    streak = 0.5 + 0.5 * np.sin(xx / bw * 30 + grain * 14)
    base = pal[col % 4] * tint[col % 4][..., None]
    base = base * (0.84 + 0.16 * streak[..., None]) * (0.9 + 0.15 * tile_noise(S, 20, 3)[..., None])
    base *= (0.55 + 0.45 * lip[..., None])
    knots = tile_noise(S, 10, 2)
    base *= (1 - 0.25 * (knots > 0.8)[..., None])
    height = 0.3 + 0.6 * lip + 0.04 * streak
    rough = 0.6 + 0.25 * grain
    out('Timber', base, height, rough, 4.0)


def stone():
    """Cut ashlar: 3 courses of 25 / 16.7 cm, staggered, sandy grey with chiselled faces."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    rows = 3
    rh = S / rows
    row = np.floor(yy / rh).astype(int)
    widths = [S / 2, S / 2, S / 2]
    shift = np.array([0, S / 4, S / 8])[row]
    xs = (xx + shift) % S
    bw = S / 2
    c = np.floor(xs / bw).astype(int)
    fx, fy = xs - c * bw, yy - row * rh
    edge = np.minimum.reduce([fx, bw - fx, fy, rh - fy])
    joint = 0.8 * PX_CM
    is_stone = edge > joint
    bevel = np.clip((edge - joint) / (1.5 * PX_CM), 0, 1)
    ids = row * 2 + c % 2
    pal = np.array([srgb(h) for h in ('#b8ad97', '#a89f8c', '#c2b8a2', '#9d9482', '#b3a891', '#aaa08a')])
    base = pal[ids % 6]
    n1, n2 = tile_noise(S, 10, 5), tile_noise(S, 48, 3)
    base = base * (0.82 + 0.25 * n1[..., None]) * (0.92 + 0.12 * n2[..., None])
    mortar = srgb('#d6cfc0') * (0.85 + 0.2 * tile_noise(S, 30, 2)[..., None])
    bc = np.where(is_stone[..., None], base * (0.75 + 0.25 * bevel[..., None]), mortar)
    height = np.where(is_stone, 0.5 + 0.4 * bevel + 0.15 * (n1 - 0.5), 0.05)
    rough = np.where(is_stone, 0.8 + 0.15 * n2, 0.95)
    out('Stone', bc, height, rough, 5.0)


def plaster():
    """Soft white stucco with trowel swirls."""
    n1, n2, n3 = tile_noise(S, 4, 5), tile_noise(S, 24, 4), tile_noise(S, 80, 2)
    base = srgb('#ece6da') * (0.92 + 0.08 * n1[..., None]) * (0.96 + 0.05 * n2[..., None])
    height = 0.5 + 0.25 * n2 + 0.1 * n3
    rough = 0.88 + 0.08 * n3
    out('Plaster', base, height, rough, 2.0)


def copper():
    """Riveted copper plates (2 x 2 per tile) with a little verdigris, for steampunk builds."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    pw = S / 2
    fx, fy = xx % pw, yy % pw
    edge = np.minimum.reduce([fx, pw - fx, fy, pw - fy])
    seam = np.clip(edge / (0.8 * PX_CM), 0, 1)
    pid = (np.floor(xx / pw) + 2 * np.floor(yy / pw)).astype(int)
    tint = rng.uniform(0.88, 1.1, 4)
    n1, n2 = tile_noise(S, 6, 5), tile_noise(S, 40, 3)
    base = srgb('#b8693a') * tint[pid][..., None] * (0.8 + 0.3 * n1[..., None])
    patina = np.clip((tile_noise(S, 5, 4) - 0.62) * 4, 0, 1) * (1 - seam * 0.3)
    base = base * (1 - patina[..., None]) + srgb('#5fa38c') * patina[..., None]
    rivets = np.zeros((S, S))
    for k in range(8):
        t = (k + 0.5) / 8
        for cx, cy in ((t, 0.03), (t, 0.53), (0.03, t), (0.53, t)):
            d = np.hypot((xx - cx * S + S / 2) % S - S / 2, (yy - cy * S + S / 2) % S - S / 2)
            rivets = np.maximum(rivets, np.clip(1 - d / (0.7 * PX_CM), 0, 1))
    base = base * (0.6 + 0.4 * seam[..., None]) + rivets[..., None] * 40
    height = 0.5 * seam + 0.6 * rivets + 0.05 * n2
    rough = 0.35 + 0.3 * n2 + 0.3 * patina
    out('Copper', base, height, rough, 5.0)


def tiles():
    """Glazed carnival tiles, 12.5 cm, alternating teal / coral / cream with white grout (Mirage City)."""
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    tw = S / 4
    cx, cy = np.floor(xx / tw).astype(int), np.floor(yy / tw).astype(int)
    fx, fy = xx - cx * tw, yy - cy * tw
    edge = np.minimum.reduce([fx, tw - fx, fy, tw - fy])
    grout = edge < 0.4 * PX_CM
    bev = np.clip((edge - 0.4 * PX_CM) / (0.8 * PX_CM), 0, 1)
    pal = np.array([srgb(h) for h in ('#2bb3b1', '#f2736b', '#f6e7c8', '#f9b64e')])
    pick = (cx * 3 + cy * 5 + (cx * cy) % 3) % 4
    base = pal[pick] * (0.9 + 0.12 * tile_noise(S, 12, 3)[..., None])
    base = base * (0.8 + 0.2 * bev[..., None])
    bc = np.where(grout[..., None], srgb('#efe9df'), base)
    height = np.where(grout, 0.0, 0.5 + 0.4 * bev)
    rough = np.where(grout, 0.9, 0.18 + 0.1 * tile_noise(S, 30, 2))
    out('Tiles', bc, height, rough, 4.0)


if __name__ == '__main__':
    for f in (timber, stone, plaster, copper, tiles):
        f()
        print('done', f.__name__)
