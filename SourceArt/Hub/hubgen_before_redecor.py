# Hub workshop for Lvl_FirstPerson: a compact steampunk architect's workshop around the map table.
# Uses the Kit class from SourceArt/Sites/sitegen.py (exec'd first). Units metres, floor at z = 0,
# interior x -9..9, y -7..7; the map board (8.36 x 5.34 m) sits on a table at the origin.
# The floor itself is the BP_Ground actor in Unreal (so building still works); this mesh is everything else.
# Run: blender -b --factory-startup --python run_hub.py -- [--preview prefix]
import math

W2, D2, H = 9.0, 7.0, 7.0          # interior half-width (X), half-depth (Y), wall height
T = 0.5                            # wall thickness
RIDGE = 9.6
BOARD = 0.6                        # map board scale (MapAsset / LevelSelectTable actors use the same X/Y scale)


def build_hub(k):
    brick = k.mat('Hub_Brick', '#8b4530', 0.9)            # mapped to MI_Wall_Brick in Unreal
    brick_dark = k.mat('Hub_BrickDark', '#5a2c22', 0.9)
    stone = k.mat('Hub_Stone', '#b9ad98', 0.85)
    iron = k.mat('Hub_Iron', '#2c2e33', 0.45, 0.8)
    copper = k.mat('Hub_Copper', '#b8722c', 0.3, 0.95)
    brass = k.mat('Hub_Brass', '#c9a14a', 0.28, 0.95)
    verd = k.mat('Hub_Verdigris', '#4f8f7e', 0.6, 0.3)
    glass = k.mat('Hub_Glass', '#bfe3f2', 0.05)            # mapped to M_PieceGlass
    wood = k.mat('Hub_Wood', '#6b4329', 0.6)
    wood_l = k.mat('Hub_WoodLight', '#a8763f', 0.6)
    paper = k.mat('Hub_Paper', '#efe6cf', 0.9)
    blue = k.mat('Hub_Blueprint', '#24507e', 0.8, 0.0, '#9fd0ff', 0.6)
    rug = k.mat('Hub_Rug', '#7a2030', 0.95)
    rug_b = k.mat('Hub_RugBorder', '#c99a3a', 0.9)
    glow = k.mat('Hub_LampGlow', '#ffd28a', 0.4, 0.0, '#ffb760', 14.0)
    fire = k.mat('Hub_Fire', '#ff7a2a', 0.4, 0.0, '#ff6a1a', 22.0)
    clockf = k.mat('Hub_ClockFace', '#f3e7c9', 0.5, 0.0, '#ffe7b0', 2.0)
    red = k.mat('Hub_ValveRed', '#a5261f', 0.5)
    chalk = k.mat('Hub_Chalk', '#e8edf2', 0.8, 0.0, '#d8ecff', 1.2)

    # ---------------------------------------------------------------- walls with windows / doors
    def wall_x(y_in, out, openings):
        """Wall along X at interior face y = y_in, thickening outwards by `out` (+1 / -1).
        openings: list of (x0, x1, z0, z1, kind)."""
        y0, y1 = sorted((y_in, y_in + out * T))
        yc, yt = (y0 + y1) / 2, y1 - y0
        xs = [-W2 - T] + sum(([o[0], o[1]] for o in sorted(openings)), []) + [W2 + T]
        for a, b in zip(xs[0::2], xs[1::2]):
            if b > a:
                k.box(brick, (a + b) / 2, yc, 0, b - a, yt, H)
        for x0, x1, z0, z1, kind in openings:
            xc, w = (x0 + x1) / 2, x1 - x0
            if z0 > 0:
                k.box(brick, xc, yc, 0, w, yt, z0)
            k.box(brick, xc, yc, z1, w, yt, H - z1)
            # stone sill + brick voussoir arch on both faces
            k.box(stone, xc, yc, z0 - 0.06, w + 0.3, yt + 0.12, 0.1)       # top 4 cm above the brick (no z-fight)
            for face in (y0 - 0.04, y1 + 0.04):
                n = 11
                for i in range(n):
                    a = math.pi * (0.15 + 0.7 * i / (n - 1))
                    r = w / 2 + 0.18
                    with k.at(xc - r * math.cos(a), face, z1 - 0.1 + r * math.sin(a) * 0.35, 0, math.degrees(a) - 90, 0):
                        k.box(brick_dark if i % 2 else stone, 0, 0, -0.08, 0.16, 0.08, 0.36)
            if kind == 'window':
                k.box(glass, xc, yc, z0, w, 0.02, z1 - z0)
                for i in range(1, 4):
                    k.box(iron, x0 + i * w / 4, yc, z0, 0.05, 0.06, z1 - z0)
                for j in range(1, 6):
                    k.box(iron, xc, yc, z0 + j * (z1 - z0) / 6, w, 0.06, 0.05)
                for xx in (x0, x1 - 0.06):
                    k.box(iron, xx + 0.03, yc, z0, 0.06, 0.12, z1 - z0)
                k.box(iron, xc, yc, z1 - 0.06, w, 0.12, 0.06)

    def wall_y(x_in, out, openings):
        """Wall along Y at interior face x = x_in (openings given in y)."""
        x0, x1 = sorted((x_in, x_in + out * T))
        xc, xt = (x0 + x1) / 2, x1 - x0
        ys = [-D2] + sum(([o[0], o[1]] for o in sorted(openings)), []) + [D2]
        for a, b in zip(ys[0::2], ys[1::2]):
            if b > a:
                k.box(brick, xc, (a + b) / 2, 0, xt, b - a, H)
        for y0, y1, z0, z1, kind in openings:
            yc, w = (y0 + y1) / 2, y1 - y0
            if z0 > 0:
                k.box(brick, xc, yc, 0, xt, w, z0)
            k.box(brick, xc, yc, z1, xt, w, H - z1)
            if kind == 'door':
                # closed double door with studs and a fanlight
                for s in (-1, 1):
                    k.box(wood, xc, yc + s * w / 4, 0, 0.12, w / 2 - 0.04, z1 - 0.7)
                    for zz in (0.6, 1.6, 2.4):
                        k.box(iron, xc - 0.07 * out, yc + s * w / 4, zz, 0.03, w / 2 - 0.1, 0.08)
                    k.sphere(brass, xc - 0.1 * out, yc + s * 0.18, 1.15, 0.05, nu=8, nv=5)
                k.box(glass, xc, yc, z1 - 0.7, 0.02, w, 0.7)
                k.box(iron, xc, yc, z1 - 0.72, 0.1, w, 0.06)
                for i in range(1, 6):
                    k.box(iron, xc, y0 + i * w / 6, z1 - 0.7, 0.06, 0.04, 0.7)
            elif kind == 'window':
                k.box(glass, xc, yc, z0, 0.02, w, z1 - z0)
                for i in range(1, 4):
                    k.box(iron, xc, y0 + i * w / 4, z0, 0.06, 0.05, z1 - z0)
                for j in range(1, 6):
                    k.box(iron, xc, yc, z0 + j * (z1 - z0) / 6, 0.06, w, 0.05)
            k.box(stone, xc, yc, z0 - 0.06 if z0 > 0 else z1 - 0.04, xt + 0.12, w + 0.3, 0.1 if z0 > 0 else 0.16)

    wins = [(x - 1.1, x + 1.1, 1.4, 5.2, 'window') for x in (-5.5, 0.0, 5.5)]
    wall_x(D2, +1, wins)            # north
    wall_x(-D2, -1, wins)           # south
    wall_y(W2, +1, [(-1.3, 1.3, 0.0, 3.9, 'door')])                  # east: entrance
    wall_y(-W2, -1, [(1.4, 4.2, 1.8, 5.4, 'window')])               # west: one window, boiler corner
    # brick pilasters + iron columns inside, cornice
    for x in (-6.75, -2.25, 2.25, 6.75):
        for s in (-1, 1):
            k.box(brick_dark, x, s * (D2 - 0.12), 0, 0.7, 0.24, H)
            k.cyl(iron, x, s * (D2 - 0.45), 0, 0.12, H - 0.2, n=10)
            k.cyl(brass, x, s * (D2 - 0.45), H - 0.45, 0.2, 0.25, n=10, r2=0.14)
            k.cyl(iron, x, s * (D2 - 0.45), 0, 0.22, 0.3, n=10)
    for s in (-1, 1):
        k.box(stone, 0, s * (D2 + T / 2), H - 0.3, 2 * W2 + 2 * T + 0.2, T + 0.2, 0.3)
        k.box(stone, s * (W2 + T / 2), 0, H - 0.3, T + 0.2, 2 * D2 + 0.2, 0.3)
        k.box(wood, 0, s * (D2 - 0.03), 0, 2 * W2, 0.06, 0.22)
        k.box(wood, s * (W2 - 0.03), 0, 0, 0.06, 2 * D2, 0.22)

    # ---------------------------------------------------------------- glass gable roof on iron trusses
    def rafter_z(y):
        return H + (RIDGE - H) * (1 - abs(y) / (D2 + T))
    for x in (-6.75, -2.25, 2.25, 6.75):
        pts = [(x, -D2 - 0.2, H - 0.1), (x, 0, RIDGE - 0.1), (x, D2 + 0.2, H - 0.1)]
        for a, b in zip(pts, pts[1:]):
            k.tube(iron, a, b, 0.09, n=6)
        # tie rod + arched lower chord + struts
        k.tube(iron, (x, -D2 + 0.4, H - 0.6), (x, D2 - 0.4, H - 0.6), 0.04, n=5)
        prev = None
        for i in range(13):
            t = -1 + 2 * i / 12
            p = (x, t * (D2 - 0.4), H - 0.6 + 1.4 * (1 - t * t))
            if prev:
                k.tube(iron, prev, p, 0.06, n=5)
            if i % 2 == 0:
                k.tube(iron, p, (x, p[1], rafter_z(p[1]) - 0.1), 0.03, n=4)
            prev = p
    for s in (-1, 1):
        for j in range(0, 7):
            yy = s * (D2 + T) * (1 - j / 6)
            k.box(iron, 0, yy, rafter_z(yy) - 0.05, 2 * W2 + 2 * T, 0.06, 0.06)
        # glass slope as one quad per side, rafters every 1.5 m
        y_eave = s * (D2 + T + 0.2)
        k.quad(glass, [(-W2 - T, y_eave, H - 0.05), (W2 + T, y_eave, H - 0.05), (W2 + T, 0, RIDGE), (-W2 - T, 0, RIDGE)][::(1 if s < 0 else -1)])
        for i in range(13):
            xx = -W2 - T + i * (2 * W2 + 2 * T) / 12
            k.tube(iron, (xx, y_eave, H), (xx, 0, RIDGE + 0.02), 0.035, n=4)
    for s in (-1, 1):   # gable ends in brick
        xg = s * (W2 + T / 2)
        verts = [(xg, -D2 - T, H), (xg, D2 + T, H), (xg, 0, RIDGE)]
        k.add(brick, [(v[0] - T / 2, v[1], v[2]) for v in verts] + [(v[0] + T / 2, v[1], v[2]) for v in verts],
              [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    k.box(copper, 0, 0, RIDGE - 0.05, 2 * W2 + 2 * T + 0.3, 0.3, 0.12)

    # ---------------------------------------------------------------- map table base (board top at 0.95 m)
    TW, TD, TOP = 8.36 * BOARD / 2, 5.34 * BOARD / 2, 0.67     # board bottom ~0.67 m
    k.box(wood, 0, 0, TOP - 0.16, 2 * TW - 0.1, 2 * TD - 0.1, 0.16)
    k.box(brass, 0, 0, TOP - 0.19, 2 * TW - 0.06, 2 * TD - 0.06, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (TW - 0.35), sy * (TD - 0.35)
            k.cyl(wood, x, y, 0.08, 0.11, TOP - 0.24, n=12, r2=0.08)
            k.sphere(wood, x, y, (TOP - 0.16) / 2 + 0.08, 0.15, nu=12, nv=7, sc=(1, 1, 1.3))
            k.cyl(brass, x, y, 0, 0.14, 0.08, n=12)
    for sy in (-1, 1):
        k.box(wood, 0, sy * (TD - 0.35), 0.18, 2 * TW - 0.7, 0.08, 0.08)
    for sx in (-1, 1):
        k.box(wood, sx * (TW - 0.35), 0, 0.18, 0.08, 2 * TD - 0.7, 0.08)
    # rug under the table
    k.box(rug_b, 0, 0, 0.0, 2 * TW + 2.6, 2 * TD + 2.2, 0.012)
    k.box(rug, 0, 0, 0.0, 2 * TW + 2.2, 2 * TD + 1.8, 0.015)

    # ---------------------------------------------------------------- steam boiler (north-west corner)
    bx, by = -7.4, 4.9
    k.box(brick_dark, bx, by, 0, 2.6, 2.6, 0.5)
    k.cyl(copper, bx, by, 0.5, 1.05, 2.8, n=28)
    k.sphere(copper, bx, by, 3.3, 1.05, nu=28, nv=8, hemi=True, sc=(1, 1, 0.45))
    for z in (0.9, 1.7, 2.5, 3.2):
        k.cyl(brass, bx, by, z, 1.08, 0.1, n=28)
    with k.at(bx, by, 0, -40):
        k.box(iron, 0, -1.02, 0.6, 0.9, 0.2, 0.8)
        k.box(fire, 0, -1.12, 0.7, 0.7, 0.05, 0.55)
        for i in range(5):
            k.box(iron, -0.3 + i * 0.15, -1.16, 0.7, 0.04, 0.04, 0.55)
        for gx in (-0.45, 0.45):
            k.cyl(brass, gx, -1.1, 2.3, 0.22, 0.08, n=18, rx=90)
            k.cyl(clockf, gx, -1.16, 2.3, 0.18, 0.04, n=18, rx=90)
    k.cyl(copper, bx, by, 3.7, 0.25, H - 3.7 + 2.5, n=12)          # flue up through the roof
    k.cyl(iron, bx, by, H + 1.6, 0.32, 0.4, n=12)
    for i, (px, py) in enumerate([(-6.2, 5.6), (-6.2, 4.2)]):
        k.tube(copper, (bx + 0.9, by + (0.5 if i == 0 else -0.5), 1.4 + i), (px, py, 1.4 + i), 0.12, n=10)
        k.tube(copper, (px, py, 1.4 + i), (px, py, 5.6), 0.12, n=10)
    # ---------------------------------------------------------------- pipes along the long walls
    for s in (-1, 1):
        y = s * (D2 - 0.25)
        k.cyl(copper, -W2 + 0.3, y, 5.6, 0.14, 2 * W2 - 0.6, n=12, ry=90)
        k.cyl(verd, -W2 + 0.3, y - s * 0.32, 5.9, 0.09, 2 * W2 - 0.6, n=10, ry=90)
        for i in range(9):
            x = -W2 + 1.0 + i * 2.0
            k.cyl(brass, x, y, 5.6, 0.19, 0.1, n=12, ry=90)
            k.box(iron, x + 0.2, y + s * 0.15, 5.4, 0.06, 0.3, 0.06)
        for x in (-3.8, 3.8):
            k.tube(copper, (x, y, 5.6), (x, y, 0.3), 0.1, n=10)
            k.cyl(red, x, y - s * 0.16, 1.4, 0.22, 0.05, n=16, rx=90)
            for a in range(4):
                with k.at(x, y - s * 0.14, 1.4, 0, 0, 45 * a):
                    k.box(red, 0, 0, -0.2, 0.03, 0.03, 0.4)
    # ---------------------------------------------------------------- workbenches + blueprint board (north wall)
    for x0 in (-3.2, 2.0):
        k.box(wood, x0 + 1.4, D2 - 0.7, 0.86, 2.8, 0.95, 0.08)
        for lx in (0.1, 2.7):
            for ly in (-0.35, 0.35):
                k.box(wood, x0 + lx, D2 - 0.7 + ly, 0, 0.08, 0.08, 0.86)
        k.box(wood, x0 + 1.4, D2 - 0.7, 0.2, 2.6, 0.85, 0.04)
        for i in range(4):
            k.box(paper, x0 + 0.5 + i * 0.6, D2 - 0.75, 0.94, 0.42, 0.3, 0.005, rz=7 * (i % 3 - 1))
        k.cyl(brass, x0 + 2.4, D2 - 0.55, 0.94, 0.1, 0.03, n=10)
        k.tube(brass, (x0 + 2.4, D2 - 0.55, 0.96), (x0 + 2.25, D2 - 0.6, 1.4), 0.02, n=5)
        k.cyl(brass, x0 + 2.2, D2 - 0.6, 1.25, 0.14, 0.18, n=12, r2=0.05)
        k.sphere(glow, x0 + 2.2, D2 - 0.6, 1.27, 0.06, nu=8, nv=5)
        k.cyl(paper, x0 + 0.4, D2 - 0.4, 0.94, 0.05, 0.8, n=8, ry=90)
    k.box(wood, 0, D2 - 0.06, 1.6, 3.6, 0.06, 2.4)
    k.box(blue, 0, D2 - 0.1, 1.7, 3.3, 0.02, 2.2)
    for i in range(6):     # chalk-white plan lines
        k.box(chalk, -1.2 + i * 0.5, D2 - 0.12, 2.0 + 0.2 * (i % 3), 0.3, 0.01, 0.02)
        k.box(chalk, -0.9 + i * 0.35, D2 - 0.12, 3.2 - 0.15 * i, 0.02, 0.01, 0.5)
    k.box(chalk, 0, D2 - 0.12, 2.6, 2.4, 0.01, 0.02)
    k.box(chalk, -0.6, D2 - 0.12, 2.2, 0.02, 0.01, 1.2)
    # ---------------------------------------------------------------- gears on the south wall, clock over the entrance
    def gear(x, y, z, r, face):
        with k.at(x, y, z, 0, 0, 90 * face):
            k.cyl(brass, 0, 0, 0, r, 0.12, n=28)
            for i in range(18):
                with k.at(0, 0, 0, 360 * i / 18):
                    k.box(brass, r + 0.11, 0, 0.01, 0.2, 0.2, 0.1)      # teeth start at the rim, not inside it
            k.cyl(iron, 0, 0, -0.05, r * 0.3, 0.22, n=14)
            for i in range(5):
                with k.at(0, 0, 0.06, 72 * i):
                    k.box(iron, r * 0.55, 0, 0.1, r * 0.6, 0.12, 0.05)  # spokes proud of the front face
    # rx = -90 puts the disc from y to y + 0.12 (towards the room); pilaster faces are at y = -D2 + 0.24
    gear(-2.55, -D2 + 0.3, 4.2, 0.9, -1)
    gear(-1.45, -D2 + 0.48, 3.3, 0.55, -1)
    gear(2.6, -D2 + 0.3, 4.35, 0.75, -1)
    with k.at(W2 - 0.1, 0, 5.4, -90):
        k.cyl(brass, 0, 0, 0, 1.0, 0.15, n=32, rx=90)
        k.cyl(clockf, 0, -0.15, 0, 0.88, 0.03, n=32, rx=90)          # face sits on the disc's front (-0.15..-0.18)
        for i in range(12):
            with k.at(0, -0.19, 0, 0, 30 * i, 0):
                k.box(iron, 0, 0, 0.7, 0.04, 0.02, 0.12)
        with k.at(0, -0.21, 0, 0, 40, 0):
            k.box(iron, 0, 0, 0, 0.05, 0.02, 0.6)
        with k.at(0, -0.235, 0, 0, 160, 0):
            k.box(iron, 0, 0, 0, 0.04, 0.02, 0.8)
        k.cyl(brass, 0, -0.18, 0, 0.06, 0.08, n=12, rx=90)
    # ---------------------------------------------------------------- hanging lamps under the trusses
    for x in (-6.75, -2.25, 2.25, 6.75):
        for y in (-3.5, 3.5):
            z = rafter_z(y) - 1.2
            k.tube(iron, (x, y, rafter_z(y)), (x, y, z + 0.5), 0.015, n=4)
            k.cyl(brass, x, y, z, 0.42, 0.45, n=16, r2=0.08)
            k.sphere(glow, x, y, z + 0.02, 0.12, nu=10, nv=6)
    # ---------------------------------------------------------------- shelves with rolled plans (south-west)
    for sx in (-7.6, 7.0):
        if sx > 0:
            continue
        k.box(wood, sx, -D2 + 0.45, 0, 1.8, 0.6, 2.6)
        for z in (0.5, 1.1, 1.7, 2.3):
            for i in range(7):
                k.cyl(paper if i % 2 else blue, sx - 0.75 + i * 0.25, -D2 + 0.45, z, 0.08, 0.5, n=8, rx=90)
    # globe on a stand near the entrance
    k.cyl(wood, 7.6, -4.6, 0, 0.3, 0.06, n=14)
    k.cyl(brass, 7.6, -4.6, 0.06, 0.04, 0.9, n=8)
    k.sphere(verd, 7.6, -4.6, 1.25, 0.32, nu=18, nv=12)
    k.tube(brass, (7.6, -4.95, 1.25), (7.6, -4.25, 1.25), 0.02, n=5)
    furnish(k, dict(wood=wood, wood_l=wood_l, brass=brass, copper=copper, iron=iron, paper=paper, blue=blue,
                    glow=glow, verd=verd, rug=rug, rug_b=rug_b, glass=glass, stone=stone, red=red, brick=brick_dark))


def furnish(k, M):
    """2026-12-08: props so the workshop doesn't feel empty (the map table shrank to 60 %)."""
    wood, wood_l, brass, iron, paper = M['wood'], M['wood_l'], M['brass'], M['iron'], M['paper']
    leather = k.mat('Hub_Leather', '#6a2f1f', 0.55)
    leaf = k.mat('Hub_Leaf', '#3f7a3a', 0.8)
    pot = k.mat('Hub_Terracotta', '#a5532e', 0.85)
    crate = k.mat('Hub_Crate', '#b88a52', 0.8)
    books = [k.mat('Hub_Book%d' % i, c, 0.7) for i, c in enumerate(('#7a2030', '#2f5d3a', '#24507e', '#b8862c', '#5b3a6e'))]

    def armchair(x, y, rz):
        with k.at(x, y, 0, rz):
            for lx in (-0.38, 0.38):
                for ly in (-0.32, 0.32):
                    k.cyl(wood, lx, ly, 0, 0.035, 0.18, n=8, r2=0.025)
            k.box(leather, 0, 0, 0.18, 0.9, 0.8, 0.26)                    # seat
            k.box(leather, 0, 0.36, 0.44, 0.9, 0.18, 0.62, top=(0.86, 0.14))  # back
            for sx in (-1, 1):
                k.box(leather, sx * 0.4, -0.02, 0.44, 0.14, 0.78, 0.24)  # arms
                k.cyl(leather, sx * 0.4, -0.41, 0.6, 0.08, 0.78, n=10, rx=-90)
            for i in range(5):
                k.sphere(brass, -0.32 + i * 0.16, 0.452, 0.98, 0.018, nu=6, nv=4)

    def round_table(x, y, r=0.38, h=0.62):
        k.cyl(wood, x, y, 0, 0.22, 0.05, n=16)
        k.cyl(brass, x, y, 0.05, 0.04, h - 0.09, n=8)
        k.cyl(wood, x, y, h - 0.04, r, 0.04, n=20)

    def lamp(x, y, z):
        k.cyl(brass, x, y, z, 0.08, 0.03, n=12)
        k.cyl(brass, x, y, z + 0.03, 0.015, 0.32, n=6)
        k.cyl(M['verd'], x, y, z + 0.28, 0.16, 0.16, n=14, r2=0.06)
        k.sphere(M['glow'], x, y, z + 0.29, 0.05, nu=8, nv=5)

    def bookcase(x, y, rz, w=1.8, h=2.5, d=0.4):
        with k.at(x, y, 0, rz):
            k.box(wood, 0, 0, 0, w, d, 0.08)
            k.box(wood, 0, 0, h - 0.06, w + 0.08, d + 0.04, 0.06)
            k.box(wood, 0, d / 2 - 0.02, 0.08, w, 0.04, h - 0.14)
            for sx in (-1, 1):
                k.box(wood, sx * (w / 2 - 0.02), 0, 0.08, 0.04, d, h - 0.14)
            shelves = 5
            for j in range(shelves):
                z = 0.08 + j * (h - 0.14) / shelves
                if j:
                    k.box(wood, 0, 0, z - 0.03, w - 0.04, d - 0.02, 0.03)
                u = -w / 2 + 0.06
                while u < w / 2 - 0.12:
                    bw = k.rng.uniform(0.04, 0.08)
                    bh = k.rng.uniform(0.26, 0.38)
                    lean = 6 if k.rng.random() < 0.08 else 0
                    with k.at(u + bw / 2, -0.02, z, 0, lean, 0):
                        k.box(books[k.rng.randrange(5)], 0, 0, 0, bw, d - 0.1, bh)
                    u += bw + 0.005
                    if k.rng.random() < 0.06:
                        u += 0.12

    def fern(x, y, s=1.0):
        k.cyl(pot, x, y, 0, 0.2 * s, 0.38 * s, n=14, r2=0.26 * s)
        k.cyl(M['brick'], x, y, 0.36 * s, 0.24 * s, 0.03, n=14)
        for i in range(11):
            a = 360 * i / 11 + k.rng.uniform(-10, 10)
            tilt = k.rng.uniform(35, 60)
            with k.at(x, y, 0.36 * s, a, tilt, 0):
                k.box(leaf, 0, 0, 0, 0.12 * s, 0.03, 0.75 * s, top=(0.01, 0.01))

    def crate_box(x, y, z, sz, rz=0):
        with k.at(x, y, z, rz):
            k.box(crate, 0, 0, 0, sz, sz, sz)
            for f in (-1, 1):
                k.box(wood, 0, f * (sz / 2 + 0.005), 0, sz, 0.02, 0.08)
                k.box(wood, 0, f * (sz / 2 + 0.005), sz - 0.08, sz, 0.02, 0.08)
                k.box(wood, f * (sz / 2 + 0.005), 0, sz / 2 - 0.04, 0.02, sz, 0.08)

    # reading corner (south-west): two armchairs, side table with a lamp, small rug
    k.box(M['rug_b'], -6.4, -3.0, 0.0, 3.0, 2.4, 0.01)
    k.box(M['blue'], -6.4, -3.0, 0.0, 2.7, 2.1, 0.013)
    armchair(-7.3, -2.4, -115)
    armchair(-5.5, -3.7, 25)
    round_table(-6.5, -3.4)
    lamp(-6.55, -3.35, 0.62)
    k.box(paper, -6.35, -3.5, 0.62, 0.28, 0.2, 0.03, rz=20)
    # bookcases on the west wall
    bookcase(-8.78, -0.6, 90)
    bookcase(-8.78, -4.6, 90, w=1.6)
    # drafting table + stool (north-east)
    with k.at(7.5, 5.1, 0, 200):
        for lx in (-0.5, 0.5):
            k.box(iron, lx, 0, 0, 0.06, 0.7, 0.05)
            k.box(iron, lx, 0, 0.05, 0.05, 0.05, 0.85)
        k.box(iron, 0, 0, 0.55, 1.0, 0.04, 0.04)
        with k.at(0, 0, 0.92, 0, 0, -22):
            k.box(wood_l, 0, 0, 0, 1.3, 0.9, 0.04)
            k.box(paper, 0, 0, 0.04, 1.1, 0.72, 0.004)
            k.box(M['blue'], 0.1, 0.05, 0.045, 0.6, 0.4, 0.003)
            k.box(brass, 0, -0.46, 0.04, 1.3, 0.03, 0.05)
        lamp(0.55, 0.42, 1.05)
    k.cyl(wood, 7.55, 4.2, 0, 0.18, 0.04, n=12)
    k.cyl(brass, 7.55, 4.2, 0.04, 0.03, 0.6, n=8)
    k.cyl(leather, 7.55, 4.2, 0.64, 0.2, 0.07, n=16)
    # architect's model under a glass bell (south-east)
    k.box(wood, 5.0, -5.2, 0, 0.7, 0.7, 0.9)
    k.box(brass, 5.0, -5.2, 0.9, 0.76, 0.76, 0.04)
    with k.at(5.0, -5.2, 0.94):
        k.box(M['red'], 0, 0, 0, 0.36, 0.26, 0.2)
        k.box(M['stone'], 0, 0, 0.2, 0.38, 0.28, 0.12, top=(0.38, 0.02))
        k.box(M['copper'], 0.12, 0, 0, 0.1, 0.1, 0.42)
        k.sphere(M['verd'], 0.12, 0, 0.44, 0.06, nu=10, nv=6)
        k.cyl(M['glass'], 0, 0, 0, 0.3, 0.5, n=20)
        k.sphere(M['glass'], 0, 0, 0.5, 0.3, nu=20, nv=8, hemi=True, sc=(1, 1, 0.5))
    # crates and a barrel in the south-east corner
    crate_box(8.1, -6.3, 0, 0.8, 8)
    crate_box(7.2, -6.35, 0, 0.7, -4)
    crate_box(8.05, -6.25, 0.8, 0.6, 20)
    k.cyl(wood, 6.5, -6.4, 0, 0.32, 0.9, n=16, r2=0.32)
    for z in (0.12, 0.78):
        k.cyl(iron, 6.5, -6.4, z, 0.335, 0.05, n=16)
    # coat rack + umbrella stand by the entrance
    k.cyl(iron, 8.35, 2.4, 0, 0.22, 0.03, n=12)
    k.cyl(wood, 8.35, 2.4, 0.03, 0.03, 1.8, n=8)
    for i in range(4):
        with k.at(8.35, 2.4, 1.65, 90 * i + 45, 50, 0):
            k.cyl(brass, 0, 0, 0, 0.015, 0.25, n=6)
    k.sphere(leather, 8.35 + 0.16, 2.4, 1.6, 0.14, sc=(0.6, 1, 0.8))
    k.cyl(copper := M['copper'], 8.4, 3.0, 0, 0.14, 0.55, n=14)
    k.cyl(M['red'], 8.43, 3.02, 0.3, 0.02, 0.6, n=6, ry=6)
    # potted ferns
    fern(8.3, -2.0)
    fern(-4.5, 6.35, 0.9)
    fern(0.0, 6.4, 0.8)
    fern(-8.2, -6.3, 0.9)
    # telescope at the west window
    with k.at(-7.9, 2.5, 0):
        for i in range(3):
            with k.at(0, 0, 0, 120 * i, 18, 0):
                k.cyl(wood, 0, 0, 0, 0.025, 1.3, n=6)
        with k.at(0, 0, 1.25, 180, 0, 0):
            with k.at(0, 0, 0, 0, -65, 0):
                k.cyl(brass, 0, 0, -0.5, 0.07, 1.3, n=14, r2=0.05)
                k.cyl(iron, 0, 0, 0.78, 0.08, 0.06, n=14)
    # stools at the map table
    for sy in (-1, 1):
        x, y = 0.0, sy * 2.45
        k.cyl(brass, x, y, 0, 0.2, 0.03, n=12)
        k.cyl(iron, x, y, 0.03, 0.03, 0.55, n=8)
        k.cyl(leather, x, y, 0.58, 0.19, 0.08, n=16)
    # framed district prints on the east wall
    for y in (-4.3, 4.3):
        k.box(wood, 8.97, y, 2.0, 0.05, 1.3, 1.0)
        k.box(paper, 8.94, y, 2.08, 0.02, 1.14, 0.84)
        k.box(M['blue'], 8.93, y, 2.2, 0.01, 0.8, 0.5)
    # airship model hanging from the ridge over the map table
    with k.at(0.0, 0.0, 4.8, 15):
        k.sphere(M['stone'], 0, 0, 0, 1.0, nu=24, nv=12, sc=(1.7, 0.55, 0.55))
        for x in (-1.2, -0.4, 0.4, 1.2):
            k.cyl(brass, x, 0, 0, 0.555 * (1 - (x / 1.75) ** 2) ** 0.5 + 0.01, 0.04, n=20, ry=90)
        k.box(wood, 0, 0, -0.72, 0.9, 0.28, 0.18)
        for x in (-0.35, 0.35):
            k.tube(iron, (x, 0, -0.55), (x * 1.3, 0, -0.35), 0.01, n=4)
        for s in (-1, 1):
            k.box(M['red'], -1.45, s * 0.35, -0.02, 0.4, 0.3, 0.03, rz=0)
        k.box(M['red'], -1.45, 0, 0.18, 0.4, 0.03, 0.32)
        k.cyl(iron, -1.75, 0, 0, 0.04, 0.12, n=8, ry=-90)
        for a in (0, 90):
            with k.at(-1.82, 0, 0, 0, 0, a):
                k.box(brass, 0, 0, -0.25, 0.02, 0.06, 0.5)
    for x in (-0.9, 0.9):
        k.tube(iron, (x * 0.966, x * 0.259, 5.32), (x * 0.966, x * 0.259, RIDGE - 0.1), 0.008, n=4)


def build_all():
    k = Kit('SM_Hub_Workshop', 4242)
    build_hub(k)
    return k
