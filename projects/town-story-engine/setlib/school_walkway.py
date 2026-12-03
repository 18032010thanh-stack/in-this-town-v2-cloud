"""Open-sided covered path joining the school buildings."""

from sets import Batch, concrete_mat, grass_mat, mat, plane
from sets_school import _brick_mat, _round_tree


def build(rng, lk):
    concrete = concrete_mat("walk_concrete")
    plane("walk_path", -44, -4.8, 44, 5, 0, concrete)
    plane("walk_lawn", -100, -90, 100, 90, -0.06, grass_mat("walk_lawn"))
    brick = _brick_mat("walk_brick", "#c4523f", "#b14634", "#efe2da", scale=1.4)
    trim = mat("trim", "#ffffff", 0.5)
    teal = mat("walk_teal", "#138d85", 0.55)
    frame = Batch("walkway_canopy")
    frame.box((0, -0.8, 9.7), (56, 11, 0.65), teal)
    frame.box((0, 4.6, 9.58), (56, 0.45, 0.35), trim)
    for x in (-24, -16, -8, 0, 8, 16, 24):
        frame.box((x, -4.0, 4.7), (0.65, 0.65, 9.4), teal)
        frame.box((x, -4.0, 0.35), (1.2, 1.2, 0.7), trim)
    frame.box((0, -8, 0.8), (51, 0.8, 1.6), brick)
    frame.box((0, -8, 1.67), (51, 1, 0.2), trim)
    leaf = mat("walk_leaf", "#66ad50", 0.83)
    trunk = mat("walk_bark", "#845b37", 0.78)
    for x, y in ((-19, -13), (-7, -15), (6, -13), (19, -16)):
        _round_tree(frame, x, y, 1.05, leaf, trunk, rng)
    frame.build()
