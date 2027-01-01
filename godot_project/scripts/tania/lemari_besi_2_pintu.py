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

def make_mat(name, hex_color, roughness=0.45, metallic=0.45):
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

# ==================== UKURAN UTAMA (Mudah disesuaikan) ====================
# Ubah nilai ini jika ukuran loker_sembunyi.glb kamu berbeda
LEBAR_SATU_LOKER = 0.55
TINGGI_LOKER     = 2.00
DALAM_LOKER      = 0.50

W = LEBAR_SATU_LOKER * 2   # 2x lebar loker sembunyi (1.10m)
H = TINGGI_LOKER           # setinggi loker sembunyi (2.00m)
D = DALAM_LOKER            # kedalaman (0.50m)

# ==================== MATERIAL ====================
# Abu-abu baja agar kontras dengan lantai kayu cokelat & rak server hitam
mat_body    = make_mat("Mat_LemariBesiBody",   "#5B6573", roughness=0.45, metallic=0.48)
mat_pintu   = make_mat("Mat_LemariBesiPintu",  "#687382", roughness=0.42, metallic=0.45)
mat_gelap   = make_mat("Mat_LemariBesiGelap",  "#2B313A", roughness=0.55, metallic=0.50)
mat_handle  = make_mat("Mat_LemariBesiHandle", "#C6CDD6", roughness=0.28, metallic=0.80)
mat_kaki    = make_mat("Mat_LemariBesiKaki",   "#1E232A", roughness=0.60, metallic=0.40)

parts = []

# ==================== 1. BADAN & KAKI PLINTH ====================
plinth_h = 0.08
body_h   = H - plinth_h
body_cz  = plinth_h + body_h / 2

# Plinth / dasar bawah sedikit menjorok ke dalam
parts.append(add_box("Lemari_Plinth", (0.0, 0.02, plinth_h / 2), (W - 0.04, D - 0.04, plinth_h), mat_kaki))

# Badan utama lemari
parts.append(add_box("Lemari_Body", (0.0, 0.02, body_cz), (W, D - 0.04, body_h), mat_body))

# Bibir / topi tipis di bagian atas agar siluet lebih tegas
parts.append(add_box("Lemari_TopTrim", (0.0, 0.01, H - 0.02), (W + 0.02, D - 0.01, 0.04), mat_gelap))

# ==================== 2. DUA PINTU (Menghadap -Y) ====================
gap        = 0.016   # celah antar pintu & bingkai
pintu_w    = (W - gap * 3) / 2
pintu_h    = body_h - 0.08
pintu_cz   = plinth_h + 0.04 + pintu_h / 2
pintu_y    = -D / 2 + 0.015

left_x  = -(pintu_w / 2 + gap / 2)
right_x =  (pintu_w / 2 + gap / 2)

# Daun pintu kiri & kanan
parts.append(add_box("Pintu_Kiri",  (left_x,  pintu_y, pintu_cz), (pintu_w, 0.03, pintu_h), mat_pintu))
parts.append(add_box("Pintu_Kanan", (right_x, pintu_y, pintu_cz), (pintu_w, 0.03, pintu_h), mat_pintu))

# Celah hitam tipis vertikal di tengah antara dua pintu
parts.append(add_box("Celah_Tengah", (0.0, pintu_y - 0.004, pintu_cz), (gap + 0.004, 0.02, pintu_h), mat_gelap))

# ==================== 3. VENTILASI ATAS & BAWAH (Kisi-kisi) ====================
for side_name, sx in (("Kiri", left_x), ("Kanan", right_x)):
    # 3 kisi ventilasi atas
    for i in range(3):
        vz = H - 0.22 - i * 0.045
        parts.append(add_box(f"VentAtas_{side_name}_{i}", (sx, pintu_y - 0.017, vz), (pintu_w * 0.56, 0.008, 0.018), mat_gelap))
    # 3 kisi ventilasi bawah
    for i in range(3):
        vz = plinth_h + 0.26 - i * 0.045
        parts.append(add_box(f"VentBawah_{side_name}_{i}", (sx, pintu_y - 0.017, vz), (pintu_w * 0.56, 0.008, 0.018), mat_gelap))

# ==================== 4. GAGANG PINTU, ENGSEL, & LABEL ====================
handle_z = 1.05
for side_name, hx, hinge_x in (("Kiri", -0.055, -W / 2 + 0.012), ("Kanan", 0.055, W / 2 - 0.012)):
    # Pelat belakang gagang
    parts.append(add_box(f"HandlePlate_{side_name}", (hx, pintu_y - 0.018, handle_z), (0.032, 0.008, 0.16), mat_gelap))
    # Gagang tarik metalik
    parts.append(add_box(f"HandleGrip_{side_name}",  (hx, pintu_y - 0.030, handle_z), (0.018, 0.022, 0.11), mat_handle))
    # Lubang kunci kecil (hanya di pintu kanan)
    if side_name == "Kanan":
        parts.append(add_box("LubangKunci", (hx, pintu_y - 0.020, handle_z - 0.105), (0.014, 0.006, 0.014), mat_handle))

    # 3 engsel di tepi luar pintu
    for i, ez in enumerate((plinth_h + 0.24, pintu_cz, H - 0.24)):
        parts.append(add_box(f"Engsel_{side_name}_{i}", (hinge_x, pintu_y - 0.016, ez), (0.018, 0.022, 0.065), mat_gelap))

# Bingkai label kecil di bagian atas masing-masing pintu
for side_name, sx in (("Kiri", left_x), ("Kanan", right_x)):
    parts.append(add_box(f"LabelFrame_{side_name}", (sx, pintu_y - 0.017, H - 0.40), (0.14, 0.006, 0.055), mat_handle))

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "lemari_besi_2_pintu"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "lemari_besi_2_pintu.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")
