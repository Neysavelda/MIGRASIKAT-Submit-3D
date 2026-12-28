import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

ASSET_NAME = "pos_satpam"
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "assets", "models"))


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)) + (1.0,)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)


def make_material(name, hex_color, roughness=0.80, metallic=0.0, emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    if emission_hex and emission_strength > 0.0:
        em = hex_to_rgba(emission_hex)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = em
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = em
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(bm, sx, sy, sz, cx, cy, cz, mat_idx, rot_deg=(0.0, 0.0, 0.0)):
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation((cx, cy, cz)) @ rot @ Matrix.Diagonal((sx, sy, sz, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    for f in {face for v in res["verts"] for face in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = False


def add_cyl(bm, radius, depth, cx, cy, cz, mat_idx, segments=8, rot_deg=(0.0, 0.0, 0.0)):
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation((cx, cy, cz)) @ rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=mat,
    )
    for f in {face for v in res["verts"] for face in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = False


def finalize_object(name, bm, materials):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def export_glb(obj):
    os.makedirs(OUT_DIR, exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    out_path = os.path.join(OUT_DIR, f"{ASSET_NAME}.glb")
    with bpy.context.temp_override(active_object=obj, selected_objects=[obj]):
        bpy.ops.export_scene.gltf(
            filepath=out_path,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
            export_normals=True,
            export_materials="EXPORT",
        )
    print(f"[OK] {out_path}")


def main():
    clear_scene()
    materials = [
        make_material("Mat_WallOuter", "#3E4A5C", roughness=0.84),
        make_material("Mat_WallInner", "#566376", roughness=0.82),
        make_material("Mat_Bibir", "#1F2630", roughness=0.85),
        make_material("Mat_Aspal", "#252B33", roughness=0.90),
        make_material("Mat_Lantai", "#2E3642", roughness=0.78),
        make_material("Mat_Kusen", "#2B313B", roughness=0.65, metallic=0.15),
        make_material("Mat_MejaKayu", "#6B4E37", roughness=0.65),
        make_material("Mat_KayuGelap", "#524136", roughness=0.70),
        make_material("Mat_RangkaKursi", "#2A2E35", roughness=0.50, metallic=0.40),
        make_material("Mat_KainKursi", "#3B4A5E", roughness=0.80),
        make_material("Mat_Layar", "#3E6B80", roughness=0.25, metallic=0.15, emission_hex="#3E6B80", emission_strength=0.35),
        make_material("Mat_Kertas", "#F2F4F7", roughness=0.72),
        make_material("Mat_LampuBohlam", "#FFD166", roughness=0.20, emission_hex="#FFC857", emission_strength=2.8),
    ]

    bm = bmesh.new()
    boxes = [
        (3.32, 2.92, 0.08, 0.0, 0.0, 0.04, 3),
        (2.80, 2.40, 0.02, 0.0, 0.0, 0.09, 4),
        (3.20, 0.12, 1.64, 0.0, -1.34, 0.90, 0),
        (2.80, 0.08, 1.62, 0.0, -1.24, 0.91, 1),
        (3.24, 0.24, 0.08, 0.0, -1.30, 1.76, 2),
        (0.12, 2.40, 1.64, -1.54, 0.0, 0.90, 0),
        (0.08, 2.40, 1.62, -1.44, 0.0, 0.91, 1),
        (0.24, 2.36, 0.08, -1.50, 0.0, 1.76, 2),
        (0.12, 0.20, 1.64, 1.54, -1.10, 0.90, 0),
        (0.08, 0.20, 1.62, 1.44, -1.10, 0.91, 1),
        (0.24, 0.18, 0.08, 1.50, -1.09, 1.76, 2),
        (0.12, 1.00, 1.64, 1.54, 0.70, 0.90, 0),
        (0.08, 1.00, 1.62, 1.44, 0.70, 0.91, 1),
        (0.24, 0.98, 0.08, 1.50, 0.69, 1.76, 2),
        (0.22, 0.04, 1.64, 1.50, -1.02, 0.90, 5),
        (0.22, 0.04, 1.64, 1.50, 0.22, 0.90, 5),
        (0.24, 1.20, 0.02, 1.50, -0.40, 0.09, 2),
        (3.20, 0.12, 0.78, 0.0, 1.34, 0.47, 0),
        (2.80, 0.08, 0.76, 0.0, 1.24, 0.48, 1),
        (2.16, 0.30, 0.05, 0.0, 1.31, 0.885, 5),
        (0.56, 0.12, 0.86, -1.32, 1.34, 1.29, 0),
        (0.36, 0.08, 0.86, -1.22, 1.24, 1.29, 1),
        (0.56, 0.12, 0.86, 1.32, 1.34, 1.29, 0),
        (0.36, 0.08, 0.86, 1.22, 1.24, 1.29, 1),
        (2.08, 0.22, 0.06, 0.0, 1.30, 1.69, 5),
        (0.05, 0.22, 0.75, -1.015, 1.30, 1.285, 5),
        (0.05, 0.22, 0.75, 1.015, 1.30, 1.285, 5),
        (3.24, 0.24, 0.08, 0.0, 1.30, 1.76, 2),
        (2.20, 0.62, 0.06, -0.10, 0.85, 0.81, 6),
        (0.48, 0.56, 0.68, -0.92, 0.86, 0.44, 6),
        (0.42, 0.03, 0.24, -0.92, 0.57, 0.30, 7),
        (0.42, 0.03, 0.24, -0.92, 0.57, 0.59, 7),
        (0.14, 0.025, 0.025, -0.92, 0.545, 0.30, 8),
        (0.14, 0.025, 0.025, -0.92, 0.545, 0.59, 8),
        (0.05, 0.05, 0.68, 0.90, 0.60, 0.44, 8),
        (0.05, 0.05, 0.68, 0.90, 1.10, 0.44, 8),
        (0.04, 0.45, 0.04, 0.90, 0.85, 0.26, 8),
        (0.04, 0.04, 0.38, -0.37, -0.01, 0.29, 8),
        (0.04, 0.04, 0.38, -0.03, -0.01, 0.29, 8),
        (0.04, 0.04, 0.38, -0.37, 0.33, 0.29, 8),
        (0.04, 0.04, 0.38, -0.03, 0.33, 0.29, 8),
        (0.42, 0.40, 0.07, -0.20, 0.16, 0.515, 9),
        (0.035, 0.035, 0.42, -0.36, -0.02, 0.74, 8),
        (0.035, 0.035, 0.42, -0.04, -0.02, 0.74, 8),
        (0.40, 0.06, 0.26, -0.20, -0.02, 0.85, 9),
        (0.20, 0.16, 0.025, -0.78, 0.92, 0.8525, 8),
        (0.05, 0.04, 0.11, -0.78, 0.94, 0.92, 8),
        (0.46, 0.04, 0.30, -0.78, 0.91, 1.11, 8),
        (0.41, 0.015, 0.24, -0.78, 0.885, 1.11, 10),
        (0.36, 0.26, 0.015, 0.08, 0.80, 0.8475, 5),
        (0.16, 0.22, 0.02, -0.005, 0.80, 0.865, 11),
        (0.16, 0.22, 0.02, 0.165, 0.80, 0.865, 11),
        (0.10, 0.08, 0.14, 1.28, 1.44, 1.40, 5),
        (0.11, 0.11, 0.11, 1.28, 1.49, 1.39, 12),
    ]
    for sx, sy, sz, cx, cy, cz, mi in boxes:
        add_box(bm, sx, sy, sz, cx, cy, cz, mi)

    add_box(bm, 2.36, 0.42, 0.06, 0.0, 1.58, 1.66, 5, rot_deg=(-14.0, 0.0, 0.0))
    add_box(bm, 2.40, 0.04, 0.08, 0.0, 1.79, 1.60, 2, rot_deg=(-14.0, 0.0, 0.0))
    add_box(bm, 0.05, 0.05, 0.36, -1.04, 1.55, 1.51, 5, rot_deg=(-55.0, 0.0, 0.0))
    add_box(bm, 0.05, 0.05, 0.36, 1.04, 1.55, 1.51, 5, rot_deg=(-55.0, 0.0, 0.0))

    add_cyl(bm, 0.09, 0.03, 0.74, 0.94, 0.855, 8, segments=8)
    add_cyl(bm, 0.018, 0.26, 0.74, 0.96, 0.99, 8, segments=8)
    add_cyl(bm, 0.11, 0.09, 0.70, 0.92, 1.13, 5, segments=8)
    add_cyl(bm, 0.05, 0.08, 0.70, 0.92, 1.06, 12, segments=8)

    obj = finalize_object("PosSatpam", bm, materials)
    export_glb(obj)


if __name__ == "__main__":
    main()