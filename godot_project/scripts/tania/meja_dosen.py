import bpy
import os
import math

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

def make_mat(name, hex_color, roughness=0.65, metallic=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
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

def add_cyl(name, loc, radius, depth, mat, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def add_prism_nameplate(name, loc, length, depth, height, mat_body, mat_plate):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    lx = length / 2.0
    dy = depth / 2.0
    verts = [
        (-lx, -dy, 0.0), ( lx, -dy, 0.0),
        (-lx,  dy, 0.0), ( lx,  dy, 0.0),
        (-lx,  dy * 0.15, height), ( lx,  dy * 0.15, height), 
    ]
    faces = [
        (0, 1, 3, 2),
        (0, 4, 5, 1),
        (2, 3, 5, 4),
        (0, 2, 4),
        (1, 5, 3),
    ]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = False
    obj.data.materials.append(mat_body)
    obj.location = loc

    slope_angle = math.atan2(height, dy * 1.15)
    plate_z = height * 0.48
    plate_y = -dy * 0.43 # tadinya dy * 0.43
    plate = add_box(
        f"{name}_Pelat",
        (loc[0], loc[1] + plate_y, loc[2] + plate_z),
        (length * 0.58, 0.008, height * 0.36),
        mat_plate,
        rot=(-(math.pi / 2.0 - slope_angle), 0, 0), # tambahkan tanda minus di depan
    )
    return [obj, plate]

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
    out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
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

mat_kayu       = make_mat("Mat_KayuMeja",    "#6B4E37", roughness=0.68, metallic=0.0)
mat_kayu_gelap = make_mat("Mat_KayuGelap",   "#3E2C1E", roughness=0.60, metallic=0.0)
mat_rangka     = make_mat("Mat_RangkaMeja",  "#2A2E35", roughness=0.50, metallic=0.40)
mat_desk_mat   = make_mat("Mat_DeskMat",     "#2B313B", roughness=0.82, metallic=0.0)
mat_kertas     = make_mat("Mat_KertasPutih", "#E8EAED", roughness=0.78, metallic=0.0)
mat_krem       = make_mat("Mat_KertasKrem",  "#D8CDBA", roughness=0.78, metallic=0.0)
mat_mug        = make_mat("Mat_MugBiru",     "#2D4561", roughness=0.42, metallic=0.10)
mat_kopi       = make_mat("Mat_IsiKopi",     "#3B2314", roughness=0.28, metallic=0.0)
mat_holder     = make_mat("Mat_PenHolder",   "#232830", roughness=0.55, metallic=0.35)
mat_kuningan   = make_mat("Mat_Kuningan",    "#B89A52", roughness=0.32, metallic=0.80)
mat_pulpen_b   = make_mat("Mat_PulpenBiru",  "#345E8A", roughness=0.45, metallic=0.0)
mat_pulpen_m   = make_mat("Mat_PulpenMerah", "#9E3B3B", roughness=0.45, metallic=0.0)
mat_pulpen_k   = make_mat("Mat_PulpenKayu",  "#C4A478", roughness=0.65, metallic=0.0)

TOP_Z = 0.79

parts = [
    add_box("Meja_Top",     (0, 0, 0.76),          (1.50, 0.78, 0.06), mat_kayu),
    add_box("Kaki_FL",      (-0.68,  0.32, 0.365), (0.07, 0.07, 0.73), mat_rangka),
    add_box("Kaki_FR",      ( 0.68,  0.32, 0.365), (0.07, 0.07, 0.73), mat_rangka),
    add_box("Kaki_BL",      (-0.68, -0.32, 0.365), (0.07, 0.07, 0.73), mat_rangka),
    add_box("Kaki_BR",      ( 0.68, -0.32, 0.365), (0.07, 0.07, 0.73), mat_rangka),
    add_box("Laci_Badan",   ( 0.44,  0.0,  0.54),  (0.42, 0.66, 0.38), mat_kayu),
    add_box("Laci_Gagang1", ( 0.44,  0.34, 0.62),  (0.14, 0.025, 0.025), mat_rangka),
    add_box("Laci_Gagang2", ( 0.44,  0.34, 0.46),  (0.14, 0.025, 0.025), mat_rangka),
    add_box("Desk_Mat", (0.02, -0.02, TOP_Z + 0.004), (0.62, 0.40, 0.008), mat_desk_mat),
    add_box("Kertas_1", (0.48, -0.14, TOP_Z + 0.010), (0.23, 0.30, 0.020), mat_kertas, rot=(0, 0,  0.05)),
    add_box("Kertas_2", (0.47, -0.13, TOP_Z + 0.028), (0.22, 0.29, 0.016), mat_krem,   rot=(0, 0, -0.08)),
    add_box("Kertas_3", (0.49, -0.15, TOP_Z + 0.043), (0.21, 0.28, 0.014), mat_kertas, rot=(0, 0,  0.14)),
    add_box("Kertas_4", (0.48, -0.14, TOP_Z + 0.056), (0.21, 0.28, 0.012), mat_krem,   rot=(0, 0, -0.03)),
    add_box("Buku_Sampul", (0.25, -0.22, TOP_Z + 0.014), (0.12, 0.16, 0.028), mat_krem, rot=(0, 0, 0.10)),
    add_box("Buku_Isi",    (0.252, -0.22, TOP_Z + 0.014), (0.11, 0.15, 0.020), mat_kertas, rot=(0, 0, 0.10)),
    add_cyl("Mug_Badan", (-0.40, 0.06, TOP_Z + 0.052), 0.048, 0.104, mat_mug, verts=10),
    add_cyl("Mug_Kopi",  (-0.40, 0.06, TOP_Z + 0.095), 0.039, 0.020, mat_kopi, verts=10),
    add_box("Mug_Gagang", (-0.458, 0.06, TOP_Z + 0.052), (0.026, 0.018, 0.058), mat_mug),
    add_cyl("Pen_Holder", (-0.58, -0.08, TOP_Z + 0.055), 0.046, 0.110, mat_holder, verts=8),
    add_cyl("Pulpen_1", (-0.568, -0.072, TOP_Z + 0.095), 0.008, 0.135, mat_pulpen_b, verts=6, rot=( 0.18,  0.14, 0)),
    add_cyl("Pulpen_2", (-0.592, -0.090, TOP_Z + 0.098), 0.008, 0.140, mat_pulpen_m, verts=6, rot=(-0.16, -0.18, 0)),
    add_cyl("Pulpen_3", (-0.578, -0.096, TOP_Z + 0.092), 0.008, 0.125, mat_pulpen_k, verts=6, rot=(-0.22,  0.08, 0)),
    add_cyl("Pulpen_4", (-0.586, -0.066, TOP_Z + 0.096), 0.008, 0.130, mat_kertas,   verts=6, rot=( 0.12, -0.16, 0)),
]

parts += add_prism_nameplate(
    "Papan_Nama",
    loc=(-0.54, -0.30, TOP_Z),
    length=0.28,
    depth=0.075,
    height=0.068,
    mat_body=mat_kayu_gelap,
    mat_plate=mat_kuningan,
)

meja = join_objs(parts, "meja_dosen")
set_origin_to_point(meja, (0.0, 0.0, 0.0))
export_glb([meja], "meja_dosen.glb")
print("SELESAI: meja_dosen.glb")
