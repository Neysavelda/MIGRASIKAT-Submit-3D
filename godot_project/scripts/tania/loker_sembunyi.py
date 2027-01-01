import bpy
import os

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(hex_str, alpha=1.0):
    h = hex_str.lstrip('#')
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), alpha)

def make_mat(name, hex_color, roughness=0.65, metallic=0.0, emission_hex=None, emission_strength=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission_hex and emission_strength > 0:
            col = hex_to_linear(emission_hex)
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = col
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = col
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def add_cyl(name, loc, radius, depth, mat, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def set_origin_to_point(obj, point):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    saved = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = point
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved

def apply_rot_scale(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def join_objs(objs, new_name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = new_name
    apply_rot_scale(res)
    return res

def export_glb(objs, filename):
    out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.getcwd()
    out_path = os.path.join(out_dir, filename)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
    )
    print(f"Exported: {out_path}")

clear_scene()

mat_besi = make_mat("Mat_LokerBesi", "#3E6B80", roughness=0.52, metallic=0.42)
mat_kisi = make_mat("Mat_LokerVentilasi", "#264352", roughness=0.65, metallic=0.35)
mat_handle = make_mat("Mat_LokerGagang", "#1F2630", roughness=0.45, metallic=0.65)

# Dimensi loker (depan menghadap +Y Blender = -Z Godot)
W, D, H = 0.70, 0.55, 1.90
T = 0.04  # tebal dinding

# 1. Badan Loker (berongga agar pemain bisa benar-benar masuk ke dalam)
badan_parts = [
    add_box("Loker_Dasar",    (0, 0, T/2),               (W, D, T), mat_besi),
    add_box("Loker_Atas",     (0, 0, H - T/2),           (W, D, T), mat_besi),
    add_box("Loker_Belakang", (0, -D/2 + T/2, H/2),      (W, T, H), mat_besi),
    add_box("Loker_Kiri",     (-W/2 + T/2, 0, H/2),      (T, D, H), mat_besi),
    add_box("Loker_Kanan",    (W/2 - T/2, 0, H/2),       (T, D, H), mat_besi),
    # Kaki pendek / plinth bawah
    add_box("Loker_Plinth",   (0, -0.02, 0.06),          (W + 0.02, D - 0.04, 0.12), mat_kisi),
]
badan = join_objs(badan_parts, "BadanLoker")
set_origin_to_point(badan, (0.0, 0.0, 0.0))

# 2. Pintu Loker (objek terpisah dengan pivot TEPAT di tepi engsel kiri)
door_w = W - T * 2 - 0.01
door_h = H - 0.12 - T - 0.02
door_y = D/2 - 0.02
door_z = 0.12 + door_h/2

pintu_parts = [
    add_box("Pintu_Panel", (0, door_y, door_z), (door_w, 0.035, door_h), mat_besi),
]
# Kisi ventilasi atas (4 bilah)
for i in range(4):
    vz = H - 0.28 - i * 0.065
    pintu_parts.append(add_box(f"Ventilasi_Atas_{i}", (0, door_y + 0.02, vz), (door_w * 0.65, 0.018, 0.03), mat_kisi))
# Kisi ventilasi bawah (3 bilah)
for i in range(3):
    vz = 0.38 - i * 0.065
    pintu_parts.append(add_box(f"Ventilasi_Bawah_{i}", (0, door_y + 0.02, vz), (door_w * 0.65, 0.018, 0.03), mat_kisi))
# Gagang pintu kanan
pintu_parts.append(add_box("Gagang_Loker", (door_w/2 - 0.08, door_y + 0.04, 1.00), (0.035, 0.045, 0.16), mat_handle))
pintu_parts.append(add_box("Pelat_Kunci",  (door_w/2 - 0.08, door_y + 0.025, 1.15), (0.045, 0.015, 0.045), mat_kisi))

pintu = join_objs(pintu_parts, "PintuLoker")
# Pivot TEPAT di engsel kiri (agar di Godot tinggal putar rotasi Y)
hinge_pos = (-door_w/2, door_y, 0.0)
set_origin_to_point(pintu, hinge_pos)

# Parent pintu ke badan agar satu hierarki rapi saat diimpor ke Godot
pintu.parent = badan
pintu.matrix_parent_inverse = badan.matrix_world.inverted()

export_glb([badan, pintu], "loker_sembunyi.glb")
