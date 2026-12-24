import os
from math import radians
import bpy
import bmesh
from mathutils import Euler, Matrix

EXPORT_DIR = r"D:\KULIAH\TUBES_GODOT3D\MIGRASIKAT-Submit-3D\godot_project\assets\models"
ASSET_NAME = "papan_ruang"
COLLECTION_NAME = "N05_PapanRuang"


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


def make_mat(name, hex_color, roughness=0.55, metallic=0.0):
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
        make_mat("Mat_Papan_Bingkai", "#232A34", roughness=0.55, metallic=0.25),  # 0
        make_mat("Mat_Papan_Dasar", "#DCE2EA", roughness=0.55, metallic=0.00),    # 1
        make_mat("Mat_Papan_Label", "#2F5C9E", roughness=0.50, metallic=0.00),    # 2
        make_mat("Mat_Papan_Aksen", "#E6B645", roughness=0.45, metallic=0.00),    # 3
    ]
    bm = bmesh.new()

    # Pelat belakang & bingkai luar (punggung y = 0.0, alas z = 0.0, depan +Y)
    add_box(bm, 0, (0.0, 0.025, 0.23), (0.72, 0.05, 0.46))
    add_box(bm, 0, (0.0, 0.05, 0.44), (0.72, 0.05, 0.04))    # bingkai atas
    add_box(bm, 0, (0.0, 0.05, 0.02), (0.72, 0.05, 0.04))    # bingkai bawah
    add_box(bm, 0, (-0.34, 0.05, 0.23), (0.04, 0.05, 0.38))  # bingkai kiri
    add_box(bm, 0, (0.34, 0.05, 0.23), (0.04, 0.05, 0.38))   # bingkai kanan

    # Bidang putih dasar, pelat biru header, & strip aksen kuning
    add_box(bm, 1, (0.0, 0.056, 0.23), (0.64, 0.016, 0.38))
    add_box(bm, 2, (0.0, 0.068, 0.345), (0.58, 0.012, 0.11))
    add_box(bm, 3, (0.0, 0.068, 0.272), (0.58, 0.012, 0.026))

    finalize_and_export(bm, mats)


if __name__ == "__main__":
    build()