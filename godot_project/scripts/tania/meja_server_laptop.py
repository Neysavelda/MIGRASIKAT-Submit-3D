import bpy, os, math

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

def make_mat(name, hex_color, roughness=0.55, metallic=0.2, emission=None, em_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission:
            bsdf.inputs["Emission Color"].default_value = hex_to_linear(emission)
            bsdf.inputs["Emission Strength"].default_value = em_strength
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

# ==================== MATERIAL ====================
mat_kayu     = make_mat("Mat_MejaServerKayu",  "#6B4E37", roughness=0.68, metallic=0.0)
mat_frame    = make_mat("Mat_MejaServerFrame", "#1F242B", roughness=0.48, metallic=0.55)
mat_aksen    = make_mat("Mat_MejaServerAksen", "#2A303A", roughness=0.55, metallic=0.35)
mat_laptop   = make_mat("Mat_LaptopBody",      "#252A32", roughness=0.40, metallic=0.45)
mat_keyboard = make_mat("Mat_LaptopKeyboard",  "#181B20", roughness=0.65, metallic=0.10)
mat_layar    = make_mat("Mat_LaptopLayar",     "#1A3A4A", roughness=0.22, metallic=0.05, emission="#38BDF8", em_strength=1.4)
mat_bar_code = make_mat("Mat_TerminalHijau",   "#34D399", roughness=0.25, metallic=0.0,  emission="#34D399", em_strength=1.8)
mat_led_biru = make_mat("Mat_SwitchLedBiru",   "#38BDF8", roughness=0.30, metallic=0.0,  emission="#38BDF8", em_strength=1.6)
mat_mousepad = make_mat("Mat_Mousepad",        "#1C2026", roughness=0.85, metallic=0.0)
mat_mouse    = make_mat("Mat_Mouse",           "#2E343E", roughness=0.42, metallic=0.20)
mat_kabel    = make_mat("Mat_KabelLAN",        "#2563EB", roughness=0.60, metallic=0.0)

TOP_Z = 0.76  # tinggi permukaan atas meja

# ==================== 1. MEJA TEKNISI SERVER (Aksen Kayu: 1.10m x 0.60m) ====================
parts = [
    # Daun meja kayu
    add_box("Meja_Top",       (0.0, 0.0, TOP_Z - 0.025), (1.10, 0.60, 0.05), mat_kayu),
    # 4 kaki besi gelap
    add_box("Kaki_FL",        (-0.50, -0.25, (TOP_Z - 0.05)/2), (0.05, 0.05, TOP_Z - 0.05), mat_frame),
    add_box("Kaki_FR",        ( 0.50, -0.25, (TOP_Z - 0.05)/2), (0.05, 0.05, TOP_Z - 0.05), mat_frame),
    add_box("Kaki_BL",        (-0.50,  0.25, (TOP_Z - 0.05)/2), (0.05, 0.05, TOP_Z - 0.05), mat_frame),
    add_box("Kaki_BR",        ( 0.50,  0.25, (TOP_Z - 0.05)/2), (0.05, 0.05, TOP_Z - 0.05), mat_frame),
    # Palang samping besi & rak bawah kayu
    add_box("Palang_L",       (-0.50,  0.0,  0.22), (0.04, 0.46, 0.04), mat_frame),
    add_box("Palang_R",       ( 0.50,  0.0,  0.22), (0.04, 0.46, 0.04), mat_frame),
    add_box("Rak_Bawah",      ( 0.0,   0.04, 0.24), (0.96, 0.40, 0.03), mat_kayu),
    # Panel penutup belakang kayu
    add_box("Panel_Belakang", ( 0.0,   0.25, 0.50), (0.96, 0.025, 0.42), mat_kayu),
]

# ==================== 2. LAPTOP (Menghadap -Y ke arah teknisi) ====================
lx, ly = -0.10, -0.02

parts += [
    add_box("Laptop_Base",     (lx, ly, TOP_Z + 0.010), (0.36, 0.24, 0.020), mat_laptop),
    add_box("Laptop_Keyboard", (lx, ly + 0.025, TOP_Z + 0.021), (0.30, 0.11, 0.004), mat_keyboard),
    add_box("Laptop_Touchpad", (lx, ly - 0.070, TOP_Z + 0.021), (0.10, 0.06, 0.003), mat_aksen),
]

hinge_y = ly + 0.115
hinge_z = TOP_Z + 0.020
screen_h = 0.23
tilt = math.radians(18)

sc_y = hinge_y + math.sin(tilt) * (screen_h / 2)
sc_z = hinge_z + math.cos(tilt) * (screen_h / 2)

parts += [
    add_box("Laptop_Lid",    (lx, sc_y, sc_z), (0.36, 0.014, screen_h), mat_laptop, rot=(-tilt, 0, 0)),
    add_box("Laptop_Screen", (lx, sc_y - 0.008, sc_z), (0.32, 0.004, screen_h - 0.04), mat_layar, rot=(-tilt, 0, 0)),
    add_box("Term_Line1",    (lx - 0.06, sc_y - 0.011, sc_z + 0.05), (0.14, 0.002, 0.012), mat_bar_code, rot=(-tilt, 0, 0)),
    add_box("Term_Line2",    (lx - 0.04, sc_y - 0.011, sc_z + 0.02), (0.18, 0.002, 0.012), mat_bar_code, rot=(-tilt, 0, 0)),
    add_box("Term_Line3",    (lx - 0.07, sc_y - 0.011, sc_z - 0.01), (0.12, 0.002, 0.012), mat_bar_code, rot=(-tilt, 0, 0)),
    add_box("Term_Line4",    (lx - 0.03, sc_y - 0.011, sc_z - 0.04), (0.20, 0.002, 0.012), mat_bar_code, rot=(-tilt, 0, 0)),
]

# ==================== 3. DETAIL KECIL (Mousepad, Mouse, Mini Switch, Kabel LAN) ====================
parts += [
    add_box("Mousepad",    (0.26, -0.05, TOP_Z + 0.003), (0.22, 0.18, 0.006), mat_mousepad),
    add_box("Mouse",       (0.26, -0.05, TOP_Z + 0.018), (0.06, 0.10, 0.026), mat_mouse),

    add_box("Switch_Body", (0.32, 0.17, TOP_Z + 0.025), (0.22, 0.12, 0.05), mat_frame),
    add_box("Switch_Led1", (0.25, 0.108, TOP_Z + 0.030), (0.018, 0.006, 0.012), mat_bar_code),
    add_box("Switch_Led2", (0.28, 0.108, TOP_Z + 0.030), (0.018, 0.006, 0.012), mat_led_biru),
    add_box("Switch_Led3", (0.31, 0.108, TOP_Z + 0.030), (0.018, 0.006, 0.012), mat_bar_code),

    add_box("Kabel_LAN_1", (0.14, 0.13, TOP_Z + 0.006), (0.18, 0.012, 0.010), mat_kabel, rot=(0, 0, 0.25)),
]

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "meja_server_laptop"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "meja_server_laptop.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")