import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

ASSET_NAME = "pintu_utama"
COLLECTION_NAME = "A02_PintuUtama"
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


def main():
    """Pintu utama: modul 4,00 m x 2,00 m, bukaan bersih 2,40 m x 1,87 m."""
    clear_scene()
    mats = [
        make_mat("Mat_KusenUtama", "#2B313B", roughness=0.65, metallic=0.15),
        make_mat("Mat_BibirDinding", "#1F2630", roughness=0.85),
        make_mat("Mat_DindingLuar", "#3E4A5C", roughness=0.84),
        make_mat("Mat_Gagang", "#CFD7E3", roughness=0.35, metallic=0.65),
        make_mat("Mat_KacaUtama", "#6FA8C4", roughness=0.15),
    ]
    kaca = mats[4]
    bsdf_kaca = next((n for n in kaca.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf_kaca is not None:
        bsdf_kaca.inputs["Alpha"].default_value = 0.35
    if hasattr(kaca, "blend_method"):
        kaca.blend_method = "BLEND"

    kusen = bmesh.new()
    for sisi in (-1.0, 1.0):
        add_box(kusen, 0, (sisi * 1.25, 0.0, 0.935), (0.10, 0.32, 1.87))   # tiang kusen
        add_box(kusen, 2, (sisi * 1.65, 0.0, 1.02), (0.70, 0.28, 1.80))    # badan dinding samping
        add_box(kusen, 1, (sisi * 1.65, 0.0, 0.06), (0.70, 0.32, 0.12))    # lis bawah
    add_box(kusen, 0, (0.0, 0.0, 1.895), (2.60, 0.32, 0.05))               # kusen atas (1.87 - 1.92)
    add_box(kusen, 1, (0.0, 0.0, 1.96), (4.00, 0.32, 0.08))                # bibir atas dinding (1.92 - 2.00)
    objek = [finalize_mesh("KusenUtama", kusen, mats, location=(0.0, 0.0, 0.0))]

    for nama, arah in (("DaunPintuKiri", 1.0), ("DaunPintuKanan", -1.0)):
        d = bmesh.new()
        add_box(d, 4, (arah * 0.595, 0.0, 0.94), (1.01, 0.02, 1.60))       # kaca
        for x in (0.045, 1.145):
            add_box(d, 0, (arah * x, 0.0, 0.94), (0.09, 0.07, 1.84))       # rangka tegak (0.02 - 1.86)
        for z in (0.08, 1.80):
            add_box(d, 0, (arah * 0.595, 0.0, z), (1.01, 0.07, 0.12))      # rangka datar
        for y in (-0.07, 0.07):
            add_box(d, 3, (arah * 1.02, y, 0.94), (0.05, 0.05, 0.46))      # gagang
        objek.append(finalize_mesh(nama, d, mats, location=(-arah * 1.2, 0.0, 0.0)))

    export_glb(objek, ASSET_NAME)


if __name__ == "__main__":
    main()