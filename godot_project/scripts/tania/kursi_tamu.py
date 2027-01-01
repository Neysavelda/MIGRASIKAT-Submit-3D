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

def make_mat(name, hex_color, roughness=0.65, metallic=0.0):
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
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj

mat_kayu = make_mat("Mat_KayuKursi", "#9B6E41", roughness=0.62, metallic=0.0)
mat_besi = make_mat("Mat_BesiKursi", "#26282B", roughness=0.48, metallic=0.40)

parts = [
    # Dudukan kayu (0.44m x 0.42m, tinggi ~0.45m)
    add_box("Dudukan", (0.0, 0.0, 0.44), (0.44, 0.42, 0.04), mat_kayu),

    # Rangka bawah dudukan
    add_box("Rangka_F", ( 0.0,  0.19, 0.40), (0.42, 0.035, 0.04), mat_besi),
    add_box("Rangka_B", ( 0.0, -0.19, 0.40), (0.42, 0.035, 0.04), mat_besi),
    add_box("Rangka_L", (-0.195, 0.0, 0.40), (0.035, 0.40, 0.04), mat_besi),
    add_box("Rangka_R", ( 0.195, 0.0, 0.40), (0.035, 0.40, 0.04), mat_besi),

    # 2 Kaki depan
    add_box("Kaki_FL", (-0.195, 0.19, 0.21), (0.038, 0.038, 0.42), mat_besi),
    add_box("Kaki_FR", ( 0.195, 0.19, 0.21), (0.038, 0.038, 0.42), mat_besi),

    # 2 Kaki belakang + tiang sandaran (menyatu tinggi 0.84m, sedikit miring)
    add_box("Kaki_BL", (-0.195, -0.19, 0.21), (0.038, 0.038, 0.42), mat_besi),
    add_box("Kaki_BR", ( 0.195, -0.19, 0.21), (0.038, 0.038, 0.42), mat_besi),
    add_box("Tiang_SL", (-0.195, -0.21, 0.63), (0.038, 0.038, 0.44), mat_besi, rot=(0.10, 0, 0)),
    add_box("Tiang_SR", ( 0.195, -0.21, 0.63), (0.038, 0.038, 0.44), mat_besi, rot=(0.10, 0, 0)),

    # Palang penghubung bawah kaki (biar kokoh seperti di referensi)
    add_box("Palang_L", (-0.195, 0.0, 0.14), (0.028, 0.36, 0.028), mat_besi),
    add_box("Palang_R", ( 0.195, 0.0, 0.14), (0.028, 0.36, 0.028), mat_besi),
    add_box("Palang_B", ( 0.0, -0.19, 0.14), (0.38, 0.028, 0.028), mat_besi),

    # Frame atas sandaran & papan sandaran kayu
    add_box("Sandaran_Top",  (0.0, -0.23, 0.84), (0.428, 0.038, 0.038), mat_besi, rot=(0.10, 0, 0)),
    add_box("Sandaran_Kayu", (0.0, -0.218, 0.72), (0.37, 0.032, 0.20), mat_kayu, rot=(0.10, 0, 0)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "kursi_tamu"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(
    filepath=os.path.join(out_dir, "kursi_tamu.glb"),
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print("SELESAI: kursi_tamu.glb")
