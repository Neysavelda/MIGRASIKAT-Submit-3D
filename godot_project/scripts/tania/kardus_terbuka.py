import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.82):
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

mat_kardus = make_mat("Mat_KardusTerbuka", "#9C734B", 0.82)
mat_kertas = make_mat("Mat_KertasDalam",   "#E2DCCE", 0.80)

parts = [
    add_box("Alas",   ( 0.0,   0.0,  0.015), (0.44, 0.38, 0.03), mat_kardus),
    add_box("Dind_F", ( 0.0,  -0.18, 0.16),  (0.44, 0.025, 0.32), mat_kardus),
    add_box("Dind_B", ( 0.0,   0.18, 0.16),  (0.44, 0.025, 0.32), mat_kardus),
    add_box("Dind_L", (-0.21,  0.0,  0.16),  (0.025, 0.38, 0.32), mat_kardus),
    add_box("Dind_R", ( 0.21,  0.0,  0.16),  (0.025, 0.38, 0.32), mat_kardus),
    add_box("Flap_F", ( 0.0,  -0.27, 0.36), (0.42, 0.20, 0.02), mat_kardus, rot=(-0.55, 0, 0)),
    add_box("Flap_B", ( 0.0,   0.27, 0.36), (0.42, 0.20, 0.02), mat_kardus, rot=( 0.55, 0, 0)),
    add_box("Flap_L", (-0.29,  0.0,  0.35), (0.18, 0.36, 0.02), mat_kardus, rot=(0, -0.50, 0)),
    add_box("Flap_R", ( 0.29,  0.0,  0.35), (0.18, 0.36, 0.02), mat_kardus, rot=(0,  0.50, 0)),
    add_box("Isi_1", (-0.02, 0.0, 0.12), (0.28, 0.22, 0.16), mat_kertas, rot=(0, 0, 0.08)),
    add_box("Isi_2", ( 0.04, -0.02, 0.22), (0.24, 0.20, 0.05), mat_kertas, rot=(0.12, 0, -0.10)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "kardus_terbuka"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "kardus_terbuka.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: kardus_terbuka.glb")
