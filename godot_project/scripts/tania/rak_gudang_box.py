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

mat_besi   = make_mat("Mat_RakBesi",  "#4A5563", 0.50, 0.55)
mat_kardus = make_mat("Mat_Kardus",   "#9C734B", 0.82, 0.0)
mat_kardus2= make_mat("Mat_Kardus2",  "#B0865A", 0.82, 0.0)
mat_lakban = make_mat("Mat_Lakban",   "#6E5032", 0.72, 0.0)

parts = [
    add_box("Tiang_1", (-0.62, -0.23, 0.90), (0.05, 0.05, 1.80), mat_besi),
    add_box("Tiang_2", ( 0.62, -0.23, 0.90), (0.05, 0.05, 1.80), mat_besi),
    add_box("Tiang_3", (-0.62,  0.23, 0.90), (0.05, 0.05, 1.80), mat_besi),
    add_box("Tiang_4", ( 0.62,  0.23, 0.90), (0.05, 0.05, 1.80), mat_besi),
    add_box("Rak_1", (0, 0, 0.12), (1.28, 0.50, 0.04), mat_besi),
    add_box("Rak_2", (0, 0, 0.65), (1.28, 0.50, 0.04), mat_besi),
    add_box("Rak_3", (0, 0, 1.20), (1.28, 0.50, 0.04), mat_besi),
    add_box("Rak_4", (0, 0, 1.75), (1.28, 0.50, 0.04), mat_besi),
    add_box("Box_1A", (-0.34, 0.0, 0.30), (0.42, 0.38, 0.32), mat_kardus),
    add_box("Lak_1A", (-0.34, 0.0, 0.462), (0.06, 0.382, 0.005), mat_lakban),
    add_box("Box_1B", ( 0.24, 0.0, 0.28), (0.36, 0.36, 0.28), mat_kardus2, rot=(0, 0, 0.06)),
    add_box("Box_2A", (-0.28, 0.0, 0.84), (0.38, 0.36, 0.34), mat_kardus2, rot=(0, 0, -0.05)),
    add_box("Box_2B", ( 0.26, 0.0, 0.82), (0.40, 0.38, 0.30), mat_kardus),
    add_box("Lak_2B", ( 0.26, 0.0, 0.972), (0.06, 0.382, 0.005), mat_lakban),
    add_box("Box_3A", ( 0.02, 0.0, 1.38), (0.44, 0.36, 0.32), mat_kardus, rot=(0, 0, 0.04)),
    add_box("Box_3B", (-0.42, 0.0, 1.35), (0.28, 0.32, 0.26), mat_kardus2),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "rak_gudang_box"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "rak_gudang_box.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: rak_gudang_box.glb")
