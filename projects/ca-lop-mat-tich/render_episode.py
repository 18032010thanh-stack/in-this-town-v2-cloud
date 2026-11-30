
import argparse
import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parent
CACHED = ROOT.parent / "arena-testing-assets"
BASIS = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
POSE_MESHES = {}
MATERIALS = {}
IMAGES = {}
MISSING = set()


def coordinates(x, y, z):
    return (x, -z, y)


def load_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def matrix(cf):
    rx, ry, rz = cf[3:6], cf[6:9], cf[9:12]
    result = (BASIS @ Matrix((rx, ry, rz)) @ BASIS.transposed()).to_4x4()
    result.translation = coordinates(*cf[:3])
    return result


def linear(srgb):
    if srgb <= 0.04045:
        return srgb / 12.92
    return ((srgb + 0.055) / 1.055) ** 2.4


def find_asset(name):
    return next((p for p in (ROOT / name, CACHED / name) if p.is_file()), None)


def image(texture):
    if texture not in IMAGES:
        path = find_asset(f"texture-{texture}.png") or find_asset(f"texture-{texture}.jpg")
        if path:
            IMAGES[texture] = bpy.data.images.load(str(path), check_existing=True)
        else:
            IMAGES[texture] = None
            MISSING.add(f"texture-{texture}")
    return IMAGES[texture]


def material(color, mode, alpha, texture=""):
    color = tuple(round(c, 3) for c in color)
    alpha = round(alpha, 2)
    key = (color, mode, alpha, texture)
    if key in MATERIALS:
        return MATERIALS[key]
    rgba = (*map(linear, color), 1)
    result = bpy.data.materials.new(mode + (" " + texture if texture else ""))
    result.diffuse_color = (*rgba[:3], 1-alpha)
    result.use_nodes = True
    nodes = result.node_tree.nodes
    links = result.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = 0.42 if mode in {"Metal", "SmoothPlastic"} else 0.73
    shader.inputs["Metallic"].default_value = 0.25 if mode in {"Metal", "DiamondPlate"} else 0.0
    shader.inputs["Alpha"].default_value = 1-alpha
    if mode == "Neon":
        shader.inputs["Emission Color"].default_value = rgba
        shader.inputs["Emission Strength"].default_value = 1.25
    elif alpha > 0.02:
        result.surface_render_method = "DITHERED"
    if texture:
        tex = image(texture)
        if tex:
            slot = nodes.new("ShaderNodeTexImage")
            slot.image = tex
            slot.interpolation = "Linear"
            nodes.active = slot
            if mode == "HeadAtlas":
                tint = nodes.new("ShaderNodeMixRGB")
                tint.inputs[1].default_value = rgba
                links.new(slot.outputs["Alpha"], tint.inputs[0])
                links.new(slot.outputs["Color"], tint.inputs[2])
                links.new(tint.outputs["Color"], shader.inputs["Base Color"])
            else:
                links.new(slot.outputs["Color"], shader.inputs["Base Color"])
            if mode in {"Decal", "Face"}:
                if alpha:
                    strength = nodes.new("ShaderNodeMath")
                    strength.operation = "MULTIPLY"
                    strength.inputs[1].default_value = 1-alpha
                    links.new(slot.outputs["Alpha"], strength.inputs[0])
                    links.new(strength.outputs[0], shader.inputs["Alpha"])
                else:
                    links.new(slot.outputs["Alpha"], shader.inputs["Alpha"])
                result.surface_render_method = "DITHERED"
    MATERIALS[key] = result
    return result


def mesh_data(name, verts, faces, uv=None):
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(verts, [], faces)
    geo.update()
    if uv:
        layer = geo.uv_layers.new(name="UVMap").data
        for i, point in enumerate(uv):
            layer[i].uv = (point[0], 1-point[1])
    geo.materials.append(material((.75, .75, .75), "Plastic", 0))
    return geo



STOCK = {}


def stock_material_id(avatar, filename):
    return f"avatar-{avatar}-{Path(filename).stem}"


def stock_geometry(avatar, part, data):
    key = avatar + "/" + part
    if key not in POSE_MESHES:
        verts = [coordinates(*v) for v in data["verts"]]
        faces = data["faces"]
        uv = [data["uvs"][i] for face in faces for i in face]
        geo = mesh_data(key, verts, faces, uv)
        for poly in geo.polygons:
            poly.use_smooth = True
        geo.validate(clean_customdata=False)
        geo.update()
        POSE_MESHES[key] = geo
    return POSE_MESHES[key]


def load_stock():
    ratings = load_json("cast.json")
    for role, avatar in ratings.items():
        model = json.loads((ROOT/"avatars"/avatar/"avatar.json").read_text(encoding="utf-8"))
        STOCK[role] = (avatar, model)


def file_mesh(mesh_id):
    path = find_asset(f"mesh-{mesh_id}.bin")
    if not path:
        MISSING.add(f"mesh-{mesh_id}")
        return None
    raw = path.read_bytes()
    nvert, ntri = struct.unpack_from("<II", raw)
    endpoint = 8 + 12*nvert
    uv_start = endpoint + 12*ntri
    if len(raw) != uv_start + 24*ntri:
        raise ValueError(f"Unexpected mesh format in {path.name}")
    verts = [coordinates(*v) for v in struct.iter_unpack("<3f", raw[8:endpoint])]
    faces = list(struct.iter_unpack("<3I", raw[endpoint:uv_start]))
    uv = list(struct.iter_unpack("<2f", raw[uv_start:]))
    if faces and max(max(face) for face in faces) >= nvert:
        corners = list(struct.iter_unpack("<Iff", raw[endpoint:]))
        faces = [tuple(c[0] for c in corners[i:i+3]) for i in range(0,len(corners),3)]
        uv = [(c[1],c[2]) for c in corners]
        if max(max(face) for face in faces) >= nvert:
            raise ValueError(f"Invalid vertex index in {path.name}")
    return mesh_data(path.stem, verts, faces, uv)


def primitive_mesh(kind):
    if kind in {"Ball", "Head", "Sphere"}:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.5)
    elif kind == "Cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=.5, depth=1)
        obj = bpy.context.object
        rotation = Matrix.Rotation(math.pi/2, 4, "Y")
        obj.data.transform(rotation)
    elif kind == "Wedge":
        return mesh_data(kind, [
            (-.5,.5,-.5),(.5,.5,-.5),(.5,-.5,-.5),(-.5,-.5,-.5),
            (-.5,-.5,.5),(.5,-.5,.5)
        ], [(0,1,2,3),(0,4,5,1),(1,5,2),(2,5,4,3),(3,4,0)])
    elif kind == "Plane":
        return mesh_data(kind, [(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],
                         [(0,1,2,3)], [(0,1),(1,1),(1,0),(0,0)])
    else:
        bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    geo = obj.data
    geo.name = kind
    if kind in {"Ball","Head","Sphere","Cylinder"}:
        for poly in geo.polygons:
            poly.use_smooth = len(poly.vertices) < 10
    geo.materials.append(material((.75,.75,.75), "Plastic", 0))
    bpy.data.objects.remove(obj, do_unlink=True)
    return geo


def geometry(kind, mesh_id=""):
    key = mesh_id or kind
    if key not in POSE_MESHES:
        POSE_MESHES[key] = file_mesh(mesh_id) if mesh_id else primitive_mesh(kind)
    return POSE_MESHES[key]


FACE_PLANES = {
    "Front": ((0,.501,0), 0, 0), "Back": ((0,-.501,0), math.pi, 0),
    "Left": ((-.501,0,0), math.pi/2, 0), "Right": ((.501,0,0), -math.pi/2, 0),
    "Top": ((0,0,.501), 0, math.pi/2), "Bottom": ((0,0,-.501), 0, -math.pi/2),
}


def object_material(obj, value):
    slot = obj.material_slots[0]
    if slot.link != "OBJECT":
        slot.link = "OBJECT"
    if slot.material != value:
        slot.material = value


def overlay(obj, collection, texture, face, alpha=0, kind="Decal"):
    img = image(texture)
    if not img:
        return None
    sheet = bpy.data.objects.new(face + " " + texture, geometry("Plane"))
    collection.objects.link(sheet)
    sheet.parent = obj
    pos, yaw, tilt = FACE_PLANES[face]
    sheet.location = pos
    sheet.rotation_euler = (tilt, 0, yaw)
    object_material(sheet, material((1,1,1),kind,alpha,texture))
    return sheet


class Piece:
    def __init__(self, spec, collection, critical=False):
        name, kind, self.mode, mesh_id, self.texture, self.original_size, self.scale, self.offset, decals = spec[:9]
        self.object = None
        self.decals = []
        self.faces = {}
        self.instance_pose = None
        self.color_key = None
        self.mesh_id = mesh_id
        self.is_portal = name == "Cổng về"
        self.stock = STOCK.get(spec[9]) if len(spec)>9 else None
        self.default_face = ""
        self.fixed_scale = False
        if self.stock and name == "Handle":
            return
        if self.stock and name in self.stock[1]["parts"]:
            avatar, model = self.stock
            body = model["parts"][name]
            self.fixed_scale = True
            geo = stock_geometry(avatar, name, body)
            if name == "Head":
                self.default_face = stock_material_id(avatar, body["texture"])
            else:
                self.texture = stock_material_id(avatar, body["texture"])
            self.mesh_id = ""
        elif not mesh_id and kind == "Head" and STOCK:
            avatar, model = next(iter(STOCK.values()))
            self.fixed_scale = True
            geo = stock_geometry(avatar, name, model["parts"][name])
        else:
            geo = geometry(kind, mesh_id)
        if not geo:
            if critical:
                MISSING.add("critical-" + name + "-" + mesh_id)
            return
        obj = bpy.data.objects.new(name, geo)
        self.object = obj
        collection.objects.link(obj)
        self.attached = []
        if self.stock and name in self.stock[1]["parts"]:
            avatar, model = self.stock
            for a in model["accessories"]:
                if a["part"] != name:
                    continue
                acc = bpy.data.objects.new(a["name"], stock_geometry(avatar, str(a["id"]), a))
                acc.parent = obj
                collection.objects.link(acc)
                aid = stock_material_id(avatar, a["texture"]) if a["texture"] else ""
                object_material(acc, material(a["tint"], "Accessory", 0, aid))
                self.attached.append(acc)
        for texture, face, alpha in decals:
            if self.default_face:
                continue
            sheet = overlay(obj,collection,texture,face,alpha)
            if sheet:
                self.decals.append(sheet)
        if name == "Head" and len(spec) > 9 and spec[9]:
            self.faces = {expression: overlay(obj,collection,"face-"+expression,"Front",0,"Face")
                          for expression in ("happy","sad","shock","angry")}
        for sheet in self.faces.values():
            if sheet:
                sheet.location.y = .612
                sheet.scale = (.94,1,.92)
        if self.is_portal:
            self.decals.append(overlay(obj, collection, "portal", "Back", 0.05))
            self.decals.append(overlay(obj, collection, "portal", "Front", 0.05))
            self.decals = [d for d in self.decals if d]

    def hide(self):
        if self.object:
            self.object.hide_render = True
            for sheet in [*self.decals, *self.faces.values(), *self.attached]:
                if sheet:
                    sheet.hide_render = True

    def set(self, state, color=None):
        if not state:
            self.hide()
            return
        if not self.object:
            return
        alpha, *rgb = state[:4]
        pose = matrix(state[7:19])
        dimensions = (state[4], state[6], state[5])
        if self.fixed_scale:
            dimensions = (1,1,1)
        elif self.mesh_id and self.original_size:
            original = self.original_size
            dimensions = tuple(v / (o or 1) for v, o in zip(dimensions, (original[0],original[2],original[1])))
        elif self.mesh_id and self.scale:
            dimensions = (self.scale[0],self.scale[2],self.scale[1])
            if self.offset:
                pose.translation += pose.to_3x3() @ Vector(coordinates(*self.offset))
        self.object.matrix_world = pose @ Matrix.Diagonal((*dimensions,1))
        self.object.hide_render = alpha >= .999
        for acc in self.attached:
            acc.hide_render = self.object.hide_render
        mixed = color or rgb
        mood = state[19] if len(state) > 19 else ""
        texture = self.texture or (self.default_face if not mood or mood not in ("happy","sad","shock","angry","gasp","scream","worried","determined","smile") else "")
        appearance = (*mixed, alpha, texture)
        if appearance != self.color_key:
            self.color_key = appearance
            object_material(self.object, material(mixed, "HeadAtlas" if texture and texture == self.default_face else self.mode, alpha, texture))
        mood = state[19] if len(state) > 19 else ""
        face = {"gasp":"shock","scream":"shock","worried":"sad","determined":"angry","smile":"happy"}.get(mood,mood)
        for key, sheet in self.faces.items():
            if sheet:
                sheet.hide_render = self.object.hide_render or face!=key
        for sheet in self.decals:
            sheet.hide_render = self.object.hide_render or bool(self.faces.get(face))


def new_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col



def indoor_light(sets):
    floor = next((state for spec,state in sets["classroom"] if spec[0]=="Nền lớp"), None)
    if floor:
        x,y,z = coordinates(*floor[7:10])
        for dy in (-4.2,4.2):
            light = bpy.data.lights.new("Đèn trần lớp","AREA")
            light.energy = 1800
            light.shape = "RECTANGLE"
            light.size = 8
            light.size_y = 5
            light.color = (1,.95,.84)
            light.use_shadow = True
            obj = bpy.data.objects.new(light.name, light)
            bpy.context.scene.collection.objects.link(obj)
            obj.location = (x,y+dy,z+7.45)


def do_render(scene, frames, shots, pilot_only=False):
    duration = 0
    sets = load_json("sets.json")
    indoor_light(sets)
    arena = new_collection("Đấu trường")
    class_col = new_collection("Lớp học")
    dynamic = new_collection("Diễn viên và hiệu ứng")
    arena_book, classroom_book = [], []
    for col, rows, book in [(arena,sets["arena"],arena_book),(class_col,sets["classroom"],classroom_book)]:
        for spec,state in rows:
            p = Piece(spec,col)
            p.set(state)
            book.append((p,state))
    cam=scene.camera
    last_arena_hidden,last_class_hidden = set(),set()
    for shot_file in shots:
        shot = json.loads(shot_file.read_text(encoding="utf-8"))
        frame0 = shot["start"]
        use_room = shot["sets"] == "classroom"
        class_col.hide_render = not use_room
        arena.hide_render = use_room
        items = [Piece(spec,dynamic,critical=True) for spec in shot["defs"]]
        for item in items:
            item.hide()
        last_arena_hidden,last_class_hidden = set(),set()
        for k,(cf,fov,delta,cut,room_cut,floor,labels,hud) in enumerate(shot["frames"]):
            for i,state in delta:
                items[i-1].set(state)
            if use_room:
                hiding=set(room_cut)
                for i in last_class_hidden-hiding:
                    obj,state=classroom_book[i-1]
                    obj.set(state)
                for i in hiding-last_class_hidden:
                    classroom_book[i-1][0].hide()
                last_class_hidden=hiding
                if shot["floor"]:
                    obj,state=classroom_book[shot["floor"]-1]
                    obj.set(state,floor)
            else:
                hiding = set(cut)
                for i in last_arena_hidden-hiding:
                    obj,state=arena_book[i-1]
                    obj.set(state)
                for i in hiding-last_arena_hidden:
                    arena_book[i-1][0].hide()
                last_arena_hidden=hiding
            frame = frame0 + k
            if not frames(frame, k, len(shot["frames"])):
                continue
            cam.matrix_world = matrix(cf) @ BASIS.to_4x4()
            cam.data.lens = 12 / math.tan(math.radians(fov / 2))
            scene.frame_set(frame+1)
            filename=Path(scene.render.filepath) / f"{frame+1:04d}.png"
            if filename.is_file() and not pilot_only:
                continue
            filename.parent.mkdir(exist_ok=True)
            base = scene.render.filepath
            scene.render.filepath = str(filename)
            bpy.ops.render.render(write_still=True)
            scene.render.filepath = base
            duration += 1
        for i in last_class_hidden:
            obj,state=classroom_book[i-1]
            obj.set(state)
        for i in last_arena_hidden:
            obj,state=arena_book[i-1]
            obj.set(state)
        for obj in list(dynamic.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    print(f"Rendered {duration} frame(s)",flush=True)


def sun(name, vector, energy, color, shadow):
    lamp = bpy.data.lights.new(name,"SUN")
    lamp.color, lamp.energy, lamp.use_shadow = color,energy,shadow
    lamp.angle = .17
    obj = bpy.data.objects.new(name, lamp)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Vector(vector).to_track_quat("-Z","Y").to_euler()


def init(profile, mode, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    if mode == "workbench":
        scene.render.engine = "BLENDER_WORKBENCH"
        studio=scene.display.shading
        studio.light="STUDIO"
        studio.color_type="TEXTURE"
        studio.background_type="WORLD"
        studio.show_shadows=True
        studio.show_cavity=True
        studio.cavity_type="WORLD"
        scene.display.render_aa="FXAA"
    else:
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = {"preview":8,"final":24}[profile]
    scene.render.resolution_x,scene.render.resolution_y = {"preview":(540,960),"final":(1080,1920)}[profile]
    scene.render.resolution_percentage=100
    scene.render.fps=24
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.image_settings.compression=5
    scene.render.use_persistent_data=True
    scene.render.filepath=str(output)
    scene.world=bpy.data.worlds.new("Bầu trời")
    scene.world.color=(.32,.39,.48)
    scene.world.use_nodes=True
    background=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.54,.66,.85,1)
    background.inputs["Strength"].default_value=.6
    scene.view_settings.view_transform="Standard"
    cam=bpy.data.objects.new("Camera",bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.sensor_fit="VERTICAL"
    cam.data.sensor_height=24
    cam.data.clip_start=.045
    cam.data.clip_end=1400
    sun("Nắng chính",(-.53,.44,-.82),2.0,(1,.92,.83),True)
    sun("Ánh trời",(.38,-.42,-.7),.65,(.68,.83,1),False)
    return scene


def main():
    p=argparse.ArgumentParser()
    p.add_argument("profile",choices=["preview","final"])
    p.add_argument("--mode",choices=["eevee","workbench"],default="eevee")
    p.add_argument("--qa",action="store_true")
    p.add_argument("--shot",type=int,action="append")
    p.add_argument("--frame",type=int,action="append")
    p.add_argument("--portal",action="store_true")
    p.add_argument("--stride",type=int,default=1)
    p.add_argument("--first",type=int,default=1)
    p.add_argument("--last",type=int,default=3600)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    load_stock()
    out=ROOT/(f"{args.profile}-qa" if args.qa else f"{args.profile}-frames")
    scene = init(args.profile,args.mode,out)
    if args.portal:
        sets=load_json("sets.json")
        col=new_collection("Lớp học qua cổng")
        for spec,state in sets["classroom"]:
            Piece(spec,col).set(state)
        scene.camera.matrix_world=matrix(sets["portal"]) @ BASIS.to_4x4()
        scene.camera.data.lens=23
        scene.render.resolution_x,scene.render.resolution_y=360,440
        scene.render.filepath=str(ROOT/"texture-portal.png")
        bpy.ops.render.render(write_still=True)
        return
    shots=sorted(ROOT.glob("shot-[0-9][0-9].json"))
    if args.shot:
        shots=[path for path in shots if int(path.stem[-2:]) in args.shot]
    if not shots:
        raise RuntimeError("No Blender shot data")
    def selected(frame, i, n):
        if not args.first <= frame+1 <= args.last:
            return False
        if args.frame:
            return frame+1 in args.frame
        if args.qa:
            return i in (round(n*.18),round(n*.5),round(n*.82))
        return frame%args.stride==0
    do_render(scene,selected,shots,args.qa)
    if MISSING:
        missing=sorted(MISSING)
        print("Missing Roblox assets:", ", ".join(missing),flush=True)
        (ROOT/f"{args.profile}-missing.json").write_text(json.dumps(missing,ensure_ascii=False),encoding="utf-8")


if __name__=="__main__":
    main()
