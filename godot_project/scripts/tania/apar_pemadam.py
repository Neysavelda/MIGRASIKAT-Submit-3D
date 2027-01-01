import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (
        srgb_to_linear(int(h[0:2], 16) / 255),
        srgb_to_linear(int(h[2:4], 16) / 255),
        srgb_to_linear(int(h[4:6], 16) / 255),
        a,
    )

def make_mat(name, hex_color, roughness=0.5, metallic=0.0):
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

def set_flat(obj):
    for p in obj.data.polygons:
        p.use_smooth = False

def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    set_flat(obj)
    return obj

def add_cyl(name, loc, r, d, mat, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    set_flat(obj)
    return obj

# ==================== MATERIAL ====================
mat_box_luar  = make_mat("Mat_AparBoxLuar",   "#A81C1C", roughness=0.45, metallic=0.15)
mat_box_dalam = make_mat("Mat_AparBoxDalam",  "#4A0D0D", roughness=0.70, metallic=0.0)
mat_tabung    = make_mat("Mat_AparPutih",     "#E6E3DC", roughness=0.38, metallic=0.10)
mat_emas      = make_mat("Mat_AparEmas",      "#C89B3C", roughness=0.32, metallic=0.75)
mat_hitam     = make_mat("Mat_AparHitam",     "#1E2024", roughness=0.50, metallic=0.25)

# ==================== 1. BOKS APAR BERONGGA ====================
# Menghadap -Y, menempel di dinding belakang (+Y)
# Lebar X=0.36m, Dalam Y=0.20m, Tinggi Z=0.68m
W, D, H = 0.36, 0.20, 0.68
T = 0.03  # ketebalan dinding boks
z_base = 0.16  # sedikit melayang di atas lantai (atau atur di Godot sesuai tinggi dinding)

parts = [
    # Dinding belakang boks
    add_box("Box_Back",   (0.0,  D/2 - T/2, z_base + H/2), (W, T, H), mat_box_dalam),
    # Bingkai atas, bawah, kiri, kanan
    add_box("Box_Top",    (0.0,  0.0, z_base + H - T/2), (W, D, T), mat_box_luar),
    add_box("Box_Bottom", (0.0,  0.0, z_base + T/2),     (W, D, T), mat_box_luar),
    add_box("Box_Left",   (-W/2 + T/2, 0.0, z_base + H/2), (T, D, H - 2*T), mat_box_luar),
    add_box("Box_Right",  ( W/2 - T/2, 0.0, z_base + H/2), (T, D, H - 2*T), mat_box_luar),
    # Handle kecil / kunci boks di bingkai kiri
    add_box("Box_Handle", (-W/2 - 0.012, -D/2 + 0.03, z_base + H/2), (0.025, 0.025, 0.10), mat_box_luar),
]

# ==================== 2. TABUNG APAR PUTIH + SABUK HITAM + KEPALA EMAS ====================
cy = -0.005
cz_bottom = z_base + T

parts += [
    # Dasar hitam tipis
    add_cyl("Tabung_Dasar", (0.0, cy, cz_bottom + 0.02), 0.092, 0.04, mat_hitam, verts=12),
    # Badan tabung utama (PUTIH/KREM)
    add_cyl("Tabung_Badan", (0.0, cy, cz_bottom + 0.21), 0.090, 0.34, mat_tabung, verts=12),
    # Sabuk / ring hitam pemisah di bagian atas tabung
    add_cyl("Tabung_Sabuk", (0.0, cy, cz_bottom + 0.38), 0.094, 0.05, mat_hitam, verts=12),
    # Bahu / kubah atas tabung (EMAS/KUNINGAN)
    add_cyl("Tabung_Bahu",  (0.0, cy, cz_bottom + 0.435), 0.078, 0.07, mat_emas, verts=12),
    # Leher & katup atas
    add_cyl("Tabung_Leher", (0.0, cy, cz_bottom + 0.49), 0.032, 0.05, mat_hitam, verts=8),
    add_box("Tabung_Tuas",  (0.025, cy, cz_bottom + 0.525), (0.09, 0.024, 0.02), mat_hitam, rot=(0, -0.25, 0)),
    # Selang & corong hitam di sisi kanan tabung
    add_box("Selang_Atas",  (0.088, cy - 0.02, cz_bottom + 0.44), (0.02, 0.02, 0.14), mat_hitam, rot=(0, 0.22, 0)),
    add_box("Selang_Bawah", (0.105, cy - 0.02, cz_bottom + 0.28), (0.022, 0.022, 0.22), mat_hitam),
    add_cyl("Corong",       (0.105, cy - 0.02, cz_bottom + 0.14), 0.028, 0.07, mat_hitam, verts=8),
]

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "apar_pemadam"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "apar_pemadam.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")