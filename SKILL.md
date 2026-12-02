---
name: blender-3d-creator
description: >-
  Blender 3D 资产创作与交付技能库：网格建模、几何节点程序化生成、角色运动状态核查、shell 桥执行，
  配套几何质检门禁、格式矩阵与 headless bpy 模板，覆盖建模到目标平台验收的整条链路。
  触发词："Blender"、"3D 建模"、"几何节点"、"角色动画核查"、"GLB/FBX/STL 导出"、"三维资产质检"。
agent_created: true
metadata:
  version: 1.0.0
  category: 3D创作
  difficulty: 进阶
  architecture: superpower
---

# Blender 3D 创作

> 把 AI 助手变成一名 Blender 资产搭档：先定目标平台和预算，再建模/程序化生成，最后用数值门禁与真实环境验收交付。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

## 何时使用

- 用 bpy 创建或修改网格：道具、硬表面物件、体块、布尔开孔、修改器栈
- 做散布/参数化资产：几何节点、实例化、命名属性、节点组版本化
- 核对角色姿态、骨骼轴向、重定向结果与接地状态
- 没有 MCP 后端时，通过 shell 桥或 headless bpy 读取与修改场景
- 导出前需要判断 GLB / FBX / STL / USD 的选择、轴向与纹理策略
- 需要可复现的几何质检报告，而不是"看起来没问题"

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 全流程骨架：需求→建模→质检→渲染→导出→平台验收 | [references/pipeline-playbook.md](references/pipeline-playbook.md) | 流水线 阶段 门禁 目标平台 预算 交付 命名规范 |
| 缺陷判定与格式矩阵：z-fighting 非流形 轴向 sRGB | [references/qa-and-export.md](references/qa-and-export.md) | QA 导出 GLB FBX STL USD 非流形 watertight 色彩空间 |
| 执行通道选型：MCP / headless bpy / shell bridge | [references/bpy-execution.md](references/bpy-execution.md) | bpy headless MCP 桥接 版本漂移 验证协议 |
| 网格建模落地：原语、修改器、布尔、拓扑 | [skills/blender-modeling/SKILL.md](skills/blender-modeling/SKILL.md) | 建模 mesh bevel boolean modifier 倒角 负缩放 |
| 程序化节点落地：散布、参数、实例与 Realize | [skills/procedural-geometry-nodes/SKILL.md](skills/procedural-geometry-nodes/SKILL.md) | geometry nodes field domain instance 散布 参数化 |
| 姿态核查落地：骨骼、轴向、关键帧、接地 | [skills/motion-state-inspection/SKILL.md](skills/motion-state-inspection/SKILL.md) | pose bone armature retarget 脚滑 朝向 骨骼 |
| 无 MCP 执行落地：stdin/stdout JSON 契约 | [skills/blender-shell-bridge/SKILL.md](skills/blender-shell-bridge/SKILL.md) | shell bridge bpy JSON 桥接 只读 小步 |
| 几何清单质检门禁 | [scripts/asset_qa_gate.py](scripts/asset_qa_gate.py) | asset_qa_gate manifest strict 质检 门禁 |
| 目标平台导出计划 | [scripts/export_plan.py](scripts/export_plan.py) | export_plan target format 轴向 格式矩阵 |

> 路由规则：先读 [pipeline-playbook.md](references/pipeline-playbook.md) 定阶段，方法论问题读 `references/`，
> 具体动作调 `skills/`，重复/确定性检查交给 `scripts/`。

## 内置脚本（确定性、可重复执行）

- `scripts/asset_qa_gate.py --manifest <json> [--strict]` — 读取场景清单，输出 `pass/errors/warnings`；`--strict` 有 error 退出 1。
- `scripts/export_plan.py --target web|game|print|vfx|dcc [--format ...] [--strict]` — 生成格式/轴向/材质/贴图策略计划，拒绝不兼容组合。
- 两只脚本都支持 `--selfcheck`，用内置好/坏样本验证门禁本身。

运行示例：

```bash
python3 scripts/asset_qa_gate.py --manifest assets/SCENE_MANIFEST.example.json --strict
python3 scripts/export_plan.py --target web --format glb
python3 scripts/export_plan.py --selfcheck
```

## 模板资源

- [assets/SCENE_MANIFEST.example.json](assets/SCENE_MANIFEST.example.json) — 场景清单样例，QA 门禁的输入契约。
- [assets/BLENDER_AUDIT_BPY.template.py](assets/BLENDER_AUDIT_BPY.template.py) — headless bpy 导出清单模板。
- [assets/EXPORT_CHECKLIST.md](assets/EXPORT_CHECKLIST.md) — 交付前勾选清单（几何/材质/导出/验收/留痕）。

## 核心原则（始终遵循）

1. **目标先行**：平台、面数、材质与动画预算未定，不开始建模。
2. **事实先于目视**：非流形、缩放、色彩空间、接地靠数值门禁；截图只做补充证据。
3. **两轮制**：第一轮只读导出场景事实，确认范围后才做有界编辑。
4. **非破坏性到交付前**：修改器先保留，导出策略写入计划后再应用。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜 bpy API 与 socket 名。
6. **明确边界**：本库出报告与可复现脚本，不替用户在未保存的 `.blend` 上做不可逆删除。

## 与其他技能协作

- 游戏内资产与 Three.js 场景 → `skills-repo/indie-game-developer`
- AI 生成图像/视频/音频素材 → `skills-repo/ai-media-generation`
- 视觉与 UI 审查 → `skills-repo/design-studio`、`skills-repo/visual-designer`
