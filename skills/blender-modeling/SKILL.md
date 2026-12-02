---
name: blender-modeling
description: 用 bpy 创建与修改网格：原语、修改器栈、布尔倒角、硬表面建模与拓扑整理
source:
  type: derived
  repo: skills-repo/blender-3d-creator
  path: skills/blender-modeling/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/RobLe3/cc-blender-skill/tree/a2634b588e80/plugin/skills/blender-modeling
metadata:
  category: 3D建模
  platform: Blender 4.x/5.x
  difficulty: 进阶
---

# Blender 网格建模

> 把"做个椅子/开个孔/加一排柱子"翻译成可复现的 bpy 操作序列，而不是一次性的手工点选。

## 何时使用

- 从零创建道具、硬表面物件、建筑体块或低模原型
- 对既有网格做挤出、倒角、布尔切割、阵列、镜像、实体化
- 整理拓扑：合并顶点、清理 N-gon、统一法线、应用变换
- 用修改器栈保持非破坏性，直到交付前才决定烘焙/应用

## 决策树

```
几何类型？
├─ 硬表面（器械/武器/家具）→ Cube 原语 + Bevel + Weighted Normal + SubSurf
├─ 有机形体（角色/植物）→ Ico Sphere / Voxel Remesh 做 block-out；雕刻笔触交给人工
├─ 重复结构（栏杆/阵列/地砖）→ Array（+ Curve 修改器沿路径）
├─ 开孔/切割 → Boolean(DIFFERENCE)，切割体单独隐藏，不应用于主网格
└─ 快速占位 → 多个 primitive_*_add 组合，先出体块再细化
```

## 常用配方（在 Blender 的 Python 环境执行）

```python
import bpy

# 1) 硬表面基础：立方体 + 倒角 + 权重法线
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
ob = bpy.context.object
ob.name = "Prop_Body"
bev = ob.modifiers.new("Bevel", "BEVEL")
bev.width = 0.06
bev.segments = 3
wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
wn.keep_sharp = True

# 2) 布尔开孔：切割体保留为隐藏引用
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.3, depth=3, location=(0, 0, 1))
cutter = bpy.context.object
cutter.name = "CUT_Hole_01"
bool_mod = ob.modifiers.new("Hole", "BOOLEAN")
bool_mod.operation = "DIFFERENCE"
bool_mod.object = cutter
cutter.hide_render = True
cutter.hide_viewport = True

# 3) 交付前统一应用变换（负缩放会翻转导出法线）
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
```

## 操作纪律

1. **保持非破坏性**：修改器先留着，只有导出目标要求时才应用（见 [qa-and-export.md](../../references/qa-and-export.md)）。
2. **命名即文档**：`Prop_Body` / `CUT_Hole_01` / `GN_Scatter_Rocks_v02` 这类前缀让后续 QA 与导出脚本能筛选对象。
3. **先量化再目视**：任何"看起来没问题"的网格都要过一遍 [asset_qa_gate.py](../../scripts/asset_qa_gate.py)。
4. **小步可撤销**：每个脚本只做一类改动，执行前确认当前对象与场景，避免批量覆盖用户手工成果。

## 常见坑

- 负缩放导致导出后面法线反向：应用 scale 后再导出。
- 布尔后留下细长 N-gon：倒角前先检查拓扑，必要时局部重拓扑。
- 细分过高：先低模验证轮廓，再提高 levels；导游戏剧把面数预算当硬约束。
- 不知道该保留修改器还是应用：Web/游戏/打印一般应用；DCC 往返可保留。

## 边界

- 程序化散布与参数化系统 → [procedural-geometry-nodes](../procedural-geometry-nodes/SKILL.md)。
- 材质、灯光、渲染参数 → [bpy-execution.md](../../references/bpy-execution.md) 与渲染章节。
- 角色骨骼/动作状态核对 → [motion-state-inspection](../motion-state-inspection/SKILL.md)。
