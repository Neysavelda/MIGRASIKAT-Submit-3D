import bpy, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (srgb_to_linear(int(h[0:2],16)/255), srgb_to_linear(int(h[2:4],16)/255), srgb_to_linear(int(h[4:6],16)/255), a)

def make_mat(name, hex_color, roughness=0.55):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_oranye = make_mat("Mat_ConeOranye", "#E06A24", 0.52)
mat_putih  = make_mat("Mat_ConePutih",  "#EAECEF", 0.45)
mat_alas   = make_mat("Mat_ConeAlas",   "#262A30", 0.72)

def add_cone(name, loc, r1, r2, d, mat, verts=8):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = False
    return obj

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.025))
alas = bpy.context.active_object
alas.name = "Alas"
alas.scale = (0.34, 0.34, 0.05)
alas.data.materials.append(mat_alas)
for p in alas.data.polygons: p.use_smooth = False

parts = [
    alas,
    add_cone("Badan_Bawah", (0, 0, 0.17), 0.135, 0.095, 0.24, mat_oranye),
    add_cone("Strip_Putih", (0, 0, 0.34), 0.096, 0.075, 0.10, mat_putih),
    add_cone("Badan_Atas",  (0, 0, 0.49), 0.076, 0.032, 0.20, mat_oranye),
]

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.active_object
obj.name = "kerucut_jalan"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "kerucut_jalan.glb"), export_format='GLB', use_selection=True, export_yup=True)
print("SELESAI: kerucut_jalan.glb")
