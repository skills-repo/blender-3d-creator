#!/usr/bin/env python3
"""几何质检门禁：读取场景清单 JSON，输出可机器判定的 QA 报告。

输入清单示例见 assets/SCENE_MANIFEST.example.json；清单通常由
assets/BLENDER_AUDIT_BPY.template.py 在 Blender 内导出。

用法:
    python3 scripts/asset_qa_gate.py --manifest scene.json [--strict]
    python3 scripts/asset_qa_gate.py --selfcheck
    python3 scripts/asset_qa_gate.py --help
"""

import argparse
import json
import sys

TARGETS = ("game", "render", "print")
NUMERIC_FIELDS = (
    "tris", "nonmanifold_edges", "boundary_edges", "degenerate_faces",
    "duplicate_verts", "ngons", "uv_maps", "empty_material_slots",
    "max_influences", "ground_z",
)


def _num(obj, key, default=0):
    value = obj.get(key, default)
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else default


def audit(manifest):
    errors, warnings = [], []
    checked = 0
    if not isinstance(manifest, dict):
        return {"pass": False, "checked": 0, "errors": ["清单顶层必须是 JSON 对象"], "warnings": []}

    target = manifest.get("target", "game")
    if target not in TARGETS:
        errors.append("target 必须是 game / render / print 之一")
    objects = manifest.get("objects")
    if not isinstance(objects, list) or not objects:
        errors.append("objects 必须是非空数组")
        objects = []

    for obj in objects:
        if not isinstance(obj, dict):
            errors.append("objects 元素必须是对象")
            continue
        checked += 1
        name = str(obj.get("name") or "<unnamed>")

        for key in NUMERIC_FIELDS:
            if key in obj and (
                not isinstance(obj[key], (int, float)) or isinstance(obj[key], bool)
            ):
                errors.append(f"{name}: {key} 必须是数字")

        if _num(obj, "nonmanifold_edges") > 0:
            errors.append(f"{name}: 存在非流形边，需清理多余面或孤立边")
        if _num(obj, "degenerate_faces") > 0:
            errors.append(f"{name}: 存在退化面，需 dissolve_degenerate")
        if _num(obj, "duplicate_verts") > 0:
            errors.append(f"{name}: 存在重复顶点，需 Merge by Distance 并复查 UV")
        if _num(obj, "empty_material_slots") > 0:
            errors.append(f"{name}: 存在空材质槽，目标引擎会显示灰色/洋红")

        scale = obj.get("scale", [1, 1, 1])
        if not isinstance(scale, list) or len(scale) != 3:
            errors.append(f"{name}: scale 必须是长度为 3 的数组")
        else:
            try:
                if any(abs(float(v) - 1.0) > 1e-4 for v in scale):
                    errors.append(f"{name}: 变换未应用（scale != 1），导出前需 transform_apply")
            except (TypeError, ValueError):
                errors.append(f"{name}: scale 元素必须是数字")

        if obj.get("floating") is True:
            errors.append(f"{name}: 存在浮动零件，需吸附、桥接或标注为有意设计")
        overlaps = obj.get("overlaps") or []
        if isinstance(overlaps, list) and overlaps:
            errors.append(f"{name}: 检测到共面重叠，存在 z-fighting 风险：{overlaps[:3]}")
        data_maps = obj.get("data_maps_srgb") or []
        if isinstance(data_maps, list) and data_maps:
            errors.append(f"{name}: 数据贴图被误标为 sRGB，需改为 Non-Color：{data_maps[:3]}")
        missing = obj.get("missing_textures") or []
        if isinstance(missing, list) and missing:
            errors.append(f"{name}: 贴图文件缺失：{missing[:3]}")

        tris = _num(obj, "tris")
        ngons = _num(obj, "ngons")
        boundary = _num(obj, "boundary_edges")

        if target == "print" and boundary > 0:
            errors.append(f"{name}: 打印目标要求 watertight，存在 {boundary} 条开放边")
        if target == "game":
            if tris > 50000:
                warnings.append(f"{name}: {int(tris)} 三角面超出常见游戏预算 50000")
            if _num(obj, "max_influences") > 4:
                errors.append(f"{name}: 单顶点骨骼影响数 > 4，目标引擎可能截断")
        if ngons > 0:
            warnings.append(f"{name}: 存在 {int(ngons)} 个 N-gon，变形区域建议局部重拓扑")
        if _num(obj, "uv_maps", 1) == 0:
            warnings.append(f"{name}: 无 UV 贴图，需要贴图的材质会失效")
        if target == "print" and abs(_num(obj, "ground_z")) > 1e-4:
            warnings.append(f"{name}: ground_z 不为 0，打印摆放需人工确认原点")

    return {
        "pass": not errors,
        "target": target,
        "checked": checked,
        "errors": errors,
        "warnings": warnings,
    }


def selfcheck():
    good = {
        "target": "game",
        "objects": [
            {"name": "Prop_Body", "tris": 1200, "scale": [1, 1, 1],
             "uv_maps": 1, "empty_material_slots": 0},
        ],
    }
    bad = {
        "target": "print",
        "objects": [
            {"name": "Bad_Mesh", "tris": 90000, "nonmanifold_edges": 3,
             "boundary_edges": 2, "degenerate_faces": 1, "duplicate_verts": 4,
             "max_influences": 6, "scale": [1, -1, 1], "uv_maps": 0,
             "empty_material_slots": 1, "floating": True,
             "overlaps": ["Bad_Mesh<->Other"], "data_maps_srgb": ["normal.png"]},
        ],
    }
    g, b = audit(good), audit(bad)
    checks = {
        "good_pass": g["pass"] is True,
        "bad_fails": b["pass"] is False,
        "catches_nonmanifold": any("非流形" in e for e in b["errors"]),
        "catches_boundary_print": any("开放边" in e for e in b["errors"]),
        "catches_negative_scale": any("变换未应用" in e for e in b["errors"]),
        "catches_srgb": any("sRGB" in e for e in b["errors"]),
        "catches_floating": any("浮动" in e for e in b["errors"]),
    }
    ok = all(checks.values())
    return {"selfcheck": "PASS" if ok else "FAIL", "checks": checks,
            "bad_errors": b["errors"]}, 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Blender 几何质检门禁（只读清单，不修改场景）")
    ap.add_argument("--manifest", help="场景清单 JSON 路径")
    ap.add_argument("--strict", action="store_true", help="存在 error 时退出码 1")
    ap.add_argument("--selfcheck", action="store_true", help="用内置好/坏样本验证门禁本身")
    args = ap.parse_args(argv)

    if args.selfcheck:
        report, code = selfcheck()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return code
    if not args.manifest:
        ap.error("需要 --manifest 或 --selfcheck")

    try:
        with open(args.manifest, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        print(json.dumps({"pass": False, "errors": [f"读取清单失败: {exc}"]},
                         ensure_ascii=False, indent=2))
        return 1

    report = audit(manifest)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if args.strict and not report["pass"] else 0


if __name__ == "__main__":
    sys.exit(main())
