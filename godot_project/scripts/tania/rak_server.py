import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.5, metallic=0.3, emission=None, em_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission:
            bsdf.inputs["Emission Color"].default_value = hex_to_linear(emission)
            bsdf.inputs["Emission Strength"].default_value = em_strength
    return mat

def add_box(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

mat_body  = make_mat("Mat_ServerBody",  "#1F242B", 0.48, 0.55)
mat_panel = make_mat("Mat_ServerPanel", "#2E353F", 0.52, 0.40)
mat_hijau = make_mat("Mat_LedHijau",    "#34D399", 0.30, 0.0, emission="#34D399", em_strength=1.8)
mat_biru  = make_mat("Mat_LedBiru",     "#38BDF8", 0.30, 0.0, emission="#38BDF8", em_strength=1.4)

parts = [
    add_box("Rack_Body", (0, 0, 1.00), (0.80, 0.72, 2.00), mat_body),
]
for i in range(5):
    z = 0.35 + i * 0.34
    parts.append(add_box(f"Slot_{i}", (0, -0.365, z), (0.68, 0.02, 0.24), mat_panel))
    parts.append(add_box(f"LedH_{i}", (-0.24, -0.38, z + 0.04), (0.04, 0.01, 0.025), mat_hijau))
    parts.append(add_box(f"LedB_{i}", (-0.17, -0.38, z + 0.04), (0.04, 0.01, 0.025), mat_biru))
    parts.append(add_box(f"Vent_{i}", ( 0.08, -0.38, z), (0.34, 0.01, 0.10), mat_body))

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "rak_server"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "rak_server.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: rak_server.glb")
