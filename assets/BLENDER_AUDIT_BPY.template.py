#!/usr/bin/env python3
"""Headless bpy 模板：把场景事实导出为 asset_qa_gate.py 可消费的 JSON 清单。

运行（必须在 Blender 自己的 Python 解释器中）：
    blender -b /path/to/scene.blend --python assets/BLENDER_AUDIT_BPY.template.py -- \
        --out /tmp/manifest.json --target game

注意：顶层不 import bpy，因此普通 python3 下 --help 仍可运行。
"""

import argparse
import json
import os
import sys


def script_args():
    # Blender 启动时 sys.argv 含大量 blender 参数；只取 `--` 之后的部分。
    # 普通 python3 下（如 --help）没有 `--`，则正常读 argv[1:]。
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return sys.argv[1:]


def collect(target):
    import bmesh
    import bpy

    objects = []
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        mesh = ob.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
        boundary = sum(1 for e in bm.edges if e.is_boundary)
        degenerate = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()

        mesh.calc_loop_triangles()
        srgb_maps, missing = [], []
        for mat in mesh.materials:
            if not mat or not mat.use_nodes:
                continue
            for node in mat.node_tree.nodes:
                if node.type != "TEX_IMAGE" or not node.image:
                    continue
                image = node.image
                low = image.name.lower()
                if any(k in low for k in ("normal", "rough", "metal", "ao")):
                    if image.colorspace_settings.name != "Non-Color":
                        srgb_maps.append(image.name)
                if image.source == "FILE":
                    path = bpy.path.abspath(image.filepath)
                    if not os.path.exists(path):
                        missing.append(image.name)

        max_influences = 0
        for vertex in mesh.vertices:
            count = sum(1 for g in vertex.groups if g.weight > 1e-6)
            max_influences = max(max_influences, count)

        corners = [ob.matrix_world @ __import__("mathutils").Vector(c) for c in ob.bound_box]
        ground_z = min(c.z for c in corners)

        objects.append({
            "name": ob.name,
            "tris": len(mesh.loop_triangles),
            "nonmanifold_edges": nonmanifold,
            "boundary_edges": boundary,
            "degenerate_faces": degenerate,
            "duplicate_verts": 0,
            "ngons": sum(1 for p in mesh.polygons if len(p.vertices) > 4),
            "scale": [round(float(v), 6) for v in ob.scale],
            "uv_maps": len(mesh.uv_layers),
            "material_slots": len(mesh.materials),
            "empty_material_slots": sum(1 for m in mesh.materials if m is None),
            "max_influences": max_influences,
            "ground_z": round(float(ground_z), 6),
            "floating": False,
            "overlaps": [],
            "data_maps_srgb": srgb_maps,
            "missing_textures": missing,
        })

    return {"target": target, "objects": objects,
            "blender_version": bpy.app.version_string}


def main():
    ap = argparse.ArgumentParser(description="导出 Blender 场景事实清单（headless bpy）")
    ap.add_argument("--out", help="输出 JSON 路径；省略则打印到 stdout")
    ap.add_argument("--target", choices=("game", "render", "print"), default="game")
    args = ap.parse_args(script_args())

    manifest = collect(args.target)
    text = json.dumps(manifest, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"manifest written to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
