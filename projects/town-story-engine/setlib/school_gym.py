"""Indoor school court with a clear center for group blocking."""

from math import cos, sin, tau

from sets import Batch, cutaway, emit_mat, mat, plane
from sets_school import area_light


def build(rng, lk):
    lights = lk.get("lights", 1.0)
    maple = mat("gym_maple", "#d5a671", 0.48)
    maple_alt = mat("gym_maple_alt", "#dfb882", 0.52)
    cream = mat("gym_cream", "#f6efe0", 0.77)
    teal = mat("gym_teal", "#278e9c", 0.59)
    white = mat("trim", "#ffffff", 0.5)
    navy = mat("gym_court", "#245168", 0.55)
    orange = mat("gym_rim", "#eb7238", 0.4)
    plane("gym_floor", -56, -50, 56, 50, 0, maple)
    court = Batch("gym_lines")
    for x in range(-22, 23, 2):
        court.box((x, 0, 0.008), (0.96, 44, 0.015), maple_alt)
    for x in (-17, 17):
        court.box((x, 0, 0.025), (0.2, 30, 0.02), navy)
    for y in (-15, 15):
        court.box((0, y, 0.025), (34, 0.2, 0.02), navy)
    court.box((0, 0, 0.027), (34, 0.17, 0.02), white)
    for tick in range(36):
        angle = tau * tick / 36
        court.box((5 * cos(angle), 5 * sin(angle), 0.032), (0.88, 0.14, 0.02),
                  white, yaw=angle + tau / 4)
    court.build()

    back = Batch("gym_bleachers")
    back.box((0, -19.2, 7), (54, 0.4, 14), cream)
    back.box((0, -18.94, 2.5), (54, 0.1, 5), teal)
    for x in (-16, 16):
        for row in range(3):
            back.box((x, -17.8 + (2 - row) * 1.1, (row + 1) * 0.45),
                     (12, 1.3, (row + 1) * 0.9), teal)
    back.box((0, -18.35, 9.35), (5.4, 0.3, 3.4), white)
    back.box((0, -18.1, 9.35), (5.0, 0.13, 3.0), teal)
    back.box((0, -17.2, 8.14), (1.8, 1.15, 0.11), orange)
    cutaway(back.build(), (0, -19, 0), (0, 1, 0))
    roof = Batch("gym_ceiling")
    roof.box((0, 0, 14.2), (84, 84, 0.4), cream)
    panel = emit_mat("gym_panel", "#fff8e6", 2.5 * lights)
    for x in (-14, 0, 14):
        for y in (-9, 5):
            roof.box((x, y, 13.95), (6.2, 2.4, 0.12), panel)
            area_light((x, y, 13.5), (6, 3), 850 * lights)
    cutaway(roof.build(shadows=False), (0, 0, 14), (0, 0, -1))
