import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Euler

OUTPUT_PATH = r"D:\KULIAH\TUBES_GODOT3D\MIGRASIKAT-Submit-3D\godot_project\assets\models\mahasiswa_x.glb"
COLLECTION_NAME = "N01_MahasiswaX"
OBJECT_NAME = "mahasiswa_x"


def clear_scene():
    # Bersihkan scene tanpa read_factory_settings agar UI & bpy.context tidak rusak
    active = getattr(bpy.context, "active_object", None)
    if active is not None and active.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)

    bpy.context.view_layer.update()


def hex_to_rgba(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def srgb_to_linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def make_mat(name, hex_color, roughness=0.80, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_matrix(loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0)):
    rot = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()
    return Matrix.Translation(Vector(loc)) @ rot


def add_face(bm, verts, mat_idx):
    try:
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        return f
    except ValueError:
        return None


def add_box(bm, mat_idx, center, size, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    mat = make_matrix(center, rot_deg)
    if base_mat is not None:
        mat = base_mat @ mat
    scale = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ scale)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


def add_taper_box(bm, mat_idx, center, w_bot, d_bot, w_top, d_top, height, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    mat = make_matrix(center, rot_deg)
    if base_mat is not None:
        mat = base_mat @ mat
    hz = height * 0.5
    b = [
        (-w_bot * 0.5, -d_bot * 0.5, -hz),
        ( w_bot * 0.5, -d_bot * 0.5, -hz),
        ( w_bot * 0.5,  d_bot * 0.5, -hz),
        (-w_bot * 0.5,  d_bot * 0.5, -hz),
    ]
    t = [
        (-w_top * 0.5, -d_top * 0.5,  hz),
        ( w_top * 0.5, -d_top * 0.5,  hz),
        ( w_top * 0.5,  d_top * 0.5,  hz),
        (-w_top * 0.5,  d_top * 0.5,  hz),
    ]
    vb = [bm.verts.new(mat @ Vector(p)) for p in b]
    vt = [bm.verts.new(mat @ Vector(p)) for p in t]
    add_face(bm, (vb[3], vb[2], vb[1], vb[0]), mat_idx)
    add_face(bm, (vt[0], vt[1], vt[2], vt[3]), mat_idx)
    for i in range(4):
        j = (i + 1) % 4
        add_face(bm, (vb[i], vb[j], vt[j], vt[i]), mat_idx)


def add_oct_cyl(bm, mat_idx, center, r_bot, r_top, height, rot_deg=(0.0, 0.0, 0.0), base_mat=None, segs=8):
    mat = make_matrix(center, rot_deg)
    if base_mat is not None:
        mat = base_mat @ mat
    hz = height * 0.5
    vb, vt = [], []
    for i in range(segs):
        ang = (2.0 * math.pi * i) / segs + (math.pi / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        vb.append(bm.verts.new(mat @ Vector((ca * r_bot, sa * r_bot, -hz))))
        vt.append(bm.verts.new(mat @ Vector((ca * r_top, sa * r_top,  hz))))
    add_face(bm, tuple(reversed(vb)), mat_idx)
    add_face(bm, tuple(vt), mat_idx)
    for i in range(segs):
        j = (i + 1) % segs
        add_face(bm, (vb[i], vb[j], vt[j], vt[i]), mat_idx)


def add_chamfer_prism(bm, mat_idx, center, w_bot, d_bot, w_top, d_top, height, chamfer=0.04, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    mat = make_matrix(center, rot_deg)
    if base_mat is not None:
        mat = base_mat @ mat
    hz = height * 0.5

    def ring_pts(w, d, z):
        hx, hy = w * 0.5, d * 0.5
        c = min(chamfer, hx * 0.45, hy * 0.45)
        return [
            (-hx + c, -hy, z), ( hx - c, -hy, z),
            ( hx, -hy + c, z), ( hx,  hy - c, z),
            ( hx - c,  hy, z), (-hx + c,  hy, z),
            (-hx,  hy - c, z), (-hx, -hy + c, z),
        ]

    vb = [bm.verts.new(mat @ Vector(p)) for p in ring_pts(w_bot, d_bot, -hz)]
    vt = [bm.verts.new(mat @ Vector(p)) for p in ring_pts(w_top, d_top,  hz)]
    add_face(bm, tuple(reversed(vb)), mat_idx)
    add_face(bm, tuple(vt), mat_idx)
    for i in range(8):
        j = (i + 1) % 8
        add_face(bm, (vb[i], vb[j], vt[j], vt[i]), mat_idx)


def add_joint(bm, mat_idx, center, radius, scale_xyz=(1.0, 1.0, 1.0), base_mat=None):
    mat = make_matrix(center)
    if base_mat is not None:
        mat = base_mat @ mat
    scale = Matrix.Diagonal((scale_xyz[0], scale_xyz[1], scale_xyz[2], 1.0))
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius, matrix=mat @ scale)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


def add_segment(bm, mat_idx, p0, p1, w0, d0, w1, d1, base_mat=None):
    v0 = Vector(p0)
    v1 = Vector(p1)
    delta = v1 - v0
    length = delta.length
    mid = (v0 + v1) * 0.5
    q = Vector((0.0, 0.0, 1.0)).rotation_difference(delta.normalized())
    mat = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
    if base_mat is not None:
        mat = base_mat @ mat
    hz = length * 0.5
    b = [
        (-w0 * 0.5, -d0 * 0.5, -hz), ( w0 * 0.5, -d0 * 0.5, -hz),
        ( w0 * 0.5,  d0 * 0.5, -hz), (-w0 * 0.5,  d0 * 0.5, -hz),
    ]
    t = [
        (-w1 * 0.5, -d1 * 0.5,  hz), ( w1 * 0.5, -d1 * 0.5,  hz),
        ( w1 * 0.5,  d1 * 0.5,  hz), (-w1 * 0.5,  d1 * 0.5,  hz),
    ]
    vb = [bm.verts.new(mat @ Vector(p)) for p in b]
    vt = [bm.verts.new(mat @ Vector(p)) for p in t]
    add_face(bm, (vb[3], vb[2], vb[1], vb[0]), mat_idx)
    add_face(bm, (vt[0], vt[1], vt[2], vt[3]), mat_idx)
    for i in range(4):
        j = (i + 1) % 4
        add_face(bm, (vb[i], vb[j], vt[j], vt[i]), mat_idx)


def add_hood_shell(bm, outer_mat_idx, inner_mat_idx, base_mat):
    def mirror_ring(half_pts):
        return [(-x, y, z) for (x, y, z) in half_pts[:4]] + list(reversed(half_pts))

    # Bukaan depan dimajukan & diturunkan agar dahi atas dan ubun-ubun tertutup rapat tanpa rambut
    rings_data = [
        [(0.070, 0.090, 0.015), (0.126, 0.080, 0.105), (0.134, 0.094, 0.205), (0.106, 0.130, 0.270), (0.000, 0.140, 0.282)],
        [(0.118, 0.005, 0.010), (0.145, 0.005, 0.102), (0.152, 0.005, 0.212), (0.122, 0.025, 0.306), (0.000, 0.030, 0.336)],
        [(0.125, -0.055, 0.008), (0.138, -0.060, 0.100), (0.142, -0.065, 0.208), (0.110, -0.068, 0.300), (0.000, -0.074, 0.334)],
        [(0.098, -0.110, 0.015), (0.112, -0.122, 0.100), (0.116, -0.132, 0.195), (0.088, -0.138, 0.275), (0.000, -0.148, 0.305)],
        [(0.052, -0.126, 0.020), (0.062, -0.148, 0.095), (0.065, -0.165, 0.172), (0.048, -0.172, 0.232), (0.000, -0.180, 0.255)],
    ]

    rings = [[bm.verts.new(base_mat @ Vector(p)) for p in mirror_ring(r)] for r in rings_data]

    spine_pts = [
        (0.000, -0.128, 0.022),
        (0.000, -0.152, 0.088),
        (0.000, -0.176, 0.150),
        (0.000, -0.188, 0.198),
        (0.000, -0.192, 0.220),
    ]
    spine = [bm.verts.new(base_mat @ Vector(p)) for p in spine_pts]

    for i in range(4):
        for k in range(8):
            add_face(bm, (rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1], rings[i][k]), outer_mat_idx)

    for k in range(8):
        s0, s1 = (spine[k], spine[k + 1]) if k < 4 else (spine[8 - k], spine[7 - k])
        add_face(bm, (s0, s1, rings[4][k + 1], rings[4][k]), outer_mat_idx)

    rim_in_half = [
        (0.060, 0.084, 0.024),
        (0.112, 0.072, 0.108),
        (0.118, 0.084, 0.203),
        (0.094, 0.122, 0.244),
        (0.000, 0.132, 0.252),
    ]
    rim_in = [bm.verts.new(base_mat @ Vector(p)) for p in mirror_ring(rim_in_half)]

    for k in range(8):
        add_face(bm, (rings[0][k], rings[0][k + 1], rim_in[k + 1], rim_in[k]), outer_mat_idx)

    lining_back_half = [
        (0.062, 0.055, 0.024),
        (0.112, 0.020, 0.108),
        (0.120, 0.020, 0.202),
        (0.096, 0.040, 0.268),
        (0.000, 0.050, 0.286),
    ]
    lining_back = [bm.verts.new(base_mat @ Vector(p)) for p in mirror_ring(lining_back_half)]
    lining_center = bm.verts.new(base_mat @ Vector((0.000, -0.050, 0.175)))

    for k in range(8):
        add_face(bm, (rim_in[k], rim_in[k + 1], lining_back[k + 1], lining_back[k]), inner_mat_idx)
        add_face(bm, (lining_back[k], lining_back[k + 1], lining_center), inner_mat_idx)

    chin_out = bm.verts.new(base_mat @ Vector((0.000, 0.094, 0.002)))
    chin_in = bm.verts.new(base_mat @ Vector((0.000, 0.056, 0.024)))
    add_face(bm, (chin_out, rings[0][0], rim_in[0], chin_in), outer_mat_idx)
    add_face(bm, (rings[0][8], chin_out, chin_in, rim_in[8]), outer_mat_idx)
    add_face(bm, (chin_in, rim_in[0], lining_back[0]), inner_mat_idx)
    add_face(bm, (rim_in[8], chin_in, lining_back[8]), inner_mat_idx)
    add_face(bm, (chin_in, lining_back[0], lining_back[8]), inner_mat_idx)
    add_face(bm, (lining_back[8], lining_back[0], lining_center), inner_mat_idx)

    bottom_loop = [
        chin_out,
        rings[0][0], rings[1][0], rings[2][0], rings[3][0], rings[4][0], spine[0],
        rings[4][8], rings[3][8], rings[2][8], rings[1][8], rings[0][8],
    ]
    bot_center = bm.verts.new(base_mat @ Vector((0.000, -0.025, 0.015)))
    for k in range(len(bottom_loop)):
        kn = (k + 1) % len(bottom_loop)
        add_face(bm, (bottom_loop[kn], bottom_loop[k], bot_center), outer_mat_idx)


def finalize_and_export(bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    if bm.verts:
        min_x = min(v.co.x for v in bm.verts)
        max_x = max(v.co.x for v in bm.verts)
        min_y = min(v.co.y for v in bm.verts)
        max_y = max(v.co.y for v in bm.verts)
        min_z = min(v.co.z for v in bm.verts)
        offset = Vector((-(min_x + max_x) * 0.5, -(min_y + max_y) * 0.5, -min_z))
        bmesh.ops.translate(bm, verts=bm.verts, vec=offset)

    mesh = bpy.data.meshes.new(OBJECT_NAME)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(OBJECT_NAME, mesh)
    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    col.objects.link(obj)

    for m in mats:
        obj.data.materials.append(m)

    for poly in obj.data.polygons:
        poly.use_smooth = False

    bpy.context.view_layer.update()
    for o in list(bpy.context.view_layer.objects):
        if o is not None:
            o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with bpy.context.temp_override(active_object=obj, selected_objects=[obj]):
        bpy.ops.export_scene.gltf(
            filepath=OUTPUT_PATH,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_apply=True,
            export_texcoords=False,
            export_normals=True,
            export_materials="EXPORT",
        )


def build():
    clear_scene()

    mats = [
        make_mat("Mat_Player_Hoodie",  "#4D5D70", roughness=0.80, metallic=0.00),  # 0
        make_mat("Mat_Player_Ransel",  "#A06238", roughness=0.78, metallic=0.00),  # 1
        make_mat("Mat_Player_Map",     "#F2994A", roughness=0.45, metallic=0.00),  # 2
        make_mat("Mat_Kertas_Tugas",   "#F2F4F7", roughness=0.72, metallic=0.00),  # 3
        make_mat("Mat_Celana_Gelap",   "#1E2530", roughness=0.82, metallic=0.00),  # 4
        make_mat("Mat_Kulit_Netral",   "#D9B391", roughness=0.85, metallic=0.00),  # 5
        make_mat("Mat_Rambut_Gelap",   "#1F2630", roughness=0.85, metallic=0.00),  # 6
        make_mat("Mat_Aksen_Gelap",    "#232A34", roughness=0.85, metallic=0.00),  # 7
        make_mat("Mat_Frame_Kacamata", "#1E242E", roughness=0.30, metallic=0.35),  # 8
        make_mat("Mat_Mulut_Halus",    "#524136", roughness=0.85, metallic=0.00),  # 9
    ]

    bm = bmesh.new()

    # 1. KAKI MENYAMBUNG & SEPATU
    for sx in (-1.0, 1.0):
        hip = (sx * 0.115, -0.025, 0.720)
        knee = (sx * 0.118, 0.032, 0.395)
        ankle = (sx * 0.115, -0.010, 0.105)

        add_joint(bm, 4, hip, 0.088, (0.95, 0.95, 1.0))
        add_segment(bm, 4, hip, knee, 0.155, 0.155, 0.132, 0.132)
        add_joint(bm, 4, knee, 0.072, (0.95, 0.95, 1.0))
        add_segment(bm, 4, knee, ankle, 0.132, 0.132, 0.108, 0.108)

        add_box(bm, 4, (sx * 0.115, 0.040, 0.062), (0.125, 0.220, 0.085))
        add_box(bm, 7, (sx * 0.115, 0.045, 0.016), (0.132, 0.232, 0.032))

    # 2. TORSO HOODIE (ROTASI X NEGATIF = BUNGKUK KE DEPAN) & TALI HOODIE
    torso_mat = make_matrix((0.0, 0.0, 0.730), (-7.0, 0.0, 0.0))

    add_taper_box(bm, 4, (0.0, -0.015, 0.010), 0.36, 0.23, 0.39, 0.25, 0.15, base_mat=torso_mat)
    add_taper_box(bm, 0, (0.0, 0.0, 0.280), 0.40, 0.24, 0.47, 0.27, 0.42, base_mat=torso_mat)
    add_taper_box(bm, 0, (0.0, 0.0, 0.075), 0.38, 0.23, 0.40, 0.24, 0.075, base_mat=torso_mat)
    add_taper_box(bm, 0, (0.0, 0.005, 0.500), 0.32, 0.23, 0.25, 0.20, 0.085, base_mat=torso_mat)

    for sx in (-0.052, 0.052):
        add_box(bm, 3, (sx, 0.138, 0.405), (0.022, 0.020, 0.145), base_mat=torso_mat)
        add_box(bm, 7, (sx, 0.140, 0.328), (0.024, 0.022, 0.022), base_mat=torso_mat)

    # 3. RANSEL PUNGGUNG (-Y) & TALI BAHU
    add_taper_box(bm, 1, (0.0, -0.205, 0.285), 0.33, 0.175, 0.27, 0.140, 0.39, base_mat=torso_mat)
    add_taper_box(bm, 1, (0.0, -0.195, 0.470), 0.29, 0.165, 0.23, 0.125, 0.075, base_mat=torso_mat)
    add_taper_box(bm, 1, (0.0, -0.300, 0.200), 0.24, 0.068, 0.22, 0.055, 0.175, base_mat=torso_mat)
    add_box(bm, 4, (0.0, -0.165, 0.520), (0.11, 0.030, 0.045), base_mat=torso_mat)
    for sx in (-0.170, 0.170):
        add_box(bm, 1, (sx, -0.205, 0.195), (0.055, 0.105, 0.15), base_mat=torso_mat)
    for sx in (-0.085, 0.085):
        add_box(bm, 4, (sx, -0.275, 0.425), (0.038, 0.024, 0.10), base_mat=torso_mat)
    for sx in (-0.125, 0.125):
        add_box(bm, 4, (sx, 0.015, 0.465), (0.052, 0.26, 0.038), base_mat=torso_mat)
        add_box(bm, 4, (sx, 0.130, 0.295), (0.048, 0.032, 0.31), base_mat=torso_mat)

    # 4. LENGAN MENYAMBUNG & MAP TUGAS ORANYE
    for sx in (-1.0, 1.0):
        shoulder = (sx * 0.225, 0.010, 0.415)
        elbow = (sx * 0.268, 0.145, 0.205)
        wrist = (sx * 0.180, 0.325, 0.245)

        add_joint(bm, 0, shoulder, 0.072, (1.0, 1.0, 1.0), base_mat=torso_mat)
        add_segment(bm, 0, shoulder, elbow, 0.130, 0.130, 0.112, 0.112, base_mat=torso_mat)
        add_joint(bm, 0, elbow, 0.058, (1.0, 1.0, 1.0), base_mat=torso_mat)
        add_segment(bm, 0, elbow, wrist, 0.112, 0.112, 0.092, 0.092, base_mat=torso_mat)
        add_joint(bm, 5, (sx * 0.182, 0.345, 0.252), 0.046, (0.95, 1.15, 0.95), base_mat=torso_mat)

    map_mat = torso_mat @ make_matrix((0.0, 0.355, 0.250), (14.0, 0.0, 0.0))
    add_box(bm, 2, (0.0, 0.0, 0.0), (0.38, 0.285, 0.026), base_mat=map_mat)
    add_box(bm, 3, (0.0, 0.0, 0.020), (0.29, 0.215, 0.018), base_mat=map_mat)
    add_box(bm, 2, (0.0, 0.027, -0.014), (0.37, 0.110, 0.014), base_mat=map_mat)

    # 5. KEPALA, WAJAH, FRAME KACAMATA & HOODIE TERTUTUP PENUH (NUNDUK TOTAL -17 DERAJAT)
    head_mat = torso_mat @ make_matrix((0.0, 0.015, 0.495), (-10.0, 0.0, 0.0))

    add_oct_cyl(bm, 5, (0.0, 0.000, 0.055), 0.072, 0.068, 0.120, base_mat=head_mat)
    add_chamfer_prism(bm, 5, (0.0, 0.008, 0.168), 0.196, 0.208, 0.208, 0.222, 0.186, chamfer=0.042, base_mat=head_mat)

    for sx in (-1.0, 1.0):
        add_box(bm, 6, (sx * 0.040, 0.117, 0.192), (0.022, 0.008, 0.024), base_mat=head_mat)
        add_box(bm, 6, (sx * 0.041, 0.118, 0.220), (0.036, 0.008, 0.009), base_mat=head_mat)
    add_box(bm, 5, (0.0, 0.123, 0.160), (0.018, 0.018, 0.024), base_mat=head_mat)
    add_box(bm, 9, (0.0, 0.115, 0.126), (0.036, 0.007, 0.006), base_mat=head_mat)

    fy = 0.128
    fz = 0.192
    frame_w = 0.064
    frame_h = 0.046
    frame_t = 0.0075
    frame_d = 0.010

    for sx in (-1.0, 1.0):
        cx = sx * 0.042
        add_box(bm, 8, (cx, fy, fz + (frame_h - frame_t) * 0.5), (frame_w, frame_d, frame_t), base_mat=head_mat)
        add_box(bm, 8, (cx, fy, fz - (frame_h - frame_t) * 0.5), (frame_w, frame_d, frame_t), base_mat=head_mat)
        add_box(bm, 8, (cx - (frame_w - frame_t) * 0.5, fy, fz), (frame_t, frame_d, frame_h), base_mat=head_mat)
        add_box(bm, 8, (cx + (frame_w - frame_t) * 0.5, fy, fz), (frame_t, frame_d, frame_h), base_mat=head_mat)
        add_box(bm, 8, (sx * 0.104, 0.072, fz + 0.011), (0.008, 0.114, 0.008), base_mat=head_mat)
    add_box(bm, 8, (0.0, fy, fz + 0.009), (0.026, frame_d, frame_t), base_mat=head_mat)

    add_hood_shell(bm, 0, 7, head_mat)

    finalize_and_export(bm, mats)


if __name__ == "__main__":
    build()