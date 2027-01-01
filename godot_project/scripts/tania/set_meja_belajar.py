import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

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
    for p in obj.data.polygons: p.use_smooth = False
    return obj

mat_kayu  = make_mat("Mat_KayuBelajar", "#8A5A32", 0.62)
mat_besi  = make_mat("Mat_BesiGelap",   "#262B33", 0.45, 0.45)
mat_sekat = make_mat("Mat_SekatMeja",   "#5D6773", 0.72)

parts = [
    add_box("Meja_Top", (0, 0, 0.73), (1.80, 0.96, 0.05), mat_kayu),
    add_box("Kaki_1", (-0.82, -0.40, 0.355), (0.06, 0.06, 0.71), mat_besi),
    add_box("Kaki_2", ( 0.82, -0.40, 0.355), (0.06, 0.06, 0.71), mat_besi),
    add_box("Kaki_3", (-0.82,  0.40, 0.355), (0.06, 0.06, 0.71), mat_besi),
    add_box("Kaki_4", ( 0.82,  0.40, 0.355), (0.06, 0.06, 0.71), mat_besi),
    add_box("Sekat_Tengah", (0, 0, 0.89), (1.72, 0.03, 0.27), mat_sekat),
    add_box("Bangku1_Top", (0,  0.76, 0.43), (1.60, 0.34, 0.04), mat_kayu),
    add_box("Bangku1_KL",  (-0.68,  0.76, 0.205), (0.05, 0.28, 0.41), mat_besi),
    add_box("Bangku1_KR",  ( 0.68,  0.76, 0.205), (0.05, 0.28, 0.41), mat_besi),
    add_box("Bangku2_Top", (0, -0.76, 0.43), (1.60, 0.34, 0.04), mat_kayu),
    add_box("Bangku2_KL",  (-0.68, -0.76, 0.205), (0.05, 0.28, 0.41), mat_besi),
    add_box("Bangku2_KR",  ( 0.68, -0.76, 0.205), (0.05, 0.28, 0.41), mat_besi),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "set_meja_belajar"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "set_meja_belajar.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: set_meja_belajar.glb")
