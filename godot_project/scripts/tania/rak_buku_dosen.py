import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.72):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

mat_kayu = make_mat("Mat_RakKayu", "#5C402B", 0.68)
buku_mats = [
    make_mat("Mat_BukuBiru",  "#345E8A", 0.75),
    make_mat("Mat_BukuMerah", "#8C3B3B", 0.75),
    make_mat("Mat_BukuHijau", "#3D6E4B", 0.75),
    make_mat("Mat_BukuKrem",  "#C9B896", 0.78),
]

parts = [
    add_box("Belakang", ( 0.0,   0.16, 0.875), (1.00, 0.04, 1.75), mat_kayu),
    add_box("SampingL", (-0.48,  0.0,  0.875), (0.04, 0.36, 1.75), mat_kayu),
    add_box("SampingR", ( 0.48,  0.0,  0.875), (0.04, 0.36, 1.75), mat_kayu),
    add_box("Ambalan1", ( 0.0,   0.0,  0.06),  (0.96, 0.34, 0.04), mat_kayu),
    add_box("Ambalan2", ( 0.0,   0.0,  0.50),  (0.96, 0.34, 0.04), mat_kayu),
    add_box("Ambalan3", ( 0.0,   0.0,  0.94),  (0.96, 0.34, 0.04), mat_kayu),
    add_box("Ambalan4", ( 0.0,   0.0,  1.38),  (0.96, 0.34, 0.04), mat_kayu),
    add_box("Atas",     ( 0.0,   0.0,  1.73),  (1.00, 0.36, 0.04), mat_kayu),
]

rak_z = [0.08, 0.52, 0.96, 1.40]
for r_idx, z0 in enumerate(rak_z):
    for b_idx in range(7):
        x = -0.36 + b_idx * 0.11 + (0.02 if r_idx % 2 else 0.0)
        h = 0.24 + ((b_idx + r_idx) % 3) * 0.04
        m = buku_mats[(b_idx + r_idx) % len(buku_mats)]
        parts.append(add_box(f"Buku_{r_idx}_{b_idx}", (x, 0.02, z0 + h / 2.0), (0.06, 0.22, h), m))

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "rak_buku_dosen"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "rak_buku_dosen.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: rak_buku_dosen.glb")
