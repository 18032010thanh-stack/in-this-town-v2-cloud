"""Recess courtyard with the school's red brick and a clear paved stage."""

from sets import Batch, concrete_mat, emit_mat, grass_mat, mat, plane
from sets_school import _brick_mat, _round_tree


def build(rng, lk):
    plane("courtyard_paving", -24, -17, 24, 20, 0, concrete_mat("courtyard_concrete"))
    plane("courtyard_ground", -120, -120, 120, 120, -0.08, grass_mat("courtyard_grass"))
    brick = _brick_mat("courtyard_brick", "#c4523f", "#b14634", "#efe2da", scale=1.4)
    trim = mat("trim", "#ffffff", 0.5)
    daylight = 0.2 if lk.get("night") or lk.get("name") == "night" else 1.0
    glass = emit_mat("courtyard_glass", "#bfe3ff", 0.7 * daylight)
    wood = mat("courtyard_wood", "#b9773f", 0.55)
    metal = mat("courtyard_steel", "#42556d", 0.46)
    tree = mat("courtyard_leaf", "#66ad50", 0.8)
    trunk = mat("courtyard_bark", "#845b37", 0.8)

    yard = Batch("school_courtyard")
    yard.box((-15, -20, 6), (28, 4.0, 12), brick)
    yard.box((-15, -17.87, 11.7), (28, 0.8, 0.48), trim)
    for x in (-24, -17, -10, -3):
        yard.box((x, -17.94, 6.9), (4.8, 0.18, 4.5), trim)
        yard.box((x, -17.81, 6.9), (4.35, 0.14, 4.05), glass)
    yard.box((15, -17.7, 1.1), (32, 0.7, 2.2), brick)
    yard.box((15, -17.7, 2.29), (32, 0.91, 0.22), trim)
    for x in (-17, 17):
        yard.box((x, -9.3, 1.15), (6.5, 1.6, 0.25), wood)
        yard.box((x, -10, 2.0), (6.5, 0.22, 1.2), wood)
        for dx in (-2.6, 2.6):
            yard.box((x + dx, -9.3, 0.53), (0.26, 1.15, 1.06), metal)
    for x, y in ((-22, -12), (15, -13), (23, -10), (20, -23)):
        yard.box((x, y, 0.3), (5.5, 5.5, 0.6), brick)
        _round_tree(yard, x, y, 0.75, tree, trunk, rng)
    yard.build()
