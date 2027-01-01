import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

mat_keset = bpy.data.materials.new(name="Mat_KesetPintu")
mat_keset.use_nodes = True
bsdf = mat_keset.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = hex_to_linear("#242B35")
    bsdf.inputs["Roughness"].default_value = 0.92

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.005))
obj = bpy.context.active_object
obj.name = "keset_pintu"
obj.scale = (0.90, 0.55, 0.01)
obj.data.materials.append(mat_keset)
for p in obj.data.polygons: p.use_smooth = False

bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "keset_pintu.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: keset_pintu.glb")
