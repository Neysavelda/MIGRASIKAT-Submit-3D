import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.5, metallic=0.0):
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

def add_cyl(name, loc, r, d, mat, verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

mat_putih = make_mat("Mat_DispenserPutih", "#D8DEE6", 0.48)
mat_abu   = make_mat("Mat_DispenserAbu",   "#4B5563", 0.55)
mat_galon = make_mat("Mat_GalonBiru",      "#5B9BD5", 0.28)
mat_merah = make_mat("Mat_KeranMerah",     "#C93B3B", 0.45)
mat_biru  = make_mat("Mat_KeranBiru",      "#3B82C9", 0.45)

parts = [
    add_box("Body",      (0, 0, 0.48), (0.34, 0.34, 0.96), mat_putih),
    add_box("Cekungan",  (0, -0.155, 0.72), (0.24, 0.05, 0.22), mat_abu),
    add_box("Tatakan",   (0, -0.18, 0.60), (0.26, 0.10, 0.03), mat_abu),
    add_box("Keran_Panas",  (-0.06, -0.16, 0.78), (0.03, 0.04, 0.05), mat_merah),
    add_box("Keran_Dingin", ( 0.06, -0.16, 0.78), (0.03, 0.04, 0.05), mat_biru),
    add_cyl("Galon_Leher", (0, 0, 1.00), 0.06, 0.08, mat_galon, verts=10),
    add_cyl("Galon_Badan", (0, 0, 1.19), 0.145, 0.32, mat_galon, verts=10),
    add_cyl("Galon_Dasar", (0, 0, 1.36), 0.135, 0.03, mat_galon, verts=10),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "dispenser_galon"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "dispenser_galon.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: dispenser_galon.glb")
