import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.80):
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

mat_kardus = make_mat("Mat_Kardus", "#9C734B", 0.82)
mat_lakban = make_mat("Mat_Lakban", "#6E5032", 0.72)

parts = [
    add_box("Box_1",    (-0.18, -0.05, 0.18), (0.40, 0.38, 0.36), mat_kardus),
    add_box("Lakban_1", (-0.18, -0.05, 0.362), (0.06, 0.382, 0.004), mat_lakban),
    add_box("Box_2",    ( 0.22, -0.02, 0.16), (0.36, 0.34, 0.32), mat_kardus, rot=(0, 0, -0.08)),
    add_box("Lakban_2", ( 0.22, -0.02, 0.322), (0.06, 0.342, 0.004), mat_lakban, rot=(0, 0, -0.08)),
    add_box("Box_3",    (-0.14, -0.03, 0.49), (0.34, 0.32, 0.26), mat_kardus, rot=(0, 0, 0.06)),
    add_box("Lakban_3", (-0.14, -0.03, 0.622), (0.06, 0.322, 0.004), mat_lakban, rot=(0, 0, 0.06)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "kardus_arsip"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "kardus_arsip.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: kardus_arsip.glb")
