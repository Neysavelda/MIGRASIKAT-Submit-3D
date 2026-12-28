import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

ASSET_NAME = "pintu_ruangan"
COLLECTION_NAME = "A02_PintuRuangan"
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


def export_glb(objects, asset_name):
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
    out_path = os.path.join(OUT_DIR, f"{asset_name}.glb")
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


def buat_pintu(nama, warna_dinding):
    """Modul pintu 2,00 m x 2,00 m, bukaan bersih 1,20 m x 1,87 m."""
    clear_scene()
    mats = [
        make_mat("Mat_KusenPintu", "#2B313B", roughness=0.65, metallic=0.15),
        make_mat("Mat_BibirDinding", "#1F2630", roughness=0.85),
        make_mat("Mat_PintuKayu", "#524136", roughness=0.70),
        make_mat("Mat_MejaKayu", "#6B4E37", roughness=0.72),
        make_mat("Mat_KacaPintu", "#3E6B80", roughness=0.25, metallic=0.10),
        make_mat("Mat_PagarBesi", "#2B323D", roughness=0.45, metallic=0.70),
        make_mat("Mat_GagangPintu", "#CFD7E3", roughness=0.35, metallic=0.65),
        make_mat("Mat_DindingPintu", warna_dinding, roughness=0.83),
    ]

    frame_bm = bmesh.new()
    for sisi in (-1.0, 1.0):
        add_box(frame_bm, 0, (sisi * 0.65, 0.0, 0.935), (0.10, 0.30, 1.87))   # tiang kusen
        add_box(frame_bm, 0, (sisi * 0.68, 0.0, 0.935), (0.08, 0.36, 1.87))   # lis luar kusen
        add_box(frame_bm, 7, (sisi * 0.86, 0.0, 1.02), (0.28, 0.28, 1.80))    # badan dinding samping
        add_box(frame_bm, 1, (sisi * 0.86, 0.0, 0.06), (0.28, 0.32, 0.12))    # lis bawah
    add_box(frame_bm, 1, (0.0, 0.0, 0.010), (1.20, 0.32, 0.020))              # ambang bawah
    add_box(frame_bm, 0, (0.0, 0.0, 1.895), (1.40, 0.30, 0.05))               # kusen atas (1.87 - 1.92)
    add_box(frame_bm, 0, (0.0, 0.0, 1.895), (1.44, 0.36, 0.05))               # lis luar kusen atas
    add_box(frame_bm, 1, (0.0, 0.0, 1.96), (2.00, 0.32, 0.08))                # bibir atas dinding (1.92 - 2.00)

    leaf_bm = bmesh.new()
    add_box(leaf_bm, 2, (0.60, 0.0, 0.945), (1.19, 0.065, 1.838))             # z: 0.026 - 1.864
    add_box(leaf_bm, 5, (0.60, 0.0, 0.116), (1.13, 0.078, 0.180))             # pelat bawah
    add_box(leaf_bm, 3, (0.60, 0.0, 0.540), (0.86, 0.084, 0.480))             # panel luar bawah
    add_box(leaf_bm, 2, (0.60, 0.0, 0.540), (0.66, 0.096, 0.340))             # panel dalam bawah
    add_box(leaf_bm, 3, (0.60, 0.0, 0.920), (1.16, 0.074, 0.120))             # sabuk tengah
    add_box(leaf_bm, 4, (0.60, 0.0, 1.400), (0.64, 0.072, 0.500))             # kaca atas
    add_box(leaf_bm, 0, (0.60, 0.0, 1.670), (0.72, 0.090, 0.040))             # bingkai kaca atas
    add_box(leaf_bm, 0, (0.60, 0.0, 1.130), (0.72, 0.090, 0.040))             # bingkai kaca bawah
    add_box(leaf_bm, 0, (0.26, 0.0, 1.400), (0.040, 0.090, 0.500))            # bingkai kaca kiri
    add_box(leaf_bm, 0, (0.94, 0.0, 1.400), (0.040, 0.090, 0.500))            # bingkai kaca kanan
    add_box(leaf_bm, 5, (0.60, 0.0, 1.400), (0.64, 0.080, 0.030))             # palang kaca

    for hz in (0.32, 0.95, 1.58):
        add_cyl(leaf_bm, 5, (0.0, 0.0, hz), 0.022, 0.022, 0.11, segments=8)

    for sy in (-1.0, 1.0):
        add_box(leaf_bm, 6, (1.08, sy * 0.044, 0.910), (0.060, 0.016, 0.180))
        add_cyl(leaf_bm, 6, (1.08, sy * 0.072, 0.920), 0.014, 0.014, 0.044, segments=8, rot_deg=(-90.0, 0.0, 0.0))
        add_box(leaf_bm, 6, (1.02, sy * 0.100, 0.920), (0.140, 0.024, 0.024))
        add_box(leaf_bm, 1, (1.08, sy * 0.054, 0.855), (0.016, 0.008, 0.030))

    frame_obj = finalize_mesh("KusenPintu", frame_bm, mats, location=(0.0, 0.0, 0.0))
    leaf_obj = finalize_mesh("DaunPintu", leaf_bm, mats, location=(-0.60, 0.0, 0.0))
    export_glb([frame_obj, leaf_obj], nama)


def main():
    buat_pintu("pintu_ruangan", "#566376")


if __name__ == "__main__":
    main()