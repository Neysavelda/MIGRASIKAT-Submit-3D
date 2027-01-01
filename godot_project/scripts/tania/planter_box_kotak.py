import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.75, metallic=0.0):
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

mat_pot   = make_mat("Mat_PotBeton", "#6B7278", 0.78)
mat_bibir = make_mat("Mat_PotBibir", "#7D858C", 0.72)
mat_tanah = make_mat("Mat_Tanah",    "#3A271B", 0.92)
mat_daun1 = make_mat("Mat_DaunTua",  "#2E6B3B", 0.80)
mat_daun2 = make_mat("Mat_DaunMuda", "#4E8F46", 0.78)

parts = [
    add_box("Pot_Badan", (0, 0, 0.20), (1.16, 0.71, 0.40), mat_pot),
    add_box("Pot_Bibir", (0, 0, 0.41), (1.22, 0.77, 0.06), mat_bibir),
    add_box("Pot_Tanah", (0, 0, 0.425), (1.06, 0.61, 0.04), mat_tanah),
    add_box("Daun_1", (-0.34,  0.10, 0.56), (0.28, 0.16, 0.08), mat_daun1, rot=( 0.25, -0.35,  0.40)),
    add_box("Daun_2", (-0.28, -0.14, 0.58), (0.26, 0.15, 0.08), mat_daun2, rot=(-0.30, -0.25, -0.50)),
    add_box("Daun_3", (-0.12,  0.04, 0.64), (0.26, 0.17, 0.09), mat_daun2, rot=( 0.20,  0.15,  0.25)),
    add_box("Daun_4", ( 0.04, -0.10, 0.60), (0.30, 0.16, 0.08), mat_daun1, rot=(-0.22,  0.10, -0.15)),
    add_box("Daun_5", ( 0.18,  0.12, 0.62), (0.28, 0.16, 0.08), mat_daun2, rot=( 0.28,  0.25, -0.35)),
    add_box("Daun_6", ( 0.34, -0.06, 0.56), (0.28, 0.16, 0.08), mat_daun1, rot=(-0.18,  0.35,  0.45)),
    add_box("Daun_7", ( 0.26,  0.16, 0.54), (0.22, 0.14, 0.07), mat_daun2, rot=( 0.35,  0.20,  0.80)),
    add_box("Daun_8", (-0.02,  0.16, 0.55), (0.24, 0.14, 0.07), mat_daun1, rot=( 0.32, -0.15, -0.70)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "planter_box_kotak"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "planter_box_kotak.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: planter_box_kotak.glb")
