import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.5, metallic=0.2):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

def add_box(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

mat_kusen = make_mat("Mat_KusenJendela", "#232933", 0.48, 0.35)
mat_kaca  = make_mat("Mat_KacaJendela",  "#4A6E82", 0.18, 0.10)

parts = [
    add_box("Kusen_Atas",   ( 0.0,  0.0, 1.26), (1.20, 0.14, 0.08), mat_kusen),
    add_box("Kusen_Bawah",  ( 0.0,  0.0, 0.04), (1.24, 0.18, 0.08), mat_kusen),
    add_box("Kusen_Kiri",   (-0.56, 0.0, 0.65), (0.08, 0.14, 1.22), mat_kusen),
    add_box("Kusen_Kanan",  ( 0.56, 0.0, 0.65), (0.08, 0.14, 1.22), mat_kusen),
    add_box("Palang_V",     ( 0.0,  0.0, 0.65), (0.05, 0.11, 1.18), mat_kusen),
    add_box("Palang_H",     ( 0.0,  0.0, 0.68), (1.08, 0.11, 0.05), mat_kusen),
    add_box("Kaca",         ( 0.0,  0.0, 0.65), (1.08, 0.04, 1.16), mat_kaca),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "jendela_kampus"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "jendela_kampus.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: jendela_kampus.glb")
