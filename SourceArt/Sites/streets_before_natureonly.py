# Themed street on the "street side" of every site (exec'd after sitegen.py + districts.py).
# Built in the street-side frame of around(): local x runs along the street, local -Y points away
# from the plot. Plot edge at y = -P (-20), near pavement -20..-23.5, road -23.5..-31.5,
# far pavement -31.5..-35. The district geometry that was in this strip is dropped by Kit.clear.
import math

L = 160.0           # street half-length
Y_NEAR, Y_ROAD0, Y_ROAD1, Y_FAR = -20.0, -23.5, -31.5, -35.0


def base_street(k, near, road, far, curb, kerb_h=0.15):
    k.box(near, 0, (Y_NEAR + Y_ROAD0) / 2, GZ, 2 * L, Y_NEAR - Y_ROAD0, kerb_h)
    k.box(road, 0, (Y_ROAD0 + Y_ROAD1) / 2, GZ, 2 * L, Y_ROAD0 - Y_ROAD1, 0.035)
    k.box(far, 0, (Y_ROAD1 + Y_FAR) / 2, GZ, 2 * L, Y_ROAD1 - Y_FAR, kerb_h)
    for y in (Y_ROAD0 + 0.1, Y_ROAD1 - 0.1):
        k.box(curb, 0, y, GZ, 2 * L, 0.22, kerb_h + 0.01)


def along(step, lo=-L + 4, hi=L - 4, skip=0.0):
    u = lo
    while u <= hi:
        if abs(u) >= skip:
            yield u
        u += step


def ped_crossing(k, paint, u, w=0.6, gap=0.6):
    y = Y_ROAD0 - 0.5
    while y > Y_ROAD1 + 0.5:
        k.box(paint, u, y - 0.3, GZ + 0.035, 4.0, w, 0.01)
        y -= w + gap


def sign_post(k, post, board, text_col, u, y, rz=0.0, h=3.2):
    k.cyl(post, u, y, GZ, 0.06, h, n=8)
    with k.at(u, y, h - 0.2, rz):
        k.box(board, 0.9, 0, 0, 1.8, 0.06, 0.4)
        k.box(text_col, 0.9, -0.04, 0.12, 1.4, 0.02, 0.14)


# ------------------------------------------------------------------ city: main street
def street_city(k, variant):
    asph = k.mat('City_Asphalt', '#3a3c40', 0.9)
    walk = k.mat('City_Sidewalk', '#b7b2a8', 0.85)
    curb = k.mat('City_Curb', '#8e8b85', 0.85)
    paint = k.mat('City_Paint', '#f0efe9', 0.6)
    yellow = k.mat('City_PaintYellow', '#f2c230', 0.6)
    post = k.mat('City_LampPost', '#2b2e33', 0.5, 0.6)
    glow = k.mat('City_LampGlow', '#fff1cf', 0.4, 0.0, '#ffe2a3', 8.0)
    glass = k.mat('City_Glass', '#2a3644', 0.08, 0.5)
    tyre = k.mat('City_Tyre', '#1b1b1d', 0.8)
    red = k.mat('City_Hydrant', '#c8302a', 0.6)
    green = k.mat('City_SignGreen', '#1f6b45', 0.6)
    blue = k.mat('City_Mailbox', '#2a4f9a', 0.5)
    leaf = k.mat('City_Leaves', '#4f8c3a', 0.9)
    trunk = k.mat('City_Trunk', '#5b3d2a', 0.9)
    shelter = k.mat('City_ShelterGlass', '#9fc3d6', 0.1, 0.3)
    bodies = [k.mat('City_Car%d' % i, c, 0.35, 0.4) for i, c in enumerate(['#c0392b', '#2e6fb5', '#f2f2f0', '#2c2c30', '#e6b229'])]
    rng = k.rng
    base_street(k, walk, asph, walk, curb)
    # double yellow centre line + white lane edges
    mid = (Y_ROAD0 + Y_ROAD1) / 2
    for dy in (-0.12, 0.12):
        k.box(yellow, 0, mid + dy, GZ + 0.035, 2 * L, 0.1, 0.01)
    for u in along(4.5):
        if abs(u) > 4:
            k.box(paint, u, Y_ROAD0 - 0.4, GZ + 0.035, 2.0, 0.12, 0.01)
    for u in (0, -48, 48):
        ped_crossing(k, paint, u)
    # lamps on both pavements, trees in pits on the far one
    for u in along(14, skip=3):
        lamp_post(k, u, Y_ROAD0 + 0.6, post, glow, h=6.5, rz=-90)
        lamp_post(k, u + 7, Y_ROAD1 - 0.6, post, glow, h=6.5, rz=90)
    for u in along(10, skip=4):
        if rng.random() < 0.7:
            round_tree(k, u + 3.5, Y_FAR + 1.2, rng.uniform(5.5, 7.5), leaf, trunk)
    # bus shelter, hydrants, mailbox, street signs
    with k.at(14, Y_FAR + 1.6, 0):
        k.box(post, 0, 0.6, GZ + 0.15, 4.2, 0.08, 2.5)
        k.box(shelter, 0, 0.55, GZ + 0.15, 4.0, 0.04, 2.3)
        k.box(post, 0, -0.2, GZ + 2.6, 4.4, 1.8, 0.12)
        k.box(post, 0, 0.2, GZ + 0.55, 3.2, 0.5, 0.08)
    for u in (-30, 26, 70):
        k.cyl(red, u, Y_ROAD0 + 0.7, GZ + 0.15, 0.16, 0.6, n=10)
        k.sphere(red, u, Y_ROAD0 + 0.7, GZ + 0.75, 0.16, nu=8, nv=5, hemi=True)
    k.box(blue, -12, Y_ROAD0 + 0.8, GZ + 0.15, 0.55, 0.45, 1.1)
    for u in (-48, 48):
        sign_post(k, post, green, paint, u - 2.6, Y_ROAD0 + 0.5)
    # parked cars at the far kerb, traffic in both lanes
    for u in along(9, skip=8):
        if rng.random() < 0.45:
            car(k, u, Y_ROAD1 + 1.1, 0, rng.choice(bodies), glass, tyre)
    for u, y, rz in ((-70, mid + 1.9, 180), (-20, mid + 1.9, 180), (35, mid - 1.9, 0), (95, mid - 1.9, 0)):
        car(k, u, y, rz, rng.choice(bodies), glass, tyre)


# ------------------------------------------------------------------ forest: village lane
def street_forest(k, variant):
    cob = k.mat('Forest_Cobble', '#7d7468', 0.9)
    cob2 = k.mat('Forest_CobbleDark', '#5f574d', 0.9)
    verge = k.mat('Forest_GrassDark', '#4a772d', 0.95)
    stone = k.mat('Forest_Stone', '#9b958a', 0.9)
    wood = k.mat('Forest_Fence', '#7a5536', 0.9)
    timber = k.mat('Forest_Timber', '#5a3a24', 0.85)
    iron = k.mat('Forest_Iron', '#2b2724', 0.6, 0.5)
    lantern = k.mat('Forest_Lantern', '#ffd27a', 0.4, 0.0, '#ffb54d', 10.0)
    sail = k.mat('Forest_Sail', '#efe2c4', 0.9)
    awn = [k.mat('Forest_AwningRed', '#b6463a', 0.85), k.mat('Forest_AwningGreen', '#3f7f4a', 0.85)]
    fl = [k.mat('Forest_FlowerY', '#f3d34a', 0.8), k.mat('Forest_FlowerW', '#f6f1ea', 0.8), k.mat('Forest_FlowerP', '#c86fc0', 0.8)]
    produce = [k.mat('Forest_Apple', '#c8372d', 0.7), k.mat('Forest_Pumpkin', '#e0832a', 0.7), k.mat('Forest_Cabbage', '#7fae4a', 0.8)]
    rng = k.rng
    base_street(k, verge, cob, verge, stone, kerb_h=0.08)
    # cobble pattern: darker setts in a herringbone-ish band
    for u in along(1.4, -L + 1, L - 1):
        for j, y in enumerate((-24.4, -26.2, -28.0, -29.8)):
            if (int(u / 1.4) + j) % 3 == 0:
                k.box(cob2, u, y + rng.uniform(-0.2, 0.2), GZ + 0.035, 0.9, 0.9, 0.012)
    # lantern posts both sides + planters
    for u in along(11, skip=3):
        for y in (Y_ROAD0 + 0.9, Y_ROAD1 - 0.9):
            k.cyl(timber, u, y, GZ, 0.09, 2.8, n=6)
            k.box(timber, u, y, 2.8, 0.6, 0.12, 0.1)
            k.box(iron, u + 0.25, y, 2.42, 0.06, 0.06, 0.38)
            k.box(lantern, u + 0.25, y, 2.1, 0.24, 0.24, 0.32)
            k.box(iron, u + 0.25, y, 2.42, 0.32, 0.32, 0.12, top=(0.02, 0.02))
        with k.at(u + 5.5, Y_FAR + 1.0, 0):
            k.box(wood, 0, 0, GZ, 1.6, 0.6, 0.45)
            for i in range(6):
                k.sphere(rng.choice(fl), -0.6 + i * 0.24, rng.uniform(-0.15, 0.15), 0.5, 0.14, nu=6, nv=4)
    # market stalls on the far verge
    for u in (-26, 8, 40):
        with k.at(u, Y_FAR + 1.8, 0):
            k.box(timber, 0, 0, GZ, 3.4, 1.4, 0.9)
            for sx in (-1.6, 1.6):
                for sy in (-0.65, 0.65):
                    k.box(timber, sx, sy, GZ, 0.12, 0.12, 2.4)
            k.box(rng.choice(awn), 0, -0.2, 2.35, 3.8, 2.2, 0.08, top=(3.8, 1.6))
            for i in range(10):
                k.sphere(rng.choice(produce), rng.uniform(-1.4, 1.4), rng.uniform(-0.5, 0.4), 0.95, 0.15, nu=6, nv=4)
    # hay cart and barrels
    with k.at(-58, Y_FAR + 1.6, 0, 8):
        k.box(timber, 0, 0, 0.55, 3.2, 1.6, 0.35)
        k.box(sail, 0, 0, 0.9, 3.0, 1.4, 0.7, top=(2.4, 1.0))
        for sx in (-1.0, 1.0):
            k.cyl(timber, sx, -0.85, 0.55, 0.55, 0.1, n=12, rx=90)
            k.cyl(timber, sx, 0.95, 0.55, 0.55, 0.1, n=12, rx=90)
    for u in (22.5, 23.4, 60):
        k.cyl(wood, u, Y_FAR + 1.0, GZ, 0.38, 0.95, n=12)
    sign_post(k, timber, wood, sail, -3.0, Y_ROAD0 + 0.6, h=2.6)


# ------------------------------------------------------------------ steampunk: tram avenue
def street_steam(k, variant):
    cob = k.mat('Steam_Cobble', '#4a443e', 0.9)
    pave = k.mat('Steam_Paving', '#6e665c', 0.9)
    curb = k.mat('Steam_Curb', '#3c3733', 0.9)
    rail = k.mat('Steam_Rail', '#8a8d92', 0.3, 1.0)
    iron = k.mat('Steam_Iron', '#2d2f33', 0.5, 0.7)
    brass = k.mat('Steam_Brass', '#c9a14a', 0.3, 0.9)
    copper = k.mat('Steam_Copper', '#b8722c', 0.35, 0.9)
    verd = k.mat('Steam_Verdigris', '#4f8f7e', 0.6, 0.3)
    gas = k.mat('Steam_GasLamp', '#ffd48a', 0.4, 0.0, '#ffb54d', 10.0)
    glow = k.mat('Steam_WindowGlow', '#ffb052', 0.4, 0.0, '#ff9a3c', 6.0)
    wire = k.mat('Steam_Wire', '#1c1a18', 0.6)
    canvas = k.mat('Steam_Canvas', '#c9b48c', 0.85)
    rng = k.rng
    base_street(k, pave, cob, pave, curb)
    # paving slab joints
    for u in along(1.5, -L + 1, L - 1):
        k.box(curb, u, (Y_NEAR + Y_ROAD0) / 2, GZ + 0.15, 0.04, 3.4, 0.005)
        k.box(curb, u + 0.75, (Y_ROAD1 + Y_FAR) / 2, GZ + 0.15, 0.04, 3.4, 0.005)
    # two tram tracks, flush rails
    for yc in (-25.6, -29.4):
        for dy in (-0.72, 0.72):
            k.box(rail, 0, yc + dy, GZ + 0.035, 2 * L, 0.08, 0.02)
    # ornate gas lamps (double lantern) + catenary poles with overhead wires
    for u in along(12, skip=3):
        y = Y_ROAD0 + 0.7
        k.cyl(iron, u, y, GZ + 0.15, 0.2, 0.6, n=10)
        k.cyl(iron, u, y, GZ + 0.15, 0.08, 4.6, n=8)
        k.sphere(brass, u, y, 4.75, 0.14, nu=8, nv=5)
        with k.at(u, y, 0):
            k.box(iron, 0, 0, 4.4, 1.5, 0.06, 0.06)
            for sx in (-0.7, 0.7):
                k.box(iron, sx, 0, 3.85, 0.36, 0.36, 0.08)
                k.box(gas, sx, 0, 3.93, 0.28, 0.28, 0.42)
                k.box(brass, sx, 0, 4.35, 0.4, 0.4, 0.14, top=(0.04, 0.04))
    for u in along(24, skip=5):
        k.cyl(verd, u + 6, Y_ROAD1 - 0.5, GZ + 0.15, 0.14, 6.4, n=8)
        k.box(verd, u + 6, -28.0, 6.2, 0.12, 7.2, 0.12)
    for yc in (-25.6, -29.4):
        k.box(wire, 0, yc, 5.9, 2 * L, 0.03, 0.03)
    # the tram
    with k.at(-22, -25.6, 0):
        k.box(copper, 0, 0, 0.35, 11.0, 2.4, 2.6, top=(10.6, 2.2))
        k.box(brass, 0, 0, 0.3, 11.2, 2.5, 0.25)
        for i in range(8):
            k.box(glow, -4.4 + i * 1.25, -1.21, 1.5, 0.95, 0.04, 0.9)
            k.box(glow, -4.4 + i * 1.25, 1.21, 1.5, 0.95, 0.04, 0.9)
        k.box(verd, 0, 0, 2.95, 9.0, 1.6, 0.4, top=(8.0, 1.0))
        k.box(iron, 0, 0, 3.3, 0.1, 0.1, 2.4)
        k.box(iron, 0, 0, 5.7, 2.2, 0.1, 0.06)
        for sx in (-3.5, 3.5):
            for sy in (-0.72, 0.72):
                k.cyl(iron, sx, sy, 0.35, 0.35, 0.12, n=10, rx=90)
    # newspaper kiosk, steam vents, a pipe run along the far pavement
    with k.at(30, Y_FAR + 1.7, 0):
        k.cyl(verd, 0, 0, GZ + 0.15, 1.1, 2.4, n=8)
        k.cyl(copper, 0, 0, 2.5, 1.35, 0.9, n=8, r2=0.1)
        k.box(canvas, 0, -1.08, 1.0, 1.2, 0.05, 0.9)
    for u in (-50, 6, 64):
        k.cyl(iron, u, Y_ROAD0 + 1.2, GZ + 0.15, 0.3, 0.25, n=10)
        k.cyl(brass, u, Y_ROAD0 + 1.2, GZ + 0.4, 0.12, 0.9, n=8)
    k.cyl(copper, 0, Y_FAR + 0.3, 0.6, 0.22, 2 * L, n=10, ry=90)
    for u in along(8):
        k.box(iron, u, Y_FAR + 0.3, GZ + 0.15, 0.1, 0.3, 0.5)


# ------------------------------------------------------------------ cyberpunk: neon boulevard
def street_cyber(k, variant):
    asph = k.mat('Cyber_WetAsphalt', '#121318', 0.12, 0.3)
    pave = k.mat('Cyber_Pavement', '#24252e', 0.3, 0.2)
    curb = k.mat('Cyber_Curb', '#3a3b45', 0.4)
    metal = k.mat('Cyber_Metal', '#4a4f5c', 0.35, 0.8)
    dark = k.mat('Cyber_Dark', '#0d0e12', 0.5, 0.3)
    cyan = k.mat('Cyber_NeonCyan', '#38f2ff', 0.3, 0.0, '#20e8ff', 14.0)
    pink = k.mat('Cyber_NeonPink', '#ff3fd2', 0.3, 0.0, '#ff2bc8', 14.0)
    amber = k.mat('Cyber_NeonAmber', '#ffb43a', 0.3, 0.0, '#ff9a20', 12.0)
    screen = k.mat('Cyber_Screen', '#6a5cff', 0.2, 0.0, '#5b4dff', 8.0)
    rng = k.rng
    base_street(k, pave, asph, pave, curb)
    # glowing kerb strips and lane lines
    for y in (Y_ROAD0 + 0.02, Y_ROAD1 - 0.02):
        k.box(cyan, 0, y, GZ + 0.16, 2 * L, 0.06, 0.02)
    mid = (Y_ROAD0 + Y_ROAD1) / 2
    for u in along(6):
        k.box(pink, u, mid, GZ + 0.035, 3.0, 0.14, 0.01)
    for u in (0, -60, 60):
        y = Y_ROAD0 - 0.5
        while y > Y_ROAD1 + 0.5:
            k.box(cyan, u, y - 0.3, GZ + 0.035, 4.0, 0.5, 0.01)
            y -= 1.1
    # light bollards along the near pavement, holo pylons + street screens on the far one
    for u in along(4, skip=2):
        k.cyl(dark, u, Y_ROAD0 + 0.5, GZ + 0.15, 0.12, 0.9, n=8)
        k.cyl(cyan if int(u) % 8 else pink, u, Y_ROAD0 + 0.5, GZ + 0.9, 0.125, 0.12, n=8)
    for u in along(16, skip=4):
        with k.at(u, Y_FAR + 1.0, 0):
            k.box(metal, 0, 0, GZ + 0.15, 0.4, 0.4, 7.5)
            k.box(dark, 0, -0.05, 4.5, 2.4, 0.18, 3.2)
            k.box(rng.choice([screen, pink, amber]), 0, -0.16, 4.65, 2.2, 0.03, 2.9)
            k.box(cyan, 0, 0, 7.6, 0.6, 0.6, 0.1)
    for u in along(16, skip=4):
        k.cyl(metal, u + 8, Y_ROAD0 + 0.9, GZ + 0.15, 0.1, 7.0, n=8)
        with k.at(u + 8, Y_ROAD0 + 0.9, 0):
            k.box(metal, 0, -1.2, 6.9, 0.12, 2.4, 0.12)
            k.box(amber, 0, -2.2, 6.75, 0.5, 0.25, 0.12)
    # vending machines
    for u in (-17, -15.9, 33):
        with k.at(u, Y_FAR + 0.7, 0, 180):
            k.box(dark, 0, 0, GZ + 0.15, 1.0, 0.8, 2.0)
            k.box(rng.choice([cyan, pink, amber]), 0, 0.41, 0.5, 0.8, 0.02, 1.4)
    # hover cars (floating, with under-glow)
    for u, y, z, rz in ((-40, mid + 1.8, 0.9, 180), (25, mid - 1.8, 0.7, 0), (80, mid + 1.8, 1.1, 180)):
        with k.at(u, y, z, rz):
            k.box(metal, 0, 0, 0, 4.4, 1.9, 0.6, top=(4.0, 1.7))
            k.box(dark, -0.2, 0, 0.6, 2.4, 1.6, 0.5, top=(1.6, 1.3))
            k.box(rng.choice([cyan, pink]), 0, 0, -0.08, 3.8, 1.5, 0.05)
            for sy in (-0.65, 0.65):
                k.box(amber, 2.2, sy, 0.25, 0.04, 0.35, 0.1)


# ------------------------------------------------------------------ mirage: carnival promenade
def street_resort(k, variant):
    tile = k.mat('Mirage_Plaza', '#7d6c9c', 0.6)
    tile2 = k.mat('Mirage_Cobble', '#3f3152', 0.7)
    curb = k.mat('Mirage_Curb', '#9a8fb0', 0.7)
    stone = k.mat('Mirage_Stone', '#c9bfd8', 0.8)
    gold = k.mat('Mirage_Gold', '#d4a017', 0.3, 0.9)
    bulb = k.mat('Mirage_Bulb', '#ffe0a0', 0.4, 0.0, '#ffd27a', 16.0)
    wire = k.mat('Mirage_Wire', '#1c1824', 0.6)
    red = k.mat('Mirage_TentRed', '#d8342c', 0.8)
    cream = k.mat('Mirage_TentCream', '#f6efe0', 0.8)
    teal = k.mat('Mirage_TentTeal', '#2f8f83', 0.8)
    water = k.mat('Mirage_Water', '#7fd8ff', 0.1, 0.0, '#5ac8ff', 4.0)
    palm = k.mat('Mirage_Palm', '#2f8a52', 0.8)
    bark = k.mat('Mirage_PalmBark', '#7a5a3a', 0.9)
    balloons = [k.mat('Mirage_Balloon%d' % i, c, 0.4) for i, c in enumerate(['#ff4f6d', '#ffd23f', '#3fc5ff', '#7cff6b'])]
    rng = k.rng
    base_street(k, stone, tile2, stone, curb, kerb_h=0.1)
    # checkerboard promenade
    for u in along(2.0, -L + 1, L - 1):
        for j, y in enumerate((-24.5, -26.5, -28.5, -30.5)):
            if (int(round(u / 2)) + j) % 2 == 0:
                k.box(tile, u, y, GZ + 0.035, 2.0, 2.0, 0.012)
    # candy-striped posts with marquee bulb strings across the promenade
    posts = list(along(10, skip=2))
    for u in posts:
        for y in (Y_ROAD0 + 0.5, Y_ROAD1 - 0.5):
            for i in range(8):
                k.cyl(red if i % 2 == 0 else cream, u, y, GZ + 0.1 + i * 0.6, 0.1, 0.6, n=8)
            k.sphere(gold, u, y, GZ + 5.0, 0.2, nu=8, nv=6)
        k.string_lights(wire, bulb, (u, Y_ROAD0 + 0.5, 4.8), (u, Y_ROAD1 - 0.5, 4.8), 0.9, 12)
    for a, b in zip(posts, posts[1:]):
        for y in (Y_ROAD0 + 0.5, Y_ROAD1 - 0.5):
            k.string_lights(wire, bulb, (a, y, 4.8), (b, y, 4.8), 0.7, 10)
    # palms on the far side
    for u in along(13, skip=6):
        x, y = u + 6.5, Y_FAR + 1.2
        for i in range(6):
            k.cyl(bark, x + 0.08 * i, y, GZ + 0.1 + i * 1.1, 0.24 - i * 0.02, 1.1, n=8)
        for j in range(7):
            a = TAU * j / 7
            with k.at(x + 0.5, y, GZ + 6.6, math.degrees(a)):
                k.box(palm, 1.4, 0, -0.3, 2.8, 0.7, 0.06, top=(2.8, 0.1), rz=0)
    # ticket booth, balloon cart, little fountain
    with k.at(-14, Y_FAR + 1.8, 0):
        k.box(teal, 0, 0, GZ + 0.1, 2.2, 1.8, 2.4)
        k.box(gold, 0, 0, 2.5, 2.6, 2.2, 0.2)
        k.box(red, 0, 0, 2.7, 2.6, 2.2, 1.0, top=(0.1, 0.1))
        k.box(bulb, 0, -0.91, 1.2, 1.4, 0.04, 0.6)
    with k.at(22, Y_FAR + 1.6, 0):
        k.box(cream, 0, 0, 0.4, 1.4, 0.8, 0.6)
        for sx in (-0.5, 0.5):
            k.cyl(gold, sx, 0.45, 0.35, 0.3, 0.08, n=10, rx=90)
        for i in range(9):
            bx, by, bz = rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.4), rng.uniform(2.6, 3.6)
            k.tube(wire, (0, 0, 1.0), (bx, by, bz), 0.01, n=3)
            k.sphere(rng.choice(balloons), bx, by, bz, 0.28, nu=8, nv=6, sc=(1, 1, 1.2))
    with k.at(52, Y_FAR + 1.8, 0):
        k.cyl(stone, 0, 0, GZ + 0.1, 1.6, 0.5, n=16)
        k.cyl(water, 0, 0, 0.45, 1.4, 0.06, n=16)
        k.cyl(stone, 0, 0, 0.5, 0.25, 1.2, n=10)
        k.cyl(water, 0, 0, 1.7, 0.5, 0.15, n=12, r2=0.1)


STREETS = {'city': street_city, 'forest': street_forest, 'steam': street_steam, 'cyber': street_cyber, 'resort': street_resort}
