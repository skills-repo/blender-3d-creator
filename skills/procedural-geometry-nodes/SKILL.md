---
name: procedural-geometry-nodes
description: 用几何节点做散布、参数化资产与可复用节点组，控制实例化和烘焙边界
source:
  type: derived
  repo: skills-repo/blender-3d-creator
  path: skills/procedural-geometry-nodes/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/el4cteo/blender-skills/tree/e21818b3bc3a/skills/blender-geometry-nodes
metadata:
  category: 程序化建模
  platform: Blender 4.x/5.x
  difficulty: 专家
---

# 几何节点与程序化资产

> 把一次性建模变成可调参数的系统：密度、种子、尺寸范围、变体规则都能交给节点组复用。

## 何时使用

- 岩石/植被/碎片的散布系统，需要按面域与遮罩控制密度
- 参数化建筑、道路、管道、线缆等重复结构
- 需要非破坏性迭代，且同一系统要挂到多个对象上
- 需要在导出前决定"保持实例"还是"实体化实例"

## 核心概念（先搞对，否则节点永远连不通）

- **Geometry 是圆口 socket，Field 是菱形 socket**：Field 在消费它的节点域上逐元素求值。
- **域（Domain）**：Point / Edge / Face / Face Corner / Spline / Instance / Layer。`Capture Attribute` 在拓扑变化前冻结字段，`Evaluate on Domain` 负责跨域转换。
- **属性（Attribute）**：内置 `position` / `normal` / `sharp_face` / `material_index`；命名属性通过 `Store Named Attribute` 落盘，可传给着色器与 glTF 导出。
- **Instances 便宜，Realize 昂贵**：能保持实例就别实体化；只有要逐实例编辑或导出单网格时才 Realize，且越晚越好。
- **组接口即修改器输入**：只暴露有意义的参数（密度、种子、缩放范围、材质），并设置 min/max。

## 工作流

```
数据流草图 → 查询节点 socket 名 → 构建节点组 → 测变体 → 实例/实体化决策 → 导出交接
```

1. 先画数据流：源几何 → 选择/遮罩 → 生成/实例化 → 随机化 → 合并/设置材质 → Group Output。
2. 对每个要用的节点类型先查实际 socket 名——Blender 4.x/5.x 之间会变，不要凭记忆写死。
3. 只暴露 3–6 个可调输入；用 `GN_[System]_[Descriptor]_vNN` 命名节点组并写版本说明。
4. 跑一次变体测试：改 seed / density 看是否出现空洞、重叠、实例数爆炸。
5. 交给导出前先过 [qa-and-export.md](../../references/qa-and-export.md)：实体化后的面数、法线、UV 才是真正会进产物的东西。

## Zone 速查

| 需求 | 节点 | 注意 |
|------|------|------|
| 逐帧状态（生长/粒子） | Simulation Input/Output | 需配对并考虑 bake |
| 迭代 N 次（L 系统/松弛） | Repeat Input/Output | 注意 `repeat_items` 配置 |
| 每个元素跑子图 | For Each Element Input/Output | 适合地块/岛屿逐项处理 |
| 高阶结构化数据 | Closure / Bundle（5.0+） | 版本门槛高，先确认目标 Blender |
| 平滑布尔/体素效果 | SDF Grid 系列 | 与 Mesh Boolean 两条路线，不要混用 |

## 常见坑

- socket 名漂移：同一脚本换 Blender 版本就失效；执行前用节点描述能力核对。
- 实例数爆炸改到几百万：先在小密度下验证，再放大；给密度设置上限。
- 把属性留在 Field 阶段就导出：导出器看不到未 Store 的命名属性。
- 把几何节点当成"免费的性能"：实例在渲染时仍需变形/求值，视口流畅不等于导出可用。

## 边界

- 手工网格编辑与修改器栈 → [blender-modeling](../blender-modeling/SKILL.md)。
- 执行通道（MCP / headless bpy / shell bridge）→ [bpy-execution.md](../../references/bpy-execution.md)。
