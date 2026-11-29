"""Additional set and moving props for Cú Nhảy Lên Mái."""
import math
from pathlib import Path

import bpy
from mathutils import Vector
from sets import Batch, box, emit_mat, mat, _noise_mat as noise_mat


def natural_assets():
    folder = Path(__file__).resolve().parents[3] / "bounce/clips/production/harbor-assets"
    if not folder.is_dir():
        raise FileNotFoundError("Harbor asset artifact is missing")
    nt = bpy.context.scene.world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(folder / "lakeside.hdr"), check_existing=True)
    for node in nt.nodes:
        if node.type == "BACKGROUND" and node.inputs["Color"].is_linked:
            nt.links.new(env.outputs["Color"], node.inputs["Color"])
            break
    for asset, places in (
        ("pine_sapling_small", [(-15, -19, -1, 8), (14, -22, -1, 9), (-23, -18, -1, 10),
                                (27, -23, -1, 10), (31, -27, -1, 7), (-29, -25, -1, 8)]),
        ("boulder_01", [(-15, -13, -1.75, 2.7), (19, -12, -1.75, 3.0),
                        (-22, -19, -1.7, 2.8), (14, -11, -1.8, 2.1)]),
    ):
        existing = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(folder / asset / "scene.gltf"))
        imported = set(bpy.data.objects) - existing
        meshes = [obj for obj in imported if obj.type == "MESH"]
        if not meshes:
            raise ValueError(f"{asset} contains no meshes")
        # Keep texture detail and the silhouette while removing thin interior geometry.
        ratio = 0.09 if asset == "pine_sapling_small" else 0.18
        for obj in meshes:
            if len(obj.data.polygons) < 1500:
                continue
            bpy.context.view_layer.objects.active = obj
            modifier = obj.modifiers.new("Harbor background LOD", "DECIMATE")
            modifier.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.context.view_layer.update()
        coords = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
        low = Vector(tuple(min(v[i] for v in coords) for i in range(3)))
        high = Vector(tuple(max(v[i] for v in coords) for i in range(3)))
        center = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
        size = max(high - low)
        matrices = [(obj, obj.matrix_world.copy()) for obj in meshes]
        for x, y, z, width in places:
            for original, matrix in matrices:
                obj = original.copy()
                bpy.context.scene.collection.objects.link(obj)
                obj.parent = None
                obj.matrix_world = matrix
                obj.location = (matrix.translation - center) * (width / size) + Vector((x, y, z))
                obj.scale *= width / size
        for obj in imported:
            bpy.data.objects.remove(obj, do_unlink=True)


def build(rng, look):
    wood = noise_mat("weathered timber", "#634c36", "#ae9271", 15)
    ground = noise_mat("lakeshore earth", "#414638", "#6d745d", 8)
    stone = noise_mat("shore rock", "#515b57", "#97978b", 9)
    water = mat("lake water", "#397988", 0.23)
    nodes = water.node_tree.nodes
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 17
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.085
    water.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    water.node_tree.links.new(bump.outputs["Normal"], nodes.get("Principled BSDF").inputs["Normal"])
    b = Batch("working harbor")
    b.box((0, -55, -2.2), (320, 120, 0.4), water)
    b.box((0, 23, -0.65), (170, 34, 1.28), ground)
    b.box((-24, -30, -1.6), (24, 22, 0.9), ground)
    b.box((26, -34, -1.6), (28, 24, 0.9), ground)
    for y in range(-3, 7):
        b.box((0, y + 0.45, -0.18), (53, 0.87, 0.36), wood)
    paint = mat("jump line paint", "#e4d5a8", 0.94)
    for x in range(-12, 13):
        b.box((x, -1.75, .007), (.82, .12, .02), paint)
    b.box((0, -16, -0.22), (86, 2.0, 0.44), wood)
    for x in range(-40, 41, 4):
        b.box((x, -16, -1.0), (.4, .4, 2.1), wood)
    for x in (-13, 14, 22):
        b.box((x, -11, -.2), (6, 5.8, .4), wood)
    for x in range(-25, 26, 5):
        b.box((x, -3.1, -0.5), (0.42, 0.42, 3.8), wood)
        b.box((x, 6, 0.4), (0.55, 0.55, 1.8), wood)
    for x in (-21, -13, 15, 23):
        b.box((x, -8, 1.4), (5.1, 2.8, 0.25), wood)
        b.box((x, -8, 4.1), (5.5, 3.5, 0.22), mat("market canvas", "#ad634c", 0.84))
        for xx in (-2.4, 2.4):
            for yy in (-1.2, 1.2):
                b.box((x + xx, yy - 8, 0.9), (0.17, 0.17, 6.4), wood)
        for j in range(6):
            b.box((x + rng.uniform(-2, 2), rng.uniform(-9, -7), 0.2),
                  (0.9, 0.7, 0.7), wood, rng.random() * 3)
    for i in range(60):
        side = -1 if i % 2 else 1
        x, y = side * rng.uniform(14, 35), rng.uniform(-34, -19)
        radius = rng.uniform(0.35, 2.0)
        b.cone((x, y, -1.2), radius, radius * 0.4, radius * 0.8, stone, sides=9)
    bark = mat("shore alder trunks", "#5c5140", 0.97)
    leaves = [mat("shore canopy " + h, h, .92) for h in ("#566843", "#6d8050", "#394f43")]
    for i in range(34):
        side = -1 if i % 2 else 1
        x, y = side * rng.uniform(17, 36), rng.uniform(-39, -25)
        height = rng.uniform(5, 10)
        b.cone((x, y, height * 0.44 - 1.25), .34, .12, height * .88, bark, sides=9)
        for j in range(4):
            b.cone((x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), height - j * .72 - 1.25),
                   .65 + j * .48, .3, 2.35, leaves[j % 3], sides=10, rot=i)
    b.build()
    natural_assets()


def build_prop(name):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    brown = mat("harbor oak", "#865e43", .74)
    iron = mat("harbor steel", "#33454a", .45)
    cream = mat("painted hull", "#e2d6bd", .75)
    teal = mat("harbor teal", "#337b78", .65)
    red = mat("harbor red", "#d25638", .65)

    def part(label, loc, dims, material, yaw=0, pitch=0):
        o = box(name + " " + label, loc, dims, material, yaw)
        o.parent = root
        o.rotation_euler.x = pitch
        return o

    if name == "lake_house":
        part("float", (0, 0, -2.55), (9, 6.5, .55), iron)
        part("cabin", (0, 0, -1.55), (7.4, 5.1, 1.95), cream)
        for x in (-2.05, 2.05):
            part("window", (x, 2.58, -1.45), (1.45, .10, 1.05), teal)
        for x in range(-4, 5):
            part("roof seam", (x, 0, -.16), (.99, 6.0, .26), teal)
        part("roof rail", (0, -2.95, -.03), (8.8, .14, .32), brown)
    elif name in {"lake_bridge", "lake_plank"}:
        if name == "lake_bridge":
            for i in range(-5, 6):
                part("deck", (i * .8, 0, -.17), (.76, 3.5, .32), brown)
            for y in (-1.55, 1.55):
                part("girder", (0, y, -.55), (8.8, .2, .5), iron)
        else:
            part("deck", (0, 0, -.08), (3.4, 1.35, .17), brown)
    elif name == "lake_boat":
        part("keel", (0, 0, -.1), (2.35, 5.4, .28), teal)
        for x in (-1.1, 1.1):
            part("hull side", (x, 0, .17), (.25, 5.5, .68), cream)
            part("bow", (x * .58, 2.76, .17), (.24, 1.7, .6), cream, x * .55)
        part("seat", (0, -.4, .36), (2.2, .52, .15), brown)
        part("oar", (1.25, 0, .54), (.18, 3.8, .09), brown, .68)
    elif name in {"lake_clock", "lake_signal"}:
        part("pole", (0, 0, 2.8), (.26, .3, 5.6), iron)
        part("face", (0, 0, 5.4), (2.2, .46, 1.43), cream)
        for x in (-.72, -.24, .24, .72):
            part("mark", (x, .25, 5.13), (.07, .04, .21), iron)
    elif name == "lake_needle":
        part("needle", (0, 0, .35), (.12, .08, .7), red)
    elif name == "lake_green":
        part("light", (0, 0, 0), (1.3, .14, .84), emit_mat("valid landing", "#39bf74", 1.5))
    elif name == "lake_icecream":
        part("cone", (0, 0, .21), (.22, .22, .44), brown, 0, .18)
        part("scoop", (0, 0, .49), (.38, .36, .36), mat("strawberry", "#e9989c", .58))
    elif name in {"lake_gull", "lake_lizard", "lake_lizard_stone", "lake_fish"}:
        animal = cream if name == "lake_gull" else (iron if name == "lake_lizard_stone" else teal)
        part("body", (0, 0, .18), (.6, .35, .28), animal)
        part("head", (.27, 0, .28), (.25, .24, .24), animal)
        if name == "lake_gull":
            part("left wing", (-.04, .32, .24), (.42, .57, .07), cream, .32)
            part("right wing", (-.04, -.32, .24), (.42, .57, .07), cream, -.32)
            part("beak", (.44, 0, .25), (.18, .11, .09), red)
        else:
            part("tail", (-.42, 0, .15), (.4, .13, .1), animal)
    elif name in {"lake_vest", "lake_bin", "lake_bucket"}:
        color = red if name == "lake_vest" else teal
        part("body", (0, 0, .18), (.8, .68, .32), color)
        for x in (-.37, .37):
            part("edge", (x, 0, .39), (.14, .66, .48), color)
        for y in (-.28, .28):
            part("edge", (0, y, .39), (.64, .12, .48), color)
    elif name in {"lake_line", "lake_net"}:
        part("line", (0, 0, .05), (4.4, .10, .10), brown)
        if name == "lake_net":
            for j in range(8):
                angle = math.tau * j / 8
                part("rim", (2.15 + .38 * math.cos(angle), .38 * math.sin(angle), .05),
                     (.34, .08, .07), iron, angle + math.pi / 2)
    else:
        raise ValueError(f"Unknown harbor prop {name}")
    return root
