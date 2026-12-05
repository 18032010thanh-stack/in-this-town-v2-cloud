"""town_market: the open-air market square the whole town lives around (saved set; metadata in town_market.json).

A wide paved square. Stalls with striped awnings run down both sides of a lane, loaded with produce crates;
every table leg is wrapped in cotton (the town rule: no noise after dark). Houses, lamps and string lights ring
the square and the ice-cream cart parks at the corner.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, box, emit_mat, mat, plane, _noise_mat, concrete_mat, asphalt_mat, lowpoly_pine


def _cotton(B, x, y, r, m):
    """A fat cotton pad wrapped round a table leg: the town's answer to the monster."""
    B.box((x, y, r), (r * 2.4, r * 2.4, r * 1.7), m)


def _stall(B, rng, x, y, face, wood, cloth, cloth2, awning1, awning2, cotton, goods, z=0.0):
    """A market stall facing +y when face=1 (its counter toward the lane)."""
    w, d = 7.4, 4.6
    for px in (-w / 2 + 0.5, w / 2 - 0.5):
        for py in (-d / 2 + 0.5, d / 2 - 0.5):
            B.box((x + px, y + py, z + 3.0), (0.34, 0.34, 6.0), wood)
            _cotton(B, x + px, y + py, 0.42, cotton)
    B.box((x, y, z + 1.35), (w, d, 0.36), wood)                      # counter top
    B.box((x, y, z + 0.55), (w - 0.6, d - 0.7, 0.7), cloth)          # valance under the counter
    B.box((x, y + face * 0.15, z + 6.2), (w + 0.8, d + 1.4, 0.28), awning1)
    n = 5
    for i in range(n):
        B.box((x - (w + 0.8) / 2 + (w + 0.8) * (i + 0.5) / n, y + face * 0.15, z + 6.55),
              ((w + 0.8) / n * 0.94, d + 1.5, 0.2), awning2 if i % 2 else awning1)
    B.box((x, y + face * (d / 2 + 0.55), z + 5.35), (w + 0.9, 0.24, 1.9), cloth2)   # striped front flap
    for i in range(4):
        B.box((x - w / 2 + 1.0 + i * 1.75, y + face * 0.1, z + 1.75), (1.1, 1.3, 0.42), rng.choice(goods))
    B.box((x - w / 2 + 1.4, y - face * 0.4, z + 0.55), (1.3, 1.1, 1.1), cloth2)    # crate under the counter


def _string_lights(B, x0, y, x1, z, wire, bulb):
    B.box(((x0 + x1) / 2, y, z), (abs(x1 - x0), 0.07, 0.07), wire)
    n = max(4, int(abs(x1 - x0) / 3.2))
    for i in range(1, n):
        B.box((x0 + (x1 - x0) * i / n, y, z - 0.42), (0.3, 0.3, 0.36), bulb)


def _vendor_cart(B, x, y, yaw, wood, metal, cloth):
    B.box((x, y, 1.5), (4.6, 3.0, 0.3), wood)
    for sx in (-1.6, 1.6):
        B.box((x + sx * math.cos(math.radians(yaw)), y - sx * math.sin(math.radians(yaw)), 2.5), (0.26, 0.26, 2.0), metal)
    for px in (-1.5, 1.5):
        B.box((x + px, y + 1.7, 2.05), (0.28, 0.28, 3.4), wood)
    B.box((x, y + 1.7, 3.9), (5.0, 3.4, 0.26), cloth)
    for px in (-1.3, 1.3):
        c = box("cart_wheel", (x + px, y - 1.4, 0.65), (1.3, 1.3, 1.3), metal, bevel=0.3)
        c.rotation_euler[1] = math.radians(90)


def build(rng, lk):
    night = bool(lk.get("night"))
    stone = concrete_mat("market_paving", "#cfc7bd")
    plane("market_ground", -400, -400, 400, 400, 0.0, stone)
    lane = _noise_mat("market_lane", "#b9b1a8", "#c6bdb3", scale=60.0, rough=0.9, bump=0.2)
    G = Batch("market_floor")
    G.box((0, -1.0, 0.05), (120.0, 14.0, 0.1), lane)
    G.box((0, -1.0, 0.06), (120.0, 0.3, 0.12), mat("market_edge", "#8f867c", 0.8))
    G.build()
    wood = mat("stall_wood", "#a9754a", 0.75)
    cloth = mat("stall_cloth", "#e8e2d4", 0.85)
    cloth2 = mat("stall_cloth2", "#4b8fc4", 0.8)
    awn1, awn2 = mat("awn_red", "#d4483f", 0.6), mat("awn_cream", "#f2e9d8", 0.6)
    aw1b, aw2b = mat("awn_blue", "#3f7fc4", 0.6), mat("awn_cream2", "#f4efe2", 0.6)
    cotton = mat("cotton", "#fbfaf6", 0.95)
    goods = [mat("goods1", "#e2523f", 0.6), mat("goods2", "#f0b93c", 0.6), mat("goods3", "#5aa64b", 0.6),
             mat("goods4", "#8e5cc4", 0.6)]
    metal = mat("market_metal", "#b9c0c6", 0.35)
    B = Batch("market_dressing")
    for i, x in enumerate((-26.0, -16.0, -6.0, 5.5, 15.5, 26.0)):
        _stall(B, rng, x, -12.0 + (0.6 if i % 2 else 0.0), 1, wood, cloth, cloth2,
               awn1 if i % 2 else aw1b, awn2 if i % 2 else aw2b, cotton, goods)
    for i, x in enumerate((-30.0, -19.0, 9.0, 20.0, 31.0)):
        _stall(B, rng, x, 21.0, -1, wood, cloth, cloth2, aw1b if i % 2 else awn1,
               aw2b if i % 2 else awn2, cotton, goods)
    _vendor_cart(B, -34.0, 2.5, 0, wood, metal, cloth2)
    _vendor_cart(B, 35.0, -3.0, 180, wood, metal, cloth)
    # lamps, string lights, benches, bins
    pole = mat("market_pole", "#3c4148", 0.5)
    bulb = emit_mat("market_bulb", "#ffe6a8", 2.6)
    for x in (-38.0, -12.0, 12.0, 38.0):
        B.box((x, -4.6, 5.0), (0.34, 0.34, 10.0), pole)
        B.box((x, -4.6, 10.2), (1.1, 1.1, 0.5), pole)
        B.box((x, -4.6, 10.55), (0.9, 0.9, 0.3), bulb)
    _string_lights(B, -38.0, -4.6, 38.0, 9.4, pole, bulb)
    for x in (-27.0, 8.0, 27.0):
        B.box((x, 6.5, 1.15), (5.0, 1.4, 0.28), wood)
        B.box((x, 6.5, 0.55), (4.2, 0.7, 0.9), pole)
    B.build()
    K.place("bin", (-13.0, -6.6, 0.05), yaw=25, scale=0.9, occ=True)
    K.place("bin", (21.0, -6.4, 0.05), yaw=-15, scale=0.9, occ=True)
    K.place("park_bench", (-20.0, 8.6, 0.05), yaw=180, scale=0.9)
    K.place("park_bench", (24.0, 8.8, 0.05), yaw=170, scale=0.9)
    K.place("flowers", (-31.0, 13.0, 0.05), yaw=30, scale=0.8, occ=True)
    K.place("flowers", (33.0, 15.0, 0.05), yaw=-40, scale=0.8, occ=True)
    houses = ("8881398029", "9870718323", "8990504731")
    for i, x in enumerate((-58.0, -20.0, 18.0, 56.0)):
        K.place(houses[i % 3], (x, -46.0, 0.0), yaw=0, scale=1.0)
        K.place(houses[(i + 1) % 3], (x + 8.0, 52.0, 0.0), yaw=180, scale=1.0)
    for lx in (-52.0, -8.0, 34.0):
        K.place("lamp", (lx, -24.0, 0.05), yaw=0, scale=1.0)
    T = Batch("market_green")
    leaf, trunk = mat("market_leaf", "#38794a", 0.85), mat("market_trunk", "#5c3c2a", 0.9)
    for (x, y, s) in ((-47.0, 8.0, 1.5), (46.0, 6.0, 1.4), (-42.0, -30.0, 1.8), (40.0, -32.0, 1.7),
                      (-70.0, 20.0, 2.0), (66.0, 24.0, 1.9)):
        lowpoly_pine(T, x, y, s, leaf, trunk, rot=rng.uniform(0, 1))
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(95, 260)
        lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.4), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
    if night:
        for (x, y) in ((-12.0, -4.6), (12.0, -4.6)):
            S.point((x, y, 9.6), "#ffdf9c", 420.0, 0.8)

