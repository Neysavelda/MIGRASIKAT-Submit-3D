import bpy, os, math

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear(h, a=1.0):
    h = h.lstrip('#')
    return (
        srgb_to_linear(int(h[0:2], 16) / 255),
        srgb_to_linear(int(h[2:4], 16) / 255),
        srgb_to_linear(int(h[4:6], 16) / 255),
        a,
    )

def make_mat(name, hex_color, roughness=0.78, metallic=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

def set_flat(obj):
    for p in obj.data.polygons:
        p.use_smooth = False

def add_cyl(name, loc, r, d, mat, verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    set_flat(obj)
    return obj

def add_cone(name, loc, r1, r2, d, mat, verts=10):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    set_flat(obj)
    return obj

def add_broad_leaf(name, origin, length, width, arch, yaw, pitch, mat):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    w1 = width * 0.50
    w2 = width * 0.34
    verts = [
        (0.0,           0.0,  0.0),          # 0: pangkal
        (length * 0.35,  w1,  arch * 0.85),  # 1: kiri tengah
        (length * 0.35, -w1,  arch * 0.85),  # 2: kanan tengah
        (length * 0.38,  0.0, arch * 0.40),  # 3: tulang daun tengah
        (length * 0.72,  w2,  arch * 0.60),  # 4: kiri atas
        (length * 0.72, -w2,  arch * 0.60),  # 5: kanan atas
        (length,        0.0, -arch * 0.30),  # 6: ujung daun
    ]
    faces = [
        (0, 1, 3),
        (0, 3, 2),
        (1, 4, 3),
        (3, 5, 2),
        (4, 6, 3),
        (3, 6, 5),
    ]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.data.materials.append(mat)
    set_flat(obj)

    mod = obj.modifiers.new(name="Solidify", type='SOLIDIFY')
    mod.thickness = 0.012
    mod.offset = 0.0
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

    obj.location = origin
    obj.rotation_euler = (0.0, -pitch, yaw)
    return obj

# ==================== MATERIAL ====================
mat_pot   = make_mat("Mat_PotTanaman", "#6B7278", roughness=0.78)
mat_bibir = make_mat("Mat_PotBibir",   "#7E8790", roughness=0.72)
mat_tanah = make_mat("Mat_TanahPot",   "#3A271B", roughness=0.92)
mat_daun1 = make_mat("Mat_DaunPot1",   "#2E6B3B", roughness=0.80)
mat_daun2 = make_mat("Mat_DaunPot2",   "#4E8F46", roughness=0.76)

# ==================== 1. POT BERBENTUK MERUNCING ====================
parts = [
    add_cone("Pot_Badan", (0.0, 0.0, 0.17), 0.145, 0.195, 0.34, mat_pot, verts=10),
    add_cyl("Pot_Bibir",  (0.0, 0.0, 0.355), 0.215, 0.055, mat_bibir, verts=10),
    add_cyl("Pot_Tanah",  (0.0, 0.0, 0.372), 0.178, 0.025, mat_tanah, verts=10),
]

# ==================== 2. RUMPUN DAUN LEBAR MEKAR ====================
origin_z = 0.37
leaf_specs = [
    # Lapisan luar (panjang & agak rebah)
    (0.36, 0.17, 0.07,    0, 20, mat_daun1),
    (0.34, 0.16, 0.07,   72, 24, mat_daun2),
    (0.37, 0.17, 0.07,  144, 18, mat_daun1),
    (0.35, 0.16, 0.07, -144, 22, mat_daun2),
    (0.36, 0.17, 0.07,  -72, 20, mat_daun1),
    # Lapisan tengah (lebih tegak)
    (0.27, 0.13, 0.05,   36, 48, mat_daun2),
    (0.28, 0.13, 0.05,  112, 52, mat_daun1),
    (0.26, 0.12, 0.05, -172, 46, mat_daun2),
    (0.27, 0.13, 0.05,  -95, 50, mat_daun1),
    (0.25, 0.12, 0.05,  -25, 54, mat_daun2),
    # 2 pucuk di tengah atas
    (0.16, 0.08, 0.03,   60, 72, mat_daun2),
    (0.15, 0.07, 0.03, -120, 75, mat_daun1),
]
for idx, (length, width, arch, yaw_d, pitch_d, mat) in enumerate(leaf_specs):
    parts.append(
        add_broad_leaf(
            f"Daun_{idx}",
            (0.0, 0.0, origin_z),
            length,
            width,
            arch,
            math.radians(yaw_d),
            math.radians(pitch_d),
            mat,
        )
    )

# ==================== JOIN, ORIGIN, & EKSPOR ====================
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

obj = bpy.context.active_object
obj.name = "tanaman_pot"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

out_dir = bpy.path.abspath("//") if bpy.data.filepath else os.path.join(os.path.expanduser("~"), "Desktop")
out_path = os.path.join(out_dir, "tanaman_pot.glb")
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    use_selection=True,
    export_yup=True,
)
print(f"SELESAI: {out_path}")