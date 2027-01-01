import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = 0.85
    return mat

def add_sheet(name, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (0.21, 0.297, 0.004)
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

def export_glb(obj, filename):
    out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, filename), export_format='GLB', use_selection=True, export_yup=True)
    print(f"SELESAI: {filename}")

mat_putih = make_mat("Mat_KertasLantaiPutih", "#E5E7EB")
mat_krem  = make_mat("Mat_KertasLantaiKrem",  "#D8CDBA")

s1 = add_sheet("kertas_selembar", (0, 0, 0.003), mat_putih)
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
export_glb(s1, "kertas_selembar.glb")

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

t_parts = [
    add_sheet("Lembar_1", ( 0.0,   0.0,  0.003), mat_putih, rot=(0, 0,  0.04)),
    add_sheet("Lembar_2", ( 0.015, -0.01, 0.008), mat_krem,  rot=(0, 0, -0.18)),
    add_sheet("Lembar_3", (-0.012,  0.012, 0.013), mat_putih, rot=(0, 0,  0.25)),
]
bpy.ops.object.select_all(action='DESELECT')
for o in t_parts: o.select_set(True)
bpy.context.view_layer.objects.active = t_parts[0]
bpy.ops.object.join()
tumpuk = bpy.context.active_object
tumpuk.name = "kertas_tumpuk_3"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
export_glb(tumpuk, "kertas_tumpuk_3.glb")
