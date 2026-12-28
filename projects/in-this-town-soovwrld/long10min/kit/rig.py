"""Keyframe helpers for the character rigs in set.blend."""
from math import radians
from mathutils import Euler, Vector

def action_curves(obj):
    if obj.animation_data is None or not obj.animation_data.action: return []
    return [fc for layer in obj.animation_data.action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves]

def insert_bone_keyframe(armature, bone_name, frame, rotation_deg, location):
    """rotation_deg is XYZ in the joint's shared bind basis, converted here to Blender's bone axes."""
    p = armature.pose.bones[bone_name]
    b = p.bone.matrix_local.to_quaternion()
    q = b.inverted() @ Euler([radians(a) for a in rotation_deg], 'XYZ').to_quaternion() @ b
    if q.dot(p.rotation_quaternion) < 0: q.negate()
    p.rotation_quaternion = q.normalized()
    p.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=bone_name)
    if location is not None:
        p.location = b.inverted() @ Vector(location)
        p.keyframe_insert(data_path='location', frame=frame, group=bone_name)
