---
name: motion-state-inspection
description: 用结构化骨骼与变换数据核对角色姿态、重定向与接地，不只靠截图判断
source:
  type: derived
  repo: skills-repo/blender-3d-creator
  path: skills/motion-state-inspection/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/affaan-m/ecc/tree/4adeee6732a1/skills/blender-motion-state-inspection
metadata:
  category: 动画核查
  platform: Blender 4.x/5.x
  difficulty: 专家
---

# 角色运动状态核查

> 截图只能证明"看起来对"。判断扭曲、镜像、脚滑、朝向错误，必须先取骨骼与变换的结构化事实。

## 何时使用

- 角色在动画里出现扭曲、压扁、左右镜像、脚底滑动
- 导入的 avatar / armature / 重定向动作是否符合预期姿态
- 需要判断对象到底是角色、道具、代理网格、控制骨架还是坏导入
- 渲染证据与骨骼事实相互矛盾，需要给出可复核的结论

## 核查流程

1. **清点场景**：列出 mesh / armature / empty / camera / light、修改器、父子关系、隐藏对象；把角色网格与辅助几何分开。
2. **读骨架**：记录 armature 名、pose bones、head/tail/roll、父子链、约束、rest-pose 轴向；映射 hips/spine/head/hands/feet 等语义骨。
3. **定轴向**：前进/上/侧向由骨盆、脊柱、肩、髋、头、脚共同决定，不靠单一网格法线。
4. **采样关键帧**：选最可能暴露问题的帧（接地帧、转向帧、重定向首帧），逐帧看接触点与朝向向量。
5. **出报告**：分「已确认事实 / 可能原因 / 需要修复项」三段，附对象名与帧号，便于他人复核。

## 取数示例（在 Blender Python 环境）

```python
import bpy

for arm in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
    print("ARMATURE", arm.name, "scale", tuple(round(v, 4) for v in arm.scale))
    for pb in arm.pose.bones:
        w = arm.matrix_world @ pb.matrix
        loc = w.translation
        print(pb.name, "loc", tuple(round(v, 4) for v in loc),
              "parent", pb.parent.name if pb.parent else "-",
              "constraints", [c.type for c in pb.constraints])
```

- 需要落盘给其他脚本比对时，用 [BLENDER_AUDIT_BPY.template.py](../../assets/BLENDER_AUDIT_BPY.template.py) 的导出思路输出 JSON。
- 面数/法线/接地等几何侧问题交给 [asset_qa_gate.py](../../scripts/asset_qa_gate.py)，本技能只负责姿态与骨架事实。

## 判断纪律

- **事实先于解释**：先给"第 12 帧左脚骨高于地面 0.08m"，再给"可能是重定向时 hip 高度没对齐"。
- **先排代理几何**：隐藏的 proxy / control rig 不能当成角色本体参与判断。
- **不改用户源文件**：默认只读导出数据；需要修补时先复制场景或明确征得同意。
- **报告要可复核**：写清对象名、骨骼名、帧号与采样方法。

## 边界

- 骨骼权重与蒙皮修复属于建模/绑定交付，不在本技能范围内出最终修复。
- 几何本身是否watertight → [qa-and-export.md](../../references/qa-and-export.md)。
