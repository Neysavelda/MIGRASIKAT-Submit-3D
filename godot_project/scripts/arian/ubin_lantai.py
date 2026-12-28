import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

# Sekali Run, ketiga lantai diekspor.
VARIANTS = ("koridor", "aula", "halaman")
COLLECTION_NAME = "A05_UbinLantai"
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


def buat_ubin(varian):
    nama = "ubin_lantai" if varian == "koridor" else f"ubin_{varian}"
    clear_scene()
    bm = bmesh.new()

    if varian == "koridor":      # abu-biru terang, 4 keramik 1 m
        mats = [make_mat("Mat_NatKoridor", "#242B35"),
                make_mat("Mat_KoridorA", "#566376", roughness=0.78),
                make_mat("Mat_KoridorB", "#3E4A5C", roughness=0.78)]
        for cx, cy, m in ((-0.5, -0.5, 1), (0.5, -0.5, 2), (-0.5, 0.5, 2), (0.5, 0.5, 1)):
            add_box(bm, m, (cx, cy, -0.01), (0.95, 0.95, 0.02))
    elif varian == "aula":       # cokelat hangat, papan kayu memanjang
        mats = [make_mat("Mat_NatKayu", "#2A2E35"),
                make_mat("Mat_KayuA", "#524136", roughness=0.72),
                make_mat("Mat_KayuB", "#6B4E37", roughness=0.72)]
        for i, cx in enumerate((-0.75, -0.25, 0.25, 0.75)):
            add_box(bm, 1 + i % 2, (cx, 0.0, -0.01), (0.48, 1.98, 0.02))
    else:                        # halaman: paving bata gelap
        mats = [make_mat("Mat_NatHalaman", "#1A212C"),
                make_mat("Mat_AspalHalaman", "#252B33", roughness=0.90)]
        for baris, cy in enumerate((-0.75, -0.25, 0.25, 0.75)):
            potongan = ((-0.5, 1.0), (0.5, 1.0)) if baris % 2 == 0 else ((-0.75, 0.5), (0.0, 1.0), (0.75, 0.5))
            for cx, lebar in potongan:
                add_box(bm, 1, (cx, cy, -0.01), (lebar - 0.05, 0.45, 0.02))

    add_box(bm, 0, (0.0, 0.0, -0.05), (2.0, 2.0, 0.06))   # dasar / nat
    export_glb([finalize_mesh("UbinLantai", bm, mats)], nama)


def main():
    for varian in VARIANTS:
        buat_ubin(varian)


if __name__ == "__main__":
    main()
