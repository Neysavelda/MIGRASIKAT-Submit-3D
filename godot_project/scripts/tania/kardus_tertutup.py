import bpy
import os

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

def make_mat(name, hex_color, roughness=0.80, metallic=0.0):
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

# ==================== UKURAN UTAMA (Mudah diubah) ====================
W = 0.46  # lebar (X)
D = 0.36  # kedalaman (Y)
H = 0.34  # tinggi (Z)

# ==================== MATERIAL ====================
mat_kardus = make_mat("Mat_KardusTertutup", "#B89364", roughness=0.85, metallic=0.0)
mat_celah  = make_mat("Mat_KardusCelah",    "#7A5E3B", roughness=0.90, metallic=0.0)
mat_lakban = make_mat("Mat_KardusLakban",   "#D9BD82", roughness=0.45, metallic=0.0)

parts = [
    # Badan utama kardus
    add_box("Kardus_Body", (0.0, 0.0, H / 2), (W, D, H), mat_kardus),

    # Garis celah tutup atas (memanjang sepanjang X)
    add_box("Seam_Atas", (0.0, 0.0, H + 0.001), (W + 0.002, 0.008, 0.004), mat_celah),

    # Lakban penutup atas & turun sedikit ke sisi kiri-kanan
    add_box("Lakban_Atas",  (0.0, 0.0, H + 0.003), (W + 0.004, 0.06, 0.005), mat_lakban),
    add_box("Lakban_Kiri",  (-W / 2 - 0.002, 0.0, H - 0.045), (0.005, 0.06, 0.095), mat_lakban),
    add_box("Lakban_Kanan", ( W / 2 + 0.002, 0.0, H - 0.045), (0.005, 0.06, 0.095), mat_lakban),

    # Lubang pegangan (handle) di sisi kiri & kanan
    add_box("Handle_Kiri",  (-W / 2 - 0.001, 0.0, H * 0.68), (0.008, 0.11, 0.035), mat_celah),
    add_box("Handle_Kanan", ( W / 2 + 0.001, 0.0, H * 0.68), (0.008, 0.11, 0.035), mat_celah),

]

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "kardus_tertutup"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "kardus_tertutup.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")
