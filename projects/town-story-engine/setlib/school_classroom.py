"""Classroom with a clear foreground aisle and a visible empty desk."""

from sets import Batch, cutaway, emit_mat, mat, plane
from sets_school import area_light, checker_mat, posters


def build(rng, lk):
    lights = lk.get("lights", 1.0)
    daylight = 0.2 if lk.get("night") or lk.get("name") == "night" else 1.0
    floor = checker_mat("class_floor", "#eae2cf", "#b5d5d1", 3.0)
    plane("classroom_floor", -48, -45, 48, 45, 0, floor)
    cream = mat("classroom_cream", "#f6efe0", 0.75)
    mint = mat("classroom_mint", "#3fc0a8", 0.6)
    trim = mat("trim", "#ffffff", 0.5)
    wood = mat("classroom_wood", "#b9773f", 0.55)
    slate = mat("classroom_board", "#235645", 0.75)
    steel = mat("classroom_steel", "#718399", 0.38)
    glass = emit_mat("classroom_window", "#bfebff", 1.4 * daylight)
    colors = [mat("classroom_poster_" + color, color, 0.65)
              for color in ("#ffc93c", "#ff6f3c", "#2ec4ff", "#7b5cff")]

    back = Batch("classroom_board_wall")
    back.box((0, -11.25, 6), (40, 0.5, 12), cream)
    back.box((0, -10.98, 2.2), (40, 0.14, 4.4), mint)
    back.box((0, -10.68, 7), (16, 0.36, 5.1), wood)
    back.box((0, -10.45, 7), (15.4, 0.14, 4.5), slate)
    back.box((0, -10.29, 4.63), (15.5, 0.45, 0.13), trim)
    for x in (-5.4, -2.4, 0.6):
        back.box((x, -10.36, 7.9), (1.8, 0.04, 0.10), trim)
        back.box((x, -10.36, 7.2), (1.2, 0.04, 0.10), trim)
    posters(back, rng, -18, -10, -10.88, 5.1, 9.0, 1, colors, every=(3.0, 4.0))
    cutaway(back.build(), (0, -11, 0), (0, 1, 0))

    for side in (-1, 1):
        wall = Batch("classroom_window_wall")
        wall.box((side * 20.25, 0.5, 6), (0.5, 23, 12), cream)
        wall.box((side * 19.98, 0.5, 2.2), (0.14, 23, 4.4), mint)
        for y in (-7, 0, 7):
            wall.box((side * 19.85, y, 7.1), (0.24, 5.6, 4.9), trim)
            wall.box((side * 19.68, y, 7.1), (0.14, 5.15, 4.45), glass)
            wall.box((side * 19.56, y, 7.1), (0.12, 0.18, 4.45), trim)
        cutaway(wall.build(), (side * 20, 0, 0), (-side, 0, 0))

    desks = Batch("classroom_desks")
    for y in (-8.0, -5.7):
        for x in (-12, -6, 0, 6, 12):
            desks.box((x, y, 2.85), (3.7, 1.55, 0.28), wood)
            for dx in (-1.45, 1.45):
                desks.box((x + dx, y, 1.35), (0.18, 1.05, 2.7), steel)
            desks.box((x, y - 1, 1.5), (1.65, 0.85, 0.22), mint)
            desks.box((x, y - 1.38, 2.08), (1.65, 0.14, 1.35), mint)
            desks.box((x, y - 1.0, 0.69), (0.5, 0.58, 1.38), steel)
    desks.build()
    ceiling = Batch("classroom_ceiling")
    plaster = mat("classroom_ceiling", "#f4f4f6", 0.8)
    panel = emit_mat("classroom_ceiling_panel", "#fffaf0", 2.6 * lights)
    ceiling.box((0, 0, 12.2), (76, 76, 0.4), plaster)
    for x in (-12, 0, 12):
        for y in (-7, 3):
            ceiling.box((x, y, 11.95), (5.8, 1.95, 0.12), panel)
    cutaway(ceiling.build(shadows=False), (0, 0, 12), (0, 0, -1))
    for x in (-12, 0, 12):
        area_light((x, 0.5, 11.6), (7, 3), 760 * lights)
