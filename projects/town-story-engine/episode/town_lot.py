"""town_lot: the asphalt lot at the edge of town (saved set; metadata in town_lot.json).

A car park at night and the open empty lot where the sunrise rescue happens, so nothing tall stands in the
clearing and the horizon stays open behind the actors. Houses and pines ring it far out; the lamps carry the
night faces.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, box, emit_mat, mat, plane, _noise_mat, concrete_mat, asphalt_mat, lowpoly_pine


def build(rng, lk):
    night = bool(lk.get("night"))
    ground = asphalt_mat("lot_asphalt")
    plane("lot_ground", -400, -400, 400, 400, 0.0, ground)
    stone = _noise_mat("lot_kerb", "#a8a49c", "#b6b2aa", scale=70.0, rough=0.85, bump=0.2)
    paint = mat("lot_paint", "#e8e4d8", 0.55)
    mark = mat("lot_mark", "#c9c3b4", 0.8)
    G = Batch("lot_floor")
    for i in range(13):
        x = -60.0 + i * 10.0
        G.box((x, -25.0, 0.06), (0.36, 16.0, 0.12), paint)
    for y in (-33.0, -17.0):
        G.box((0.0, y, 0.06), (120.0, 0.36, 0.12), paint)
    G.box((0.0, -38.0, 0.08), (130.0, 1.4, 0.16), stone)                     # kerb under the fence
    G.box((0.0, 14.0, 0.06), (120.0, 0.5, 0.12), mark)
    for (x, y, w, d) in ((-18.0, -12.0, 5.0, 6.0), (14.0, 4.0, 6.0, 4.0), (26.0, -30.0, 4.0, 5.0)):
        G.box((x, y, 0.07), (w, d, 0.06), mat("lot_stain%d" % int(x), "#3b3a38", 0.7))
    G.build()
    steel = mat("lot_steel", "#8c9298", 0.45)
    F = Batch("lot_fence")
    for i in range(28):
        x = -64.0 + i * 4.8
        F.box((x, -40.0, 3.0), (0.22, 0.22, 6.0), steel)
    for z in (1.4, 3.2, 5.0, 6.0):
        F.box((0.0, -40.0, z), (134.0, 0.1, 0.1), steel)
    F.build()
    lamp = emit_mat("lot_lamp", "#ffe6b0", 2.8)
    W = Batch("lot_wall")
    W.box((-44.0, 6.0, 2.2), (24.0, 1.2, 4.4), concrete_mat("lot_wallstone", "#8f8b83"))
    W.box((46.0, 6.0, 2.2), (22.0, 1.2, 4.4), concrete_mat("lot_wallstone2", "#908c84"))
    W.build()
    K.place("bin", (-26.0, -14.0, 0.05), yaw=12, scale=1.0, occ=True)
    K.place("bin", (28.0, -13.0, 0.05), yaw=-25, scale=1.0, occ=True)
    for (x, y) in ((-48.0, -20.0), (-10.0, -36.0), (34.0, -34.0)):
        K.place("lamp", (x, y, 0.05), yaw=0, scale=1.05)
    K.place("mailbox", (-52.0, 2.0, 0.05), yaw=40, scale=0.9, occ=True)
    houses = ("8881398029", "9870718323", "8990504731")
    for i, x in enumerate((-70.0, -26.0, 22.0, 68.0)):
        K.place(houses[i % 3], (x, -64.0, 0.0), yaw=0, scale=1.1)
    T = Batch("lot_trees")
    leaf, trunk = mat("lot_leaf", "#33684a", 0.85), mat("lot_trunk", "#553826", 0.9)
    for (x, y, s) in ((-82.0, -20.0, 1.8), (84.0, -18.0, 1.7), (-64.0, 26.0, 1.6), (66.0, 28.0, 1.6)):
        lowpoly_pine(T, x, y, s, leaf, trunk, rot=rng.uniform(0, 1))
    for i in range(90):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(105, 300)
        lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
    if night:
        for (x, y) in ((-48.0, -20.0), (-10.0, -36.0), (34.0, -34.0)):
            S.point((x, y, 11.0), "#ffdf9c", 620.0, 1.0)
