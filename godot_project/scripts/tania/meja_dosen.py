import bpy, os, math

# Bersihkan scene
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

def make_mat(name, hex_color, roughness=0.65, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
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
mat_kayu       = make_mat("Mat_MejaDosenKayuTerang", "#C9A47C", roughness=0.62, metallic=0.0)
mat_kayu_gelap = make_mat("Mat_MejaDosenCelah",      "#A8845E", roughness=0.68, metallic=0.0)
mat_nameplate  = make_mat("Mat_NameplateKayu",       "#5C3E28", roughness=0.55, metallic=0.0)
mat_besi       = make_mat("Mat_MejaDosenBesi",       "#1E2228", roughness=0.48, metallic=0.55)
mat_deskmat    = make_mat("Mat_DeskMat",             "#2D3542", roughness=0.85, metallic=0.0)
mat_kertas     = make_mat("Mat_KertasMeja",          "#E6E2DA", roughness=0.88, metallic=0.0)
mat_kertas_alt = make_mat("Mat_KertasMejaAlt",       "#D8D2C6", roughness=0.88, metallic=0.0)
mat_mug        = make_mat("Mat_MugBiru",             "#2B5B84", roughness=0.32, metallic=0.05)
mat_pen_holder = make_mat("Mat_PenHolder",           "#1B1F26", roughness=0.50, metallic=0.30)
mat_pen_merah  = make_mat("Mat_PenMerah",            "#C94A4A", roughness=0.45, metallic=0.0)
mat_pen_biru   = make_mat("Mat_PenBiru",             "#3B82F6", roughness=0.45, metallic=0.0)
mat_pen_putih  = make_mat("Mat_PenPutih",            "#E5E7EB", roughness=0.45, metallic=0.0)

# ==================== UKURAN UTAMA ====================
W = 1.50
D = 0.72
TOP_Z = 0.76
TOP_T = 0.055
LEG_H = TOP_Z - TOP_T
LEG_W = 0.055
LX = W / 2 - 0.08
LY = D / 2 - 0.08

parts = []

# ==================== 1. DAUN MEJA & RANGKA KAKI BESI ====================
parts += [
    # Daun meja kayu terang
    add_box("Meja_Top", (0.0, 0.0, TOP_Z - TOP_T / 2), (W, D, TOP_T), mat_kayu),

    # 4 kaki besi hitam
    add_box("Kaki_FL", (-LX, -LY, LEG_H / 2), (LEG_W, LEG_W, LEG_H), mat_besi),
    add_box("Kaki_BL", (-LX,  LY, LEG_H / 2), (LEG_W, LEG_W, LEG_H), mat_besi),
    add_box("Kaki_FR", ( LX, -LY, LEG_H / 2), (LEG_W, LEG_W, LEG_H), mat_besi),
    add_box("Kaki_BR", ( LX,  LY, LEG_H / 2), (LEG_W, LEG_W, LEG_H), mat_besi),

    # Palang samping besi (kiri & kanan)
    add_box("Palang_Samping_L", (-LX, 0.0, 0.24), (0.04, LY * 2 - LEG_W, 0.045), mat_besi),
    add_box("Palang_Samping_R", ( LX, 0.0, 0.24), (0.04, LY * 2 - LEG_W, 0.045), mat_besi),

    # Panel belakang kayu (modesty panel)
    add_box("Panel_Belakang", (0.14, LY - 0.04, 0.50), (0.98, 0.03, 0.41), mat_kayu_gelap),
]

# ==================== 2. KABINET 3 LACI (SISI KIRI) ====================
cab_w = 0.44
cab_d = D - 0.14
cab_h = 0.56
cab_x = -LX + 0.04 + cab_w / 2
cab_z = LEG_H - cab_h / 2

parts.append(add_box("Kabinet_Badan", (cab_x, 0.0, cab_z), (cab_w, cab_d, cab_h), mat_kayu_gelap))

# 3 daun laci & handle hitam (menghadap -Y)
drawer_w = cab_w - 0.035
drawer_h = (cab_h - 0.04) / 3 - 0.012
front_y = -cab_d / 2 - 0.012

for i in range(3):
    dz = (cab_z - cab_h / 2 + 0.026 + drawer_h / 2) + i * (drawer_h + 0.012)
    parts.append(add_box(f"Laci_Depan_{i}", (cab_x, front_y, dz), (drawer_w, 0.025, drawer_h), mat_kayu))
    parts.append(add_box(f"Laci_Handle_{i}", (cab_x, front_y - 0.018, dz), (0.12, 0.018, 0.022), mat_besi))

# ==================== 3. PROPERTI DI ATAS MEJA ====================
# Alas meja (desk mat) di tengah
parts.append(add_box("Desk_Mat", (0.02, -0.02, TOP_Z + 0.004), (0.58, 0.34, 0.008), mat_deskmat))

# Tumpukan kertas di kiri
parts += [
    add_box("Kertas_1", (-0.48, 0.04, TOP_Z + 0.012), (0.24, 0.30, 0.024), mat_kertas, rot=(0, 0, 0.04)),
    add_box("Kertas_2", (-0.49, 0.05, TOP_Z + 0.034), (0.23, 0.29, 0.020), mat_kertas_alt, rot=(0, 0, -0.06)),
    add_box("Kertas_3", (-0.47, 0.04, TOP_Z + 0.052), (0.23, 0.29, 0.016), mat_kertas, rot=(0, 0, 0.08)),
    # Sticky note / block note kecil di sebelahnya
    add_box("Note_Pad", (-0.28, 0.11, TOP_Z + 0.014), (0.11, 0.11, 0.028), mat_kertas),
]

# Mug biru & gagangnya
mug_x, mug_y = 0.42, 0.05
parts += [
    add_cyl("Mug_Badan", (mug_x, mug_y, TOP_Z + 0.055), 0.048, 0.11, mat_mug, verts=12),
    add_box("Mug_Gagang", (mug_x + 0.052, mug_y, TOP_Z + 0.055), (0.028, 0.016, 0.058), mat_mug),
]

# Tempat pulpen hitam + 3 pulpen
pen_x, pen_y = 0.56, 0.10
parts += [
    add_cyl("Pen_Holder", (pen_x, pen_y, TOP_Z + 0.050), 0.042, 0.10, mat_pen_holder, verts=12),
    add_cyl("Pen_1", (pen_x - 0.012, pen_y + 0.008, TOP_Z + 0.095), 0.007, 0.12, mat_pen_merah, verts=6, rot=(0.18, -0.15, 0)),
    add_cyl("Pen_2", (pen_x + 0.010, pen_y - 0.006, TOP_Z + 0.098), 0.007, 0.13, mat_pen_biru, verts=6, rot=(-0.15, 0.20, 0)),
    add_cyl("Pen_3", (pen_x + 0.002, pen_y + 0.014, TOP_Z + 0.092), 0.007, 0.11, mat_pen_putih, verts=6, rot=(0.12, 0.10, 0)),
]

# Nameplate / strip kayu kecil di belakang kanan
parts.append(add_box("Nameplate", (0.42, 0.26, TOP_Z + 0.028), (0.28, 0.045, 0.056), mat_nameplate, rot=(0.18, 0, 0)))

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "meja_dosen"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "meja_dosen.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")