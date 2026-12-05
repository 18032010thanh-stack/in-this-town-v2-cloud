"""town_alley: the narrow service alley behind the main street (saved set; metadata in town_alley.json).

Two brick buildings run along x = +-8.5 from y -70 to y +40, so the default camera looks straight down the
alley and it vanishes into the dark. Fire escapes, drain pipes, back doors, warm windows, bins, puddles and one
working lamp. Night by default; the lit windows carry the faces.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, box, emit_mat, mat, plane, _noise_mat, _brick_mat, concrete_mat, lowpoly_pine


def _facade(B, x, inner, side, brick, dark, sill, glass, door_m, pipe, rng):
    """One building wall along the alley: inner = face x of the wall, side = +1 for the wall on +x."""
    h, y0, y1 = 26.0, -70.0, 40.0
    B.box((x, (y0 + y1) / 2, h / 2), (7.0, y1 - y0, h), brick)
    B.box((inner + side * 0.35, (y0 + y1) / 2, 0.45), (0.9, y1 - y0, 0.9), dark)          # plinth
    B.box((inner + side * 0.2, (y0 + y1) / 2, h - 0.6), (0.7, y1 - y0, 1.2), dark)        # cornice
    y = y0 + 6.0
    k = 0
    while y < y1 - 4.0:
        w, hh = 2.6, 3.4
        z = 15.0 if k % 2 else 8.0
        if k % 5 == 0:
            B.box((inner + side * 0.2, y, z), (0.5, 3.6, 6.2), door_m)                   # back door
            B.box((inner + side * 0.55, y, z + 3.3), (0.3, 3.9, 0.4), sill)
            B.box((inner + side * 0.6, y, z - 1.6), (0.2, 2.4, 2.6), dark)
        else:
            B.box((inner + side * 0.25, y, z), (0.5, w + 0.5, hh + 0.5), sill)          # window frame
            if (k * 7 + int(y)) % 3:
                B.box((inner + side * 0.45, y, z), (0.4, w, hh), glass)
            else:
                B.box((inner + side * 0.45, y, z), (0.4, w, hh), dark)
            if k % 3 == 1:
                B.box((inner + side * 1.1, y, z - 2.4), (1.6, 2.2, 0.4), dark)          # window ledge / AC
        y += rng.uniform(7.0, 10.0)
        k += 1
    for yy in (-52.0, -18.0, 14.0):
        B.box((inner + side * 0.5, yy, 13.0), (0.5, 0.5, 26.0), pipe)                  # drain pipes
        B.box((inner + side * 0.6, yy, 1.4), (0.6, 1.4, 0.5), pipe)
    for yy in (-38.0, 4.0):
        B.box((inner + side * 0.9, yy, 12.0), (1.4, 7.0, 0.25), dark)                  # fire escape landings
        B.box((inner + side * 0.9, yy, 15.0), (1.4, 7.0, 0.25), dark)
        for dz in (12.0, 15.0):
            B.box((inner + side * 1.6, yy, dz + 0.9), (0.14, 7.0, 1.8), dark)


def build(rng, lk):
    night = bool(lk.get("night"))
    brick_a = _brick_mat("alley_brick_a", "#7d5a4c", "#6b4a3f", "#c9bdb2", scale=2.2)
    brick_b = _brick_mat("alley_brick_b", "#6a6f7a", "#5b606b", "#b9bec7", scale=2.4)
    stone = concrete_mat("alley_ground", "#8b8781")
    plane("alley_ground", -120, -220, 120, 160, 0.0, stone)
    wet = _noise_mat("alley_wet", "#6f6d68", "#7b7974", scale=55.0, rough=0.55, bump=0.2)
    G = Batch("alley_floor")
    G.box((0, -18.0, 0.06), (15.0, 116.0, 0.12), wet)
    G.box((0, -18.0, 0.07), (0.7, 116.0, 0.14), mat("alley_drain", "#5b5852", 0.7))
    G.build()
    dark = mat("alley_dark", "#3c3a38", 0.7)
    door_m = mat("alley_door", "#4e6b52", 0.7)
    pipe = mat("alley_pipe", "#8e8f90", 0.5)
    sill = mat("alley_sill", "#b9ae9c", 0.8)
    glass = emit_mat("alley_window", "#ffcf87", 1.5 if night else 0.9)
    B = Batch("alley_buildings")
    _facade(B, -12.0, -8.5, 1, brick_a, dark, sill, glass, door_m, pipe, rng)
    _facade(B, 12.0, 8.5, -1, brick_b, dark, sill, glass, door_m, pipe, rng)
    B.build()
    D = Batch("alley_dressing")
    metal = mat("alley_metal", "#7a7f84", 0.45)
    for (x, y, yaw) in ((-6.2, -12.0, 15), (6.0, -24.0, -20), (-6.0, 6.0, 5)):
        D.box((x, y, 1.5), (2.3, 2.3, 3.0), mat("alley_bin", "#3f6b4a", 0.6), yaw)
        D.box((x, y, 3.1), (2.5, 2.5, 0.3), mat("alley_bin_lid", "#2f523a", 0.6), yaw)
    for (x, y) in ((-4.0, -30.0), (5.0, -40.0), (-2.0, 10.0)):
        D.box((x, y, 0.08), (4.4, 4.4, 0.06), emit_mat("alley_puddle", "#9fb6c6", 0.25))
    D.box((0.0, -52.0, 3.0), (17.0, 0.4, 6.0), metal)                               # chain gate at the far end
    for i in range(9):
        D.box((-7.6 + i * 1.9, -52.0, 3.0), (0.2, 0.5, 6.0), metal)
    D.box((0.0, 38.0, 0.6), (17.0, 1.2, 1.2), metal)
    D.build()
    K.place("bin", (-6.4, 2.0, 0.05), yaw=10, scale=1.0, occ=True)
    K.place("bin", (6.2, -6.0, 0.05), yaw=-10, scale=1.0, occ=True)
    K.place("lamp", (-3.6, -16.0, 0.05), yaw=90, scale=0.9)
    K.place("mailbox", (6.6, 12.0, 0.05), yaw=-90, scale=0.9, occ=True)
    if night:
        S.point((-3.6, -16.0, 10.6), "#ffcf87", 900.0, 0.9)
        S.point((0.0, -40.0, 6.0), "#ffb27a", 260.0, 0.6)

