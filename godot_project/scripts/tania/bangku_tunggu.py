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

mat_kayu = make_mat("Mat_KayuBangku", "#7B4B28", 0.65)
mat_besi = make_mat("Mat_BesiBangku", "#22252A", 0.45, 0.4)

parts = [
    add_box("Dudukan",   ( 0.0,   0.0,  0.42), (1.40, 0.38, 0.04), mat_kayu),
    add_box("Sandaran",  ( 0.0,  -0.17, 0.68), (1.40, 0.04, 0.28), mat_kayu, rot=(0.20, 0, 0)),
    add_box("Kaki_L",    (-0.64,  0.0,  0.22), (0.05, 0.36, 0.44), mat_besi),
    add_box("Kaki_R",    ( 0.64,  0.0,  0.22), (0.05, 0.36, 0.44), mat_besi),
    add_box("Tiang_L",   (-0.64, -0.16, 0.58), (0.04, 0.04, 0.36), mat_besi, rot=(0.20, 0, 0)),
    add_box("Tiang_R",   ( 0.64, -0.16, 0.58), (0.04, 0.04, 0.36), mat_besi, rot=(0.20, 0, 0)),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "bangku_tunggu"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "bangku_tunggu.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: bangku_tunggu.glb")
