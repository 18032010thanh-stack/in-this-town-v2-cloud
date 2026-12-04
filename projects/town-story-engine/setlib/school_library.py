"""A school reading room with a clear aisle and open reading area."""

from sets import Batch, cutaway, emit_mat, mat, plane
from sets_school import area_light, checker_mat


def build(rng, lk):
    lights = lk.get("lights", 1.0)
    floor = checker_mat("library_tile", "#e9e3cd", "#b9c8b1", 4)
    plane("library_floor", -44, -42, 44, 42, 0, floor)
    cream = mat("library_cream", "#f6efe0", 0.8)
    mint = mat("library_mint", "#3fc0a8", 0.6)
    oak = mat("library_oak", "#b9773f", 0.6)
    trim = mat("trim", "#ffffff", 0.5)
    colors = [mat("library_book_" + color, color, 0.7)
              for color in ("#dd5b4e", "#efb54f", "#2975b5", "#5aa378", "#9972b7")]
    walls = Batch("library_back")
    walls.box((0, -11.2, 6), (44, 0.4, 12), cream)
    walls.box((0, -10.97, 2.3), (44, 0.12, 4.6), mint)
    for x in (-12, 0, 12):
        walls.box((x, -10.2, 3.45), (8, 0.34, 6.9), oak)
        for z in (0.3, 2.3, 4.3, 6.3):
            walls.box((x, -9.48, z), (8.2, 1.7, 0.19), oak)
            if z == 6.3:
                continue
            for column in range(10):
                height = rng.uniform(1.05, 1.62)
                walls.box((x - 3.25 + column * 0.72, -9.27, z + 0.12 + height / 2),
                          (0.5, 0.85, height), rng.choice(colors))
    cutaway(walls.build(), (0, -11, 0), (0, 1, 0))

    furniture = Batch("library_reading")
    furniture.box((0, -0.2, 0.025), (11, 8.8, 0.05), mat("reading_rug", "#275f84", 0.92))
    for x in (-10, 10):
        furniture.box((x, -5.8, 2.5), (5.0, 2.5, 0.28), oak)
        for dx in (-1.95, 1.95):
            furniture.box((x + dx, -5.8, 1.2), (0.25, 1.86, 2.4), oak)
    furniture.build()
    ceiling = Batch("library_ceiling")
    ceiling.box((0, 0, 12.2), (76, 72, 0.4), trim)
    panel = emit_mat("library_panel", "#fff5df", 2.1 * lights)
    for x in (-12, 0, 12):
        ceiling.box((x, 0, 11.95), (6, 3, 0.12), panel)
        area_light((x, 0, 11.6), (6, 3), 740 * lights)
    cutaway(ceiling.build(shadows=False), (0, 0, 12), (0, 0, -1))
