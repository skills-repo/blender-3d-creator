#!/usr/bin/env python3
"""导出计划生成器：按目标平台输出确定性的格式与参数计划。

用法:
    python3 scripts/export_plan.py --target web --format glb
    python3 scripts/export_plan.py --target print --format glb --strict   # 拒绝
    python3 scripts/export_plan.py --selfcheck
"""

import argparse
import json
import sys

TARGETS = {
    "web": {"default": "glb", "allowed": ("gltf", "glb")},
    "game": {"default": "fbx", "allowed": ("fbx", "glb", "obj")},
    "print": {"default": "stl", "allowed": ("stl",)},
    "vfx": {"default": "usd", "allowed": ("usd", "fbx")},
    "dcc": {"default": "fbx", "allowed": ("fbx", "obj")},
}

FORMAT_SETTINGS = {
    "glb": {"axis": "Y-up", "apply_modifiers": True, "materials": "export",
            "textures": "embed", "animation": "export if present"},
    "gltf": {"axis": "Y-up", "apply_modifiers": True, "materials": "export",
             "textures": "external", "animation": "export if present"},
    "fbx": {"axis": "-Z forward / Y-up", "apply_modifiers": True,
            "materials": "export", "textures": "relative paths",
            "tangents": "calculate", "animation": "export if present"},
    "obj": {"axis": "-Z forward / Y-up", "apply_modifiers": True,
            "materials": "mtl sidecar", "textures": "relative paths",
            "animation": "unsupported"},
    "stl": {"axis": "Z-up", "apply_modifiers": True, "materials": "unsupported",
            "textures": "unsupported", "animation": "unsupported",
            "unit": "mm", "require_watertight": True},
    "usd": {"axis": "Y-up", "apply_modifiers": "as authored",
            "materials": "export", "textures": "relative paths",
            "animation": "time samples"},
}

COMMON_CHECKS = (
    "QA 报告 pass=true（scripts/asset_qa_gate.py）",
    "名称筛选范围已确认，未误选隐藏的 CUT_/GN_ 辅助对象",
    "目标环境实际打开一次并核对朝向与材质",
)


def build_plan(target, fmt):
    errors = []
    if target not in TARGETS:
        errors.append(f"未知 target: {target}（可选 {', '.join(TARGETS)}）")
        return {"pass": False, "errors": errors, "warnings": []}
    chosen = fmt or TARGETS[target]["default"]
    if chosen not in FORMAT_SETTINGS:
        errors.append(f"未知 format: {chosen}")
        return {"pass": False, "errors": errors, "warnings": []}
    if chosen not in TARGETS[target]["allowed"]:
        errors.append(
            f"目标 {target} 不接受 {chosen}；可选 {', '.join(TARGETS[target]['allowed'])}"
        )

    warnings = []
    if target == "print" and chosen == "stl":
        warnings.append("STL 不含材质与单位元数据，切片软件需手工确认单位")
    if target == "game" and chosen == "obj":
        warnings.append("OBJ 不携带骨骼动画；有动画请改用 FBX")
    if target == "vfx" and chosen == "fbx":
        warnings.append("USD 首选；FBX 仅在目标管线不支持 USD 时使用")

    settings = dict(FORMAT_SETTINGS[chosen])
    if fmt is None:
        settings["selected_by"] = f"target default ({target})"
    else:
        settings["selected_by"] = "user"

    return {
        "pass": not errors,
        "target": target,
        "format": chosen,
        "settings": settings,
        "checklist": list(COMMON_CHECKS),
        "errors": errors,
        "warnings": warnings,
    }


def selfcheck():
    checks = {
        "web_default_glb": build_plan("web", None)["format"] == "glb",
        "game_default_fbx": build_plan("game", None)["format"] == "fbx",
        "print_rejects_glb": build_plan("print", "glb")["pass"] is False,
        "web_rejects_stl": build_plan("web", "stl")["pass"] is False,
        "valid_plan_passes": build_plan("game", "fbx")["pass"] is True,
        "unknown_target_fails": build_plan("nope", None)["pass"] is False,
    }
    ok = all(checks.values())
    return {"selfcheck": "PASS" if ok else "FAIL", "checks": checks}, 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="按目标平台生成 Blender 导出计划")
    ap.add_argument("--target", choices=tuple(TARGETS), help="目标平台")
    ap.add_argument("--format", help="导出格式；省略则用目标默认值")
    ap.add_argument("--strict", action="store_true", help="计划不合法时退出码 1")
    ap.add_argument("--selfcheck", action="store_true", help="用内置样本验证映射规则")
    args = ap.parse_args(argv)

    if args.selfcheck:
        report, code = selfcheck()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return code
    if not args.target:
        ap.error("需要 --target 或 --selfcheck")

    report = build_plan(args.target, args.format)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if args.strict and not report["pass"] else 0


if __name__ == "__main__":
    sys.exit(main())
