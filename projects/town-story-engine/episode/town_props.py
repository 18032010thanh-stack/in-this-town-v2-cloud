"""Episode props the upstream library has no builder for: a wheelie bin, its lid, a loudspeaker, the town
ice-cream van, a town car and Bo's bread basket. Same contract as proplib: a root empty, base at z=0, front +y,
1 unit = 1 stud; sizes live in episode/install.py so propinfo.grip() and plan.json agree.
"""
import math

import bpy

import sets as S


def _root(name, parent=None):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    if parent is not None:
        root.parent = parent
    return root


def build_prop(name, parent=None):
    root = _root(name, parent)
    steel = S.mat("town_steel", "#b7bec6", 0.35)
    dark = S.mat("town_dark", "#2c3138", 0.55)
    rubber = S.mat("town_rubber", "#23262a", 0.85)
    cream = S.mat("town_cream", "#f4ead6", 0.6)
    red = S.mat("town_red", "#cf4b3e", 0.55)
    green = S.mat("town_green", "#3f7a52", 0.6)
    mint = S.mat("town_mint", "#9fd8c4", 0.55)
    wood = S.mat("town_wood", "#b98a55", 0.75)
    glass = S.emit_mat("town_glass", "#bfe4ff", 0.6)
    lamp = S.emit_mat("town_lamp", "#ffe9b0", 2.4)
    head = S.emit_mat("town_headlight", "#fff4d0", 3.0)

    def part(label, loc, dims, material, yaw=0.0, pitch=0.0):
        ob = S.box(name + " " + label, loc, dims, material, yaw)
        ob.parent = root
        if pitch:
            ob.rotation_euler.x = math.radians(pitch)
        return ob

    if name == "town_bin":
        part("body", (0, 0, 1.7), (2.3, 2.1, 3.3), green)
        part("rim", (0, 0, 3.45), (2.5, 2.3, 0.24), S.mat("town_bin_rim", "#2f5c3f", 0.6))
        part("foot", (0, 0, 0.12), (2.1, 1.9, 0.24), dark)
        for sx in (-0.85, 0.85):
            part("wheel", (sx, -0.95, 0.35), (0.5, 0.5, 0.5), rubber, 0, 0)
        part("handle", (0, 1.12, 2.9), (1.4, 0.18, 0.2), dark)
    elif name == "town_lid":
        part("disc", (0, 0, 0), (2.5, 0.26, 2.5), S.mat("town_lid", "#3f7a52", 0.55))
        part("lip", (0, 0.02, 0), (2.66, 0.1, 2.66), dark)
        part("grip", (0, 0.16, 0.0), (0.9, 0.3, 0.34), dark)
        part("hinge", (0, -0.16, -0.95), (1.2, 0.3, 0.3), steel)
    elif name == "town_speaker":
        part("cabinet", (0, 0, 2.6), (3.2, 2.2, 4.4), dark)
        part("grille", (0, 0.9, 2.6), (2.6, 0.2, 3.4), S.mat("town_grille", "#4a5058", 0.5))
        part("horn", (0, 0.2, 5.3), (2.4, 2.0, 1.4), dark, 0, -12)
        part("mouth", (0, 1.05, 5.2), (2.0, 0.3, 1.1), steel)
        part("base", (0, 0, 0.2), (3.4, 2.6, 0.4), steel)
        part("led", (0.9, 1.02, 4.2), (0.3, 0.1, 0.3), lamp)
    elif name == "town_van":
        part("chassis", (0, 0, 0.9), (11.0, 4.4, 0.6), dark)
        part("body", (0, 0, 2.9), (9.8, 4.4, 3.6), cream)
        part("cab", (0, 0, 2.6), (4.0, 4.2, 3.2), mint)
        part("windshield", (0, 2.12, 3.1), (3.4, 0.2, 1.8), glass)
        part("sidewindow", (-1.9, 2.14, 3.2), (1.6, 0.14, 1.4), glass)
        part("window", (2.4, 2.2, 2.9), (4.2, 0.2, 2.2), dark)
        part("counter", (2.4, 2.65, 1.9), (4.4, 0.5, 0.3), steel)
        part("awning", (2.4, 2.5, 4.3), (4.8, 1.6, 0.22), red, 0, -14)
        for i in range(4):
            part("awning_stripe", (0.8 + i * 1.1, 3.3, 3.9), (0.5, 0.16, 0.9), cream)
        part("roof", (0, 0, 4.85), (10.0, 4.5, 0.3), mint)
        part("cone", (2.4, 0, 6.4), (0.5, 0.5, 2.4), cream, 0, 18)
        part("scoop", (2.4, 0, 7.7), (1.5, 1.5, 1.3), S.mat("town_pink", "#f2a0b4", 0.6))
        part("speaker", (-2.2, 0, 6.1), (2.2, 2.0, 2.0), dark)
        part("speaker_face", (-2.2, 1.02, 6.1), (1.8, 0.2, 1.6), steel)
        for sx in (-3.6, 0.2, 3.4):
            for sy in (-2.25, 2.25):
                part("wheel", (sx, sy, 0.75), (1.5, 1.5, 1.5), rubber)
        for sy in (-2.24, 2.24):
            part("headlight", (4.9, sy, 2.2), (0.3, 0.9, 0.7), head)
        part("bumper", (5.05, 0, 1.35), (0.4, 4.3, 0.6), steel)
    elif name == "town_car":
        part("body", (0, 0, 1.35), (9.0, 4.2, 1.8), red)
        part("cabin", (-0.4, 0, 2.55), (4.6, 3.9, 1.7), cream)
        part("windshield", (1.95, 0, 2.5), (0.2, 3.4, 1.4), glass)
        part("rear", (-2.75, 0, 2.5), (0.2, 3.4, 1.3), glass)
        part("bumper", (4.55, 0, 0.95), (0.35, 4.1, 0.7), steel)
        part("bumper", (-4.55, 0, 0.95), (0.35, 4.1, 0.7), steel)
        for sx in (-3.0, 2.9):
            for sy in (-2.1, 2.1):
                part("wheel", (sx, sy, 0.7), (1.4, 1.4, 1.4), rubber)
        for sy in (-1.5, 1.5):
            part("headlight", (4.5, sy, 1.5), (0.25, 0.8, 0.55), head)
        for sy in (-1.5, 1.5):
            part("taillight", (-4.5, sy, 1.5), (0.25, 0.8, 0.5), S.emit_mat("town_tail", "#e0533f", 1.8))
    elif name == "town_basket":
        part("base", (0, 0, 0.12), (1.9, 1.4, 0.24), wood)
        for sx in (-0.85, 0.85):
            part("side", (sx, 0, 0.42), (0.14, 1.4, 0.6), wood)
        for sy in (-0.63, 0.63):
            part("side", (0, sy, 0.42), (1.9, 0.14, 0.6), wood)
        for i, (dx, dy) in enumerate(((-0.45, -0.25), (0.35, 0.2), (-0.1, 0.3))):
            part("loaf", (dx, dy, 0.62), (0.9, 0.55, 0.42), S.mat("town_bread", "#d6a35c", 0.8), 12 * i)
    elif name == "town_cone":
        part("cone", (0, 0, 1.5), (0.3, 0.3, 3.0), S.mat("town_cone", "#e08a3c", 0.7))
        part("scoop", (0, 0, 3.4), (1.5, 1.5, 1.3), S.mat("town_scoop", "#f6c8d4", 0.6))
    elif name == "town_stall":
        cloth = S.mat("town_cloth", "#c8544c", 0.7)
        part("top", (0, 0, 3.0), (5.2, 3.0, 0.26), cloth)
        part("edge", (0, 1.55, 3.0), (5.2, 0.18, 0.34), cream)
        for sx in (-2.25, 2.25):
            for sy in (-1.25, 1.25):
                part("leg", (sx, sy, 1.45), (0.32, 0.32, 2.9), wood)
                # cotton wrapped round the table leg, the market's answer to a blind monster
                for k, z in enumerate((0.45, 0.95, 1.45, 1.95)):
                    part("cotton", (sx, sy, z), (0.62 - 0.04 * k, 0.62 - 0.04 * k, 0.5),
                         S.mat("town_cotton", "#fbf7f0", 0.95), 45 if k % 2 else 0)
        for i, dx in enumerate((-1.5, -0.2, 1.1)):
            part("loaf", (dx, 0.15, 3.34), (1.1, 0.7, 0.42), S.mat("town_bread", "#d6a35c", 0.8), 6 * i)
    elif name == "town_bin_gift":
        fluff = S.mat("town_cotton", "#fbf7f0", 0.95)
        part("body", (0, 0, 1.7), (2.3, 2.1, 3.3), green)
        part("rim", (0, 0, 3.45), (2.5, 2.3, 0.24), S.mat("town_bin_rim", "#2f5c3f", 0.6))
        part("foot", (0, 0, 0.12), (2.1, 1.9, 0.24), dark)
        for sx in (-0.85, 0.85):
            part("wheel", (sx, -0.95, 0.35), (0.5, 0.5, 0.5), rubber)
        part("handle", (0, 1.12, 2.9), (1.4, 0.18, 0.2), dark)
        part("cushion", (0, 0, 0.85), (2.05, 1.85, 0.6), fluff)
        part("cushion_top", (0, 0, 1.18), (1.7, 1.5, 0.22), fluff, 8)
        part("glass", (0.2, 1.06, 2.35), (1.3, 0.1, 1.05), glass)
        part("frame_top", (0.2, 1.1, 2.95), (1.5, 0.12, 0.14), cream)
        part("frame_bottom", (0.2, 1.1, 1.78), (1.5, 0.12, 0.14), cream)
        for sx in (-0.55, 0.95):
            part("frame_side", (0.2 + sx, 1.1, 2.35), (0.14, 0.12, 1.2), cream)
        part("bow", (0, 1.08, 3.55), (1.1, 0.16, 0.5), red)
        part("bow_side", (-0.62, 1.08, 3.55), (0.5, 0.14, 0.34), red, 18)
        part("bow_side", (0.62, 1.08, 3.55), (0.5, 0.14, 0.34), red, -18)
    elif name == "town_slipper":
        fluff = S.mat("town_cotton", "#fbf7f0", 0.95)
        pink = S.mat("town_slipper", "#f0a9bd", 0.7)
        for sx in (-0.85, 0.85):
            part("sole", (sx, 0, 0.14), (1.4, 2.7, 0.28), pink)
            part("heel", (sx, -0.75, 0.42), (1.45, 0.9, 0.55), fluff)
            part("toe", (sx, 0.95, 0.34), (1.4, 1.15, 0.45), fluff)
            part("rim", (sx, -0.1, 0.5), (1.32, 0.5, 0.3), fluff)
    elif name == "town_beacon":
        part("pole", (0, 0, 2.4), (0.26, 0.26, 4.8), steel)
        part("housing", (0, 0.1, 5.05), (1.15, 0.5, 1.05), dark)
        part("lens", (0, 0.38, 5.05), (0.9, 0.14, 0.8), S.emit_mat("town_beaconlens", "#ffd35a", 3.2))
        part("cap", (0, 0.1, 5.66), (1.25, 0.58, 0.18), steel)
    else:
        raise ValueError("unknown town prop %r" % name)
    return root
