import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix

ASSET_NAME = "pagar_halaman"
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


def make_material(name, hex_color, roughness=0.80, metallic=0.0):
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
    return mat


def add_box(bm, sx, sy, sz, cx, cy, cz, mat_idx, rot_deg=(0.0, 0.0, 0.0)):
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation((cx, cy, cz)) @ rot @ Matrix.Diagonal((sx, sy, sz, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    for f in {face for v in res["verts"] for face in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = False


def add_taper_box(bm, sx0, sy0, sx1, sy1, h, cx, cy, z0, mat_idx):
    hx0, hy0 = sx0 * 0.5, sy0 * 0.5
    hx1, hy1 = sx1 * 0.5, sy1 * 0.5
    z1 = z0 + h
    v = [
        bm.verts.new((cx - hx0, cy - hy0, z0)),
        bm.verts.new((cx + hx0, cy - hy0, z0)),
        bm.verts.new((cx + hx0, cy + hy0, z0)),
        bm.verts.new((cx - hx0, cy + hy0, z0)),
        bm.verts.new((cx - hx1, cy - hy1, z1)),
        bm.verts.new((cx + hx1, cy - hy1, z1)),
        bm.verts.new((cx + hx1, cy + hy1, z1)),
        bm.verts.new((cx - hx1, cy + hy1, z1)),
    ]
    faces = [
        bm.faces.new((v[3], v[2], v[1], v[0])),
        bm.faces.new((v[4], v[5], v[6], v[7])),
        bm.faces.new((v[0], v[1], v[5], v[4])),
        bm.faces.new((v[1], v[2], v[6], v[5])),
        bm.faces.new((v[2], v[3], v[7], v[6])),
        bm.faces.new((v[3], v[0], v[4], v[7])),
    ]
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False


def add_cyl(bm, radius, depth, cx, cy, cz, mat_idx, segments=8):
    mat = Matrix.Translation((cx, cy, cz))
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
        make_material("Mat_Beton", "#3E4A5C", roughness=0.84),
        make_material("Mat_Lis", "#242B35", roughness=0.85),
        make_material("Mat_Bibir", "#1F2630", roughness=0.85),
        make_material("Mat_Besi", "#2B323D", roughness=0.45, metallic=0.70),
    ]

    bm = bmesh.new()
    add_box(bm, 3.40, 0.30, 0.08, 0.0, 0.0, 0.04, 1)    # 0.00 - 0.08
    add_box(bm, 3.40, 0.24, 0.24, 0.0, 0.0, 0.20, 0)    # 0.08 - 0.32
    add_box(bm, 3.40, 0.26, 0.04, 0.0, 0.0, 0.34, 2)    # 0.32 - 0.36

    for px in (-1.84, 1.84):
        add_box(bm, 0.32, 0.34, 0.10, px, 0.0, 0.05, 1)
        add_box(bm, 0.28, 0.28, 1.12, px, 0.0, 0.66, 0)
        add_box(bm, 0.32, 0.32, 0.06, px, 0.0, 1.25, 2)
        add_taper_box(bm, 0.32, 0.32, 0.08, 0.08, 0.12, px, 0.0, 1.28, 2)  # puncak 1.40

    for rz in (0.48, 1.00, 1.16):
        add_box(bm, 3.40, 0.05, 0.045, 0.0, 0.0, rz, 3)

    step = 3.40 / 12.0
    for i in range(11):
        bx = -1.70 + (i + 1) * step
        add_cyl(bm, 0.022, 0.88, bx, 0.0, 0.80, 3, segments=8)             # 0.36 - 1.24
        add_taper_box(bm, 0.048, 0.048, 0.008, 0.008, 0.11, bx, 0.0, 1.24, 3)  # ujung 1.35

    for i in range(10):
        dx = -1.70 + (i + 1.5) * step
        add_box(bm, 0.072, 0.036, 0.072, dx, 0.0, 1.08, 3, rot_deg=(0.0, 45.0, 0.0))

    obj = finalize_object("PagarHalaman", bm, materials)
    export_glb(obj)


if __name__ == "__main__":
    main()