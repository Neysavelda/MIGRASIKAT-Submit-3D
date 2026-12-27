import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

ASSET_NAME = "pos_satpam"
COLLECTION_NAME = "A03_PosSatpam"
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "assets", "models"))


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)) + (1.0,)


def clear_scene():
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


def make_mat(name, hex_color, roughness=0.85, metallic=0.0, emission_hex=None, emission_strength=0.0, specular=None):
    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None) or mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular if specular is not None else (0.25 if metallic == 0.0 and roughness >= 0.7 else 0.5)
    if emission_hex and emission_strength > 0.0:
        em = hex_to_rgba(emission_hex)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = em
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = em
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_matrix(center, rot_deg=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0), base_mat=None):
    rot = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()
    scl = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    mat = Matrix.Translation(center) @ rot @ scl
    return base_mat @ mat if base_mat is not None else mat


def apply_style(verts, mat_idx):
    for f in {face for v in verts for face in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = False


def add_box(bm, mat_idx, center, size, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=make_matrix(center, rot_deg, size, base_mat))
    apply_style(res["verts"], mat_idx)


def add_cyl(bm, mat_idx, center, r_bot, r_top, depth, segments=8, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=r_bot,
        radius2=r_top,
        depth=depth,
        matrix=make_matrix(center, rot_deg, base_mat=base_mat),
    )
    apply_style(res["verts"], mat_idx)


def finalize_mesh(name, bm, mats, location=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return obj


def export_glb(objects):
    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    for obj in objects:
        col.objects.link(obj)
    bpy.context.view_layer.update()
    for o in list(bpy.context.view_layer.objects):
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    with bpy.context.temp_override(active_object=objects[0], selected_objects=objects, selected_editable_objects=objects):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, f"{ASSET_NAME}.glb")
    with bpy.context.temp_override(active_object=objects[0], selected_objects=objects):
        bpy.ops.export_scene.gltf(
            filepath=out_path,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
            export_texcoords=False,
            export_normals=True,
            export_materials="EXPORT",
        )
    print(f"[OK] {out_path}")


def main():
    clear_scene()
    mats = [
        make_mat("Mat_DindingLuar", "#3E4A5C", roughness=0.84),
        make_mat("Mat_DindingDalam", "#566376", roughness=0.82),
        make_mat("Mat_BibirDinding", "#1F2630", roughness=0.85),
        make_mat("Mat_AspalHalaman", "#252B33", roughness=0.90),
        make_mat("Mat_LantaiKoridor", "#2E3642", roughness=0.78),
        make_mat("Mat_KusenPintu", "#2B313B", roughness=0.65, metallic=0.15),
        make_mat("Mat_MejaKayu", "#6B4E37", roughness=0.72),
        make_mat("Mat_RangkaKursi", "#2A2E35", roughness=0.65, metallic=0.20),
        make_mat("Mat_KainKursi", "#3B4A5E", roughness=0.85),
        make_mat("Mat_LayarMonitor", "#3E6B80", roughness=0.25, metallic=0.20),
        make_mat("Mat_KertasTugas", "#F2F4F7", roughness=0.72),
        make_mat("Mat_LampuBohlam", "#FFD166", roughness=0.20, emission_hex="#FFC857", emission_strength=2.8),
    ]

    bm = bmesh.new()

    add_box(bm, 3, (0.0, 0.0, 0.025), (3.56, 3.16, 0.05))
    add_box(bm, 4, (0.0, 0.0, 0.06), (2.84, 2.44, 0.02))

    add_box(bm, 0, (0.0, -1.33, 1.135), (3.20, 0.14, 2.17))
    add_box(bm, 1, (0.0, -1.23, 1.135), (2.80, 0.06, 2.17))

    add_box(bm, 0, (-1.53, 0.0, 0.51), (0.14, 2.40, 0.92))
    add_box(bm, 1, (-1.43, 0.0, 0.51), (0.06, 2.40, 0.92))
    add_box(bm, 0, (-1.53, -1.025, 1.595), (0.14, 0.35, 1.25))
    add_box(bm, 1, (-1.43, -1.025, 1.595), (0.06, 0.35, 1.25))
    add_box(bm, 0, (-1.53, 1.025, 1.595), (0.14, 0.35, 1.25))
    add_box(bm, 1, (-1.43, 1.025, 1.595), (0.06, 0.35, 1.25))
    add_box(bm, 5, (-1.50, 0.0, 1.00), (0.30, 1.72, 0.06))
    add_box(bm, 5, (-1.50, 0.0, 2.18), (0.24, 1.70, 0.08))
    add_box(bm, 5, (-1.50, 0.0, 1.585), (0.06, 0.06, 1.11))

    add_box(bm, 0, (0.0, 1.33, 0.51), (3.20, 0.14, 0.92))
    add_box(bm, 1, (0.0, 1.23, 0.51), (2.80, 0.06, 0.92))
    add_box(bm, 0, (-1.35, 1.33, 1.595), (0.50, 0.14, 1.25))
    add_box(bm, 1, (-1.25, 1.23, 1.595), (0.30, 0.06, 1.25))
    add_box(bm, 0, (1.35, 1.33, 1.595), (0.50, 0.14, 1.25))
    add_box(bm, 1, (1.25, 1.23, 1.595), (0.30, 0.06, 1.25))
    add_box(bm, 5, (0.0, 1.33, 1.00), (2.24, 0.36, 0.06))
    add_box(bm, 5, (0.0, 1.30, 2.18), (2.20, 0.24, 0.08))
    for mx in (-0.36, 0.36):
        add_box(bm, 5, (mx, 1.30, 1.585), (0.06, 0.06, 1.11))

    add_box(bm, 0, (1.53, -1.19, 1.135), (0.14, 0.42, 2.17))
    add_box(bm, 1, (1.43, -1.09, 1.135), (0.06, 0.22, 2.17))
    add_box(bm, 0, (1.53, 0.86, 1.135), (0.14, 1.08, 2.17))
    add_box(bm, 1, (1.43, 0.76, 1.135), (0.06, 0.88, 2.17))
    add_box(bm, 5, (1.50, -0.955, 1.10), (0.26, 0.05, 2.10))
    add_box(bm, 5, (1.50, 0.295, 1.10), (0.26, 0.05, 2.10))
    add_box(bm, 5, (1.50, -0.33, 2.185), (0.26, 1.30, 0.07))

    for cx in (-1.51, 1.51):
        for cy in (-1.31, 1.31):
            add_box(bm, 0, (cx, cy, 1.135), (0.24, 0.24, 2.17))

    add_box(bm, 2, (0.0, -1.30, 2.27), (3.36, 0.30, 0.10))
    add_box(bm, 2, (0.0, 1.30, 2.27), (3.36, 0.30, 0.10))
    add_box(bm, 2, (-1.50, 0.0, 2.27), (0.30, 2.30, 0.10))
    add_box(bm, 2, (1.50, 0.0, 2.27), (0.30, 2.30, 0.10))

    add_box(bm, 2, (0.0, 1.62, 2.15), (3.48, 0.44, 0.07), rot_deg=(-12.0, 0.0, 0.0))
    for sx in (-1.30, 1.30):
        add_box(bm, 5, (sx, 1.54, 2.02), (0.05, 0.30, 0.045), rot_deg=(40.0, 0.0, 0.0))

    add_box(bm, 5, (1.24, 1.425, 1.72), (0.26, 0.05, 0.26))
    add_box(bm, 5, (1.24, 1.465, 1.72), (0.21, 0.04, 0.21))
    add_cyl(bm, 11, (1.24, 1.50, 1.72), 0.07, 0.07, 0.05, segments=8, rot_deg=(-90.0, 0.0, 0.0))

    add_box(bm, 6, (-0.32, 0.90, 0.855), (2.08, 0.56, 0.05))
    add_box(bm, 7, (-1.30, 0.90, 0.45), (0.06, 0.50, 0.76))
    add_box(bm, 7, (0.66, 0.90, 0.45), (0.06, 0.50, 0.76))
    add_box(bm, 7, (-0.32, 1.13, 0.45), (1.90, 0.04, 0.76))
    add_box(bm, 6, (0.42, 0.90, 0.45), (0.42, 0.48, 0.76))
    add_box(bm, 5, (0.42, 0.65, 0.64), (0.14, 0.02, 0.03))
    add_box(bm, 5, (0.42, 0.65, 0.36), (0.14, 0.02, 0.03))

    add_cyl(bm, 7, (-1.06, 0.94, 0.895), 0.10, 0.08, 0.03, segments=8)
    add_cyl(bm, 7, (-1.06, 0.96, 1.08), 0.018, 0.018, 0.36, segments=8)
    add_box(bm, 7, (-1.06, 0.91, 1.26), (0.028, 0.14, 0.028))
    add_cyl(bm, 5, (-1.06, 0.85, 1.21), 0.13, 0.055, 0.12, segments=8)
    add_cyl(bm, 11, (-1.06, 0.85, 1.16), 0.052, 0.042, 0.045, segments=8)

    add_box(bm, 5, (-0.56, 1.02, 0.892), (0.20, 0.16, 0.024))
    add_box(bm, 5, (-0.56, 1.06, 0.98), (0.05, 0.04, 0.16))
    mon_mat = make_matrix((-0.56, 1.02, 1.12), (0.0, 0.0, -14.0))
    add_box(bm, 5, (0.0, 0.0, 0.0), (0.46, 0.045, 0.28), base_mat=mon_mat)
    add_box(bm, 9, (0.0, -0.024, 0.0), (0.40, 0.008, 0.22), base_mat=mon_mat)

    add_box(bm, 5, (-0.08, 0.82, 0.888), (0.34, 0.24, 0.016), rot_deg=(0.0, 0.0, 10.0))
    add_box(bm, 10, (-0.08, 0.82, 0.902), (0.30, 0.21, 0.014), rot_deg=(0.0, 0.0, 10.0))

    add_box(bm, 7, (-0.24, 0.28, 0.09), (0.44, 0.05, 0.04))
    add_box(bm, 7, (-0.24, 0.28, 0.09), (0.05, 0.44, 0.04))
    add_cyl(bm, 7, (-0.24, 0.28, 0.10), 0.05, 0.05, 0.06, segments=8)
    add_cyl(bm, 7, (-0.24, 0.28, 0.29), 0.03, 0.03, 0.38, segments=8)
    add_box(bm, 8, (-0.24, 0.28, 0.515), (0.40, 0.38, 0.07))
    add_box(bm, 7, (-0.24, 0.08, 0.72), (0.05, 0.04, 0.38))
    add_box(bm, 8, (-0.24, 0.11, 0.82), (0.36, 0.06, 0.24))

    obj = finalize_mesh("PosSatpam", bm, mats)
    export_glb([obj])


if __name__ == "__main__":
    main()