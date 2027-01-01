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

def build_folder(name, map_hex, loc_x=0.0):
    s = 1.4  # skala 1.4x agar terbaca jelas dari kamera 65°
    mat_map = make_mat(f"Mat_Map_{name}", map_hex, roughness=0.45, metallic=0.0)
    mat_kertas = make_mat("Mat_KertasTugas", "#F2F4F7", roughness=0.72, metallic=0.0)
    mat_label = make_mat("Mat_LabelKertas", "#FFFFFF", roughness=0.60, metallic=0.0)

    parts = [
        add_box(f"{name}_SampulBawah", (loc_x, 0.0, 0.004 * s),        (0.24 * s, 0.32 * s, 0.008 * s), mat_map),
        add_box(f"{name}_Kertas",      (loc_x + 0.004 * s, 0.0, 0.018 * s), (0.22 * s, 0.30 * s, 0.022 * s), mat_kertas),
        add_box(f"{name}_SampulAtas",  (loc_x, 0.0, 0.032 * s),        (0.24 * s, 0.32 * s, 0.008 * s), mat_map),
        add_box(f"{name}_Punggung",    (loc_x - 0.12 * s, 0.0, 0.018 * s), (0.012 * s, 0.32 * s, 0.036 * s), mat_map),
        add_box(f"{name}_Label",       (loc_x + 0.01 * s, 0.05 * s, 0.038 * s), (0.12 * s, 0.065 * s, 0.004 * s), mat_label),
    ]
    obj = join_objs(parts, name)
    set_origin_to_point(obj, (loc_x, 0.0, 0.0))
    return obj

clear_scene()

# Utama (sesuai Art Style Guide): Oranye #F2994A
b_utama = build_folder("berkas_tugas", "#F2994A", loc_x=0.0)
export_glb([b_utama], "berkas_tugas.glb")

# Varian warna ekstra opsional untuk variasi tumpukan di Meja Dosen (bisa dihapus jika tidak perlu)
b_biru  = build_folder("berkas_tugas_biru",  "#2F80ED", loc_x=0.50)
b_hijau = build_folder("berkas_tugas_hijau", "#27AE60", loc_x=1.00)
