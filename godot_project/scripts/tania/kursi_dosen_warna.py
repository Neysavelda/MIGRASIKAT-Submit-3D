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
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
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

def build_kursi_warna(color_name, hex_color):
    clear_scene()
    mat_rangka = make_mat("Mat_RangkaKursi", "#2A2E35", roughness=0.50, metallic=0.40)
    mat_kain = make_mat(f"Mat_KainKursi_{color_name}", hex_color, roughness=0.80, metallic=0.0)

    parts = [
        # Dudukan & sandaran (menghadap +Y) — persis model kursi_kantor
        add_box("Dudukan",       (0, 0.0, 0.46),           (0.48, 0.46, 0.08), mat_kain),
        add_box("Sandaran",      (0, -0.22, 0.78),         (0.46, 0.07, 0.42), mat_kain),
        # Penyangga sandaran & lengan
        add_box("Tiang_Sandar",  (0, -0.23, 0.54),         (0.08, 0.04, 0.24), mat_rangka),
        add_box("Arm_L",         (-0.26, -0.02, 0.62),     (0.04, 0.34, 0.04), mat_rangka),
        add_box("Arm_L_Tiang",   (-0.26, -0.02, 0.53),     (0.04, 0.04, 0.16), mat_rangka),
        add_box("Arm_R",         ( 0.26, -0.02, 0.62),     (0.04, 0.34, 0.04), mat_rangka),
        add_box("Arm_R_Tiang",   ( 0.26, -0.02, 0.53),     (0.04, 0.04, 0.16), mat_rangka),
        # Tiang hidrolik tengah + 4 kaki silang
        add_cyl("Tiang_Tengah",  (0, 0.0, 0.25),           0.04, 0.36, mat_rangka, verts=10),
        add_box("Kaki_X",        (0, 0.0, 0.06),           (0.58, 0.055, 0.04), mat_rangka),
        add_box("Kaki_Y",        (0, 0.0, 0.06),           (0.055, 0.58, 0.04), mat_rangka),
        # 4 roda sederhana
        add_cyl("Roda_1",        ( 0.27,  0.0,  0.03),     0.03, 0.04, mat_rangka, verts=8, rot=(0, 1.5708, 0)),
        add_cyl("Roda_2",        (-0.27,  0.0,  0.03),     0.03, 0.04, mat_rangka, verts=8, rot=(0, 1.5708, 0)),
        add_cyl("Roda_3",        ( 0.0,   0.27, 0.03),     0.03, 0.04, mat_rangka, verts=8, rot=(1.5708, 0, 0)),
        add_cyl("Roda_4",        ( 0.0,  -0.27, 0.03),     0.03, 0.04, mat_rangka, verts=8, rot=(1.5708, 0, 0)),
    ]

    kursi = join_objs(parts, f"kursi_dosen_{color_name}")
    set_origin_to_point(kursi, (0.0, 0.0, 0.0))
    export_glb([kursi], f"kursi_dosen_{color_name}.glb")

# 3 varian warna sesuai berkas tugas
variants = [
    ("oranye", "#D96B27"),
    ("biru",   "#2B6CB0"),
    ("hijau",  "#2E7D32"),
]

for name, hex_col in variants:
    build_kursi_warna(name, hex_col)
