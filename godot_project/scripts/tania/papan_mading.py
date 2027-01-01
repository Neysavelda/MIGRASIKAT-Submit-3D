import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.75):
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

mat_frame  = make_mat("Mat_MadingFrame", "#3E2C1E", 0.65)
mat_gabus  = make_mat("Mat_MadingGabus", "#A5855A", 0.85)
mat_putih  = make_mat("Mat_KertasPutih", "#ECE8DF", 0.80)
mat_krem   = make_mat("Mat_KertasKrem",  "#D5C9B3", 0.80)

parts = [
    add_box("Frame",    ( 0.0,   0.025, 0.45), (1.20, 0.05, 0.80), mat_frame),
    add_box("Gabus",    ( 0.0,   0.012, 0.45), (1.12, 0.03, 0.72), mat_gabus),
    add_box("Kertas_1", (-0.36, -0.008, 0.58), (0.20, 0.006, 0.26), mat_putih, rot=(0,  0.04, 0)),
    add_box("Kertas_2", (-0.10, -0.008, 0.34), (0.22, 0.006, 0.28), mat_krem,  rot=(0, -0.05, 0)),
    add_box("Kertas_3", ( 0.22, -0.008, 0.52), (0.24, 0.006, 0.24), mat_putih, rot=(0,  0.03, 0)),
    add_box("Kertas_4", ( 0.40, -0.008, 0.28), (0.16, 0.006, 0.20), mat_krem,  rot=(0, -0.04, 0)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "papan_mading"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "papan_mading.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: papan_mading.glb")
