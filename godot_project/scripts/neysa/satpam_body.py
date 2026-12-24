import os
from math import radians
import bpy
import bmesh
from mathutils import Euler, Matrix

EXPORT_DIR = r"D:\KULIAH\TUBES_GODOT3D\MIGRASIKAT-Submit-3D\godot_project\assets\models"
ASSET_NAME = "satpam_body"
COLLECTION_NAME = "N02_SatpamBody"


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0):
    h = hex_str.lstrip("#")
    return (
        srgb_to_linear(int(h[0:2], 16) / 255.0),
        srgb_to_linear(int(h[2:4], 16) / 255.0),
        srgb_to_linear(int(h[4:6], 16) / 255.0),
        alpha,
    )


def make_mat(name, hex_color, roughness=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def clear_scene():
    if bpy.context.mode != "OBJECT" and bpy.context.active_object:
        bpy.ops.object.mode_set(mode="OBJECT")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in (bpy.data.meshes, bpy.data.materials, bpy.data.collections):
        for block in list(col):
            if block.users == 0:
                col.remove(block)


def make_matrix(center, rot_deg=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    rot = Euler(tuple(radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()
    scl = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    return Matrix.Translation(center) @ rot @ scl


def apply_face_style(res_verts, mat_idx):
    seen = set()
    for v in res_verts:
        for f in v.link_faces:
            if f not in seen:
                f.material_index = mat_idx
                f.smooth = False
                seen.add(f)


def add_box(bm, mat_idx, center, size, rot_deg=(0.0, 0.0, 0.0)):
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=make_matrix(center, rot_deg, size))
    apply_face_style(res["verts"], mat_idx)


def add_cyl(bm, mat_idx, center, r_bottom, r_top, depth, segments=8, rot_deg=(0.0, 0.0, 0.0)):
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=r_bottom,
        radius2=r_top,
        depth=depth,
        matrix=make_matrix(center, rot_deg),
    )
    apply_face_style(res["verts"], mat_idx)


def finalize_and_export(bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{ASSET_NAME}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    for m in mats:
        mesh.materials.append(m)
    for p in mesh.polygons:
        p.use_smooth = False

    obj = bpy.data.objects.new(ASSET_NAME, mesh)
    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    col.objects.link(obj)

    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    os.makedirs(EXPORT_DIR, exist_ok=True)
    out_path = os.path.join(EXPORT_DIR, f"{ASSET_NAME}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        export_yup=True,
        use_selection=True,
        export_materials="EXPORT",
    )
    print(f"[OK] Exported {out_path}")


def build():
    clear_scene()
    mats = [
        make_mat("Mat_Satpam_Kemeja", "#CFD7E3", roughness=0.75, metallic=0.00),  # 0
        make_mat("Mat_Satpam_Celana", "#1E2530", roughness=0.82, metallic=0.00),  # 1
        make_mat("Mat_Kulit_Netral", "#D9B391", roughness=0.85, metallic=0.00),   # 2 (koordinasi tim)
        make_mat("Mat_Aksen_Gelap", "#232A34", roughness=0.55, metallic=0.25),    # 3
        make_mat("Mat_Aksen_Emas", "#E6B645", roughness=0.45, metallic=0.00),     # 4
        make_mat("Mat_Rambut_Gelap", "#1F2630", roughness=0.85, metallic=0.00),   # 5
    ]
    bm = bmesh.new()

    # Sepatu (bottom tepat di z = 0.0) & kaki
    for sx in (-0.12, 0.12):
        add_box(bm, 1, (sx, 0.04, 0.055), (0.15, 0.27, 0.11))
        add_box(bm, 1, (sx, 0.00, 0.45), (0.16, 0.18, 0.70))

    # Pinggul, sabuk, gesper emas
    add_box(bm, 1, (0.0, 0.0, 0.82), (0.42, 0.24, 0.14))
    add_box(bm, 1, (0.0, 0.0, 0.89), (0.45, 0.27, 0.065))
    add_box(bm, 4, (0.0, 0.14, 0.89), (0.08, 0.025, 0.055))

    # Torso kemeja + detail kerah, dasi, epaulet, saku, lencana
    add_box(bm, 0, (0.0, 0.0, 1.15), (0.48, 0.26, 0.48))
    add_box(bm, 3, (0.0, 0.0, 1.395), (0.24, 0.20, 0.055))
    add_box(bm, 3, (0.0, 0.135, 1.22), (0.055, 0.025, 0.28))
    add_box(bm, 3, (-0.20, 0.0, 1.40), (0.11, 0.08, 0.03))
    add_box(bm, 3, (0.20, 0.0, 1.40), (0.11, 0.08, 0.03))
    add_box(bm, 3, (-0.12, 0.135, 1.27), (0.10, 0.02, 0.035))
    add_box(bm, 4, (-0.12, 0.14, 1.31), (0.05, 0.02, 0.05))

    # Lengan kiri (santai di samping)
    add_box(bm, 0, (-0.30, 0.0, 1.26), (0.14, 0.14, 0.24), (0, 6, 0))
    add_box(bm, 2, (-0.32, 0.02, 1.04), (0.105, 0.105, 0.26), (8, 4, 0))
    add_box(bm, 2, (-0.32, 0.04, 0.89), (0.095, 0.10, 0.10))

    # Lengan kanan (maju ke +Y memegang senter_satpam)
    add_box(bm, 0, (0.30, 0.04, 1.27), (0.14, 0.14, 0.24), (25, -4, 0))
    add_box(bm, 2, (0.30, 0.22, 1.14), (0.105, 0.28, 0.105), (-8, 0, 0))
    add_box(bm, 2, (0.30, 0.38, 1.115), (0.10, 0.11, 0.10))

    # Leher, kepala, & rambut pendek (puncak kepala z = 1.70 m)
    add_cyl(bm, 2, (0.0, 0.0, 1.43), 0.075, 0.075, 0.10, segments=8)
    add_box(bm, 2, (0.0, 0.01, 1.575), (0.25, 0.24, 0.25))
    add_box(bm, 5, (0.0, -0.09, 1.60), (0.26, 0.09, 0.19))
    add_box(bm, 5, (-0.125, -0.02, 1.60), (0.035, 0.18, 0.14))
    add_box(bm, 5, (0.125, -0.02, 1.60), (0.035, 0.18, 0.14))

    finalize_and_export(bm, mats)


if __name__ == "__main__":
    build()