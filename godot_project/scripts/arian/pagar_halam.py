import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ASSET_NAME = "pagar_halaman"
COLLECTION_NAME = "A04_PagarHalaman"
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


def add_face(bm, verts, mat_idx):
    f = bm.faces.new(verts)
    f.material_index = mat_idx
    f.smooth = False


def add_box(bm, mat_idx, center, size, rot_deg=(0.0, 0.0, 0.0), base_mat=None):
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=make_matrix(center, rot_deg, size, base_mat))
    apply_style(res["verts"], mat_idx)


def add_taper_box(bm, mat_idx, center, w_bot, d_bot, w_top, d_top, height, rot_deg=(0.0, 0.0, 0.0)):
    mat = make_matrix(center, rot_deg)
    hz = height * 0.5
    vb = [bm.verts.new(mat @ Vector(p)) for p in (
        (-w_bot * 0.5, -d_bot * 0.5, -hz),
        (w_bot * 0.5, -d_bot * 0.5, -hz),
        (w_bot * 0.5, d_bot * 0.5, -hz),
        (-w_bot * 0.5, d_bot * 0.5, -hz),
    )]
    vt = [bm.verts.new(mat @ Vector(p)) for p in (
        (-w_top * 0.5, -d_top * 0.5, hz),
        (w_top * 0.5, -d_top * 0.5, hz),
        (w_top * 0.5, d_top * 0.5, hz),
        (-w_top * 0.5, d_top * 0.5, hz),
    )]
    add_face(bm, (vb[3], vb[2], vb[1], vb[0]), mat_idx)
    add_face(bm, (vt[0], vt[1], vt[2], vt[3]), mat_idx)
    for i in range(4):
        j = (i + 1) % 4
        add_face(bm, (vb[i], vb[j], vt[j], vt[i]), mat_idx)


def add_cyl(bm, mat_idx, center, r_bot, r_top, depth, segments=8, rot_deg=(0.0, 0.0, 0.0)):
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=r_bot,
        radius2=r_top,
        depth=depth,
        matrix=make_matrix(center, rot_deg),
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
        make_mat("Mat_NatUbin", "#242B35", roughness=0.85),
        make_mat("Mat_BibirDinding", "#1F2630", roughness=0.85),
        make_mat("Mat_PagarBesi", "#2B323D", roughness=0.45, metallic=0.70),
    ]

    bm = bmesh.new()
    add_box(bm, 1, (0.0, 0.0, 0.05), (4.00, 0.36, 0.10))
    add_box(bm, 0, (0.0, 0.0, 0.28), (3.30, 0.22, 0.36))
    add_box(bm, 2, (0.0, 0.0, 0.49), (3.30, 0.28, 0.06))

    for px in (-1.80, 1.80):
        add_box(bm, 0, (px, 0.0, 0.96), (0.30, 0.30, 1.72))
        add_box(bm, 1, (px, 0.0, 1.78), (0.35, 0.35, 0.06))
        add_box(bm, 2, (px, 0.0, 1.86), (0.40, 0.40, 0.08))
        add_taper_box(bm, 2, (px, 0.0, 1.94), 0.36, 0.36, 0.18, 0.18, 0.08)

    add_box(bm, 3, (0.0, 0.0, 0.68), (3.30, 0.06, 0.055))
    add_box(bm, 3, (0.0, 0.0, 1.40), (3.30, 0.06, 0.050))
    add_box(bm, 3, (0.0, 0.0, 1.54), (3.30, 0.065, 0.055))

    for i in range(11):
        x = -1.45 + i * 0.29
        add_cyl(bm, 3, (x, 0.0, 1.10), 0.022, 0.022, 1.16, segments=8)
        add_box(bm, 3, (x, 0.0, 1.67), (0.062, 0.062, 0.035))
        add_cyl(bm, 3, (x, 0.0, 1.75), 0.032, 0.004, 0.14, segments=4)

    for i in range(10):
        x = -1.305 + i * 0.29
        add_box(bm, 3, (x, 0.0, 1.47), (0.065, 0.04, 0.065), rot_deg=(0.0, 45.0, 0.0))

    obj = finalize_mesh("PagarHalaman", bm, mats)
    export_glb([obj])


if __name__ == "__main__":
    main()