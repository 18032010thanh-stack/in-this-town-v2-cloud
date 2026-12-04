"""Glazed entrance from the inside, with open ground for greeting shots."""

from sets import Batch, cutaway, emit_mat, mat, plane
from sets_school import area_light, checker_mat


def build(rng, lk):
    lights = lk.get("lights", 1.0)
    daylight = 0.2 if lk.get("night") or lk.get("name") == "night" else 1.0
    plane("entry_floor", -45, -35, 45, 35, 0,
          checker_mat("entry_tile", "#f3ead6", "#a9bfdc", 3.0))
    cream = mat("entry_cream", "#f6efe0", 0.75)
    teal = mat("entry_teal", "#13a594", 0.6)
    trim = mat("trim", "#ffffff", 0.5)
    dark = mat("entry_frame", "#253e57", 0.38)
    glass = emit_mat("entry_daylight", "#bfe3ff", 0.82 * daylight)
    matting = mat("entry_mat", "#37516a", 0.9)
    amber = mat("entry_accent", "#efb54f", 0.55)
    paved = mat("entry_outside", "#c5c9ce", 0.75)
    grass = mat("entry_verge", "#72a85b", 0.86)

    doors = Batch("entry_glazing")
    doors.box((0, -8.95, 10.75), (42, 0.5, 2.5), cream)
    for x in (-18, -12, -6, 6, 12, 18):
        doors.box((x, -8.97, 4.7), (5.6, 0.25, 9.35), glass)
        doors.box((x + 2.8, -8.75, 4.7), (0.26, 0.36, 9.4), dark)
        doors.box((x, -8.72, 4.45), (5.6, 0.35, 0.24), dark)
    for x in (-3.1, 3.1):
        doors.box((x, -8.74, 4.65), (0.42, 0.54, 9.3), dark)
    doors.box((0, -8.75, 9.28), (42, 0.46, 0.55), trim)
    doors.box((0, -8.48, 10.4), (6.5, 0.2, 0.7), amber)
    cutaway(doors.build(), (0, -9, 0), (0, 1, 0))

    floor = Batch("entry_floor_details")
    floor.box((0, -6.25, 0.02), (8.2, 4.6, 0.04), matting)
    floor.box((0, -14, 0.03), (8.2, 10, 0.06), paved)
    floor.box((0, -23, 0.02), (42, 8, 0.04), grass)
    for x in (-17.5, 17.5):
        floor.box((x, -5, 5.2), (1.35, 1.35, 10.4), teal)
        floor.box((x, -5, 0.35), (1.7, 1.7, 0.7), trim)
    floor.build()
    ceiling = Batch("entry_ceiling")
    ceiling.box((0, 0.5, 12.2), (76, 76, 0.4), mat("entry_plaster", "#f4f4f6", 0.8))
    panel = emit_mat("entry_ceiling_panel", "#fff5df", 2.4 * lights)
    for x in (-10, 0, 10):
        ceiling.box((x, -3, 11.95), (5.8, 2.0, 0.12), panel)
        area_light((x, -7.6, 8.2), (5, 3), 440 * daylight, "#e4f5ff",
                   rot=(1.15, 0, 0))
        area_light((x, 6, 8.5), (6, 3), 520 * lights,
                   color="#fff4e6", rot=(-0.38, 0, 0))
    cutaway(ceiling.build(shadows=False), (0, 0, 12), (0, 0, -1))
