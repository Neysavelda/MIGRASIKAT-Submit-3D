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

def make_mat(name, hex_color, roughness=0.25, metallic=0.88, emission_hex=None, emission_strength=0.0):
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

def add_hollow_ring(prefix, cx, cy, cz, radius, tube_w, height, segments, mat, rot_z=0.0):
    """Membentuk kepala kunci berlubang tengah (hollow) dari segmen flat-shaded."""
    segs = []
    for i in range(segments):
        a1 = rot_z + (2 * math.pi * i) / segments
        a2 = rot_z + (2 * math.pi * (i + 1)) / segments
        x1, y1 = cx + radius * math.cos(a1), cy + radius * math.sin(a1)
        x2, y2 = cx + radius * math.cos(a2), cy + radius * math.sin(a2)
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        seg_len = math.hypot(x2 - x1, y2 - y1) + tube_w * 0.45
        angle = math.atan2(y2 - y1, x2 - x1)
        segs.append(add_box(f"{prefix}_Seg{i}", (mx, my, cz), (seg_len, tube_w, height), mat, rot=(0, 0, angle)))
    return segs

def set_origin_to_point(obj, point):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    saved = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = point
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved

def join_objs(objs, new_name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = new_name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return res

def export_glb(obj, filename):
    # Aman walau file .blend belum disimpan (otomatis ke Desktop)
    out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
    out_path = os.path.join(out_dir, filename)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
    )
    print(f"Exported: {out_path}")

def build_key(name, style, mat, loc_x=0.0):
    s = 1.45  # skala 1.45x agar terbaca jelas dari kamera top-down 65°
    z_mid = 0.032 * s
    h_body = 0.042 * s

    parts = [
        # Batang utama kunci menghadap +Y
        add_box(f"{name}_Batang", (loc_x, 0.16 * s, z_mid), (0.042 * s, 0.34 * s, h_body), mat),
        # Cincin leher / collar pemisah gagang dan batang
        add_box(f"{name}_Collar", (loc_x, 0.02 * s, z_mid), (0.095 * s, 0.028 * s, h_body * 1.15), mat),
    ]

    if style == "bronze_ring":
        # Kunci 1 (Bronze): Kepala Cincin Segi-8 Bolong + 2 gerigi klasik
        parts += add_hollow_ring(f"{name}_Head", loc_x, -0.095 * s, z_mid,
                                 radius=0.095 * s, tube_w=0.036 * s, height=h_body * 1.1, segments=8, mat=mat)
        parts.append(add_box(f"{name}_Gigi1", (loc_x + 0.052 * s, 0.28 * s, z_mid), (0.072 * s, 0.036 * s, h_body * 0.9), mat))
        parts.append(add_box(f"{name}_Gigi2", (loc_x + 0.042 * s, 0.21 * s, z_mid), (0.052 * s, 0.032 * s, h_body * 0.9), mat))

    elif style == "silver_shield":
        # Kunci 2 (Silver): Kepala Bingkai Kotak Bolong + pommel + 3 gerigi brankas
        parts += add_hollow_ring(f"{name}_Head", loc_x, -0.10 * s, z_mid,
                                 radius=0.105 * s, tube_w=0.038 * s, height=h_body * 1.1, segments=4, mat=mat, rot_z=math.pi / 4)
        parts.append(add_box(f"{name}_Pommel", (loc_x, -0.195 * s, z_mid), (0.11 * s, 0.028 * s, h_body * 1.1), mat))
        parts.append(add_box(f"{name}_Gigi1",  (loc_x + 0.058 * s, 0.29 * s, z_mid), (0.080 * s, 0.032 * s, h_body * 0.9), mat))
        parts.append(add_box(f"{name}_Gigi2",  (loc_x + 0.042 * s, 0.23 * s, z_mid), (0.048 * s, 0.028 * s, h_body * 0.9), mat))
        parts.append(add_box(f"{name}_Gigi3",  (loc_x + 0.058 * s, 0.17 * s, z_mid), (0.080 * s, 0.032 * s, h_body * 0.9), mat))

    else:  # gold_diamond
        # Kunci 3 (Gold): Kepala Wajik/Berlian Bolong + mahkota ujung + gerigi ganda kiri-kanan
        parts += add_hollow_ring(f"{name}_Head", loc_x, -0.105 * s, z_mid,
                                 radius=0.115 * s, tube_w=0.038 * s, height=h_body * 1.15, segments=4, mat=mat, rot_z=0.0)
        parts.append(add_box(f"{name}_Crown",  (loc_x, -0.225 * s, z_mid), (0.052 * s, 0.052 * s, h_body * 1.15), mat, rot=(0, 0, math.pi / 4)))
        parts.append(add_box(f"{name}_GigiR1", (loc_x + 0.058 * s, 0.29 * s, z_mid), (0.082 * s, 0.034 * s, h_body * 0.9), mat))
        parts.append(add_box(f"{name}_GigiR2", (loc_x + 0.048 * s, 0.21 * s, z_mid), (0.062 * s, 0.034 * s, h_body * 0.9), mat))
        parts.append(add_box(f"{name}_GigiL1", (loc_x - 0.045 * s, 0.25 * s, z_mid), (0.055 * s, 0.034 * s, h_body * 0.9), mat))

    obj = join_objs(parts, name)
    set_origin_to_point(obj, (loc_x, 0.0, 0.0))
    return obj

clear_scene()

mat_bronze = make_mat("Mat_KunciBronze", "#CD7F32", roughness=0.28, metallic=0.85,
                      emission_hex="#B86B25", emission_strength=0.45)
mat_silver = make_mat("Mat_KunciSilver", "#E2E8F0", roughness=0.20, metallic=0.90,
                      emission_hex="#CBD5E1", emission_strength=0.40)
mat_gold   = make_mat("Mat_KunciGold",   "#FFD700", roughness=0.24, metallic=0.88,
                      emission_hex="#FFC400", emission_strength=0.45)

k1 = build_key("kunci_1_bronze", "bronze_ring",   mat_bronze, loc_x=-0.75)
k2 = build_key("kunci_2_silver", "silver_shield", mat_silver, loc_x= 0.00)
k3 = build_key("kunci_3_gold",   "gold_diamond",  mat_gold,   loc_x= 0.75)

for key_obj in (k1, k2, k3):
    orig = key_obj.location.copy()
    key_obj.location = (0.0, 0.0, 0.0)
    export_glb(key_obj, f"{key_obj.name}.glb")
    key_obj.location = orig

print("SELESAI: 3 kunci bolong berhasil dibuat dan diekspor!")
