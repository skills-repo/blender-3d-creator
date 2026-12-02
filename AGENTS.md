# Blender 3D 创作 — Agent 使用指引

> 本仓库是 skills-repo 组织下的 Blender 3D 资产创作技能库。Agent 在处理建模、几何节点、动画核查、bpy 执行、质检与导出任务时加载本文件。

## 加载顺序

1. 先读 [SKILL.md](SKILL.md) 的路由表，确定本次任务属于哪一层。
2. 方法论与跨域决策读 `references/`；具体落地动作才读 `skills/<name>/SKILL.md`。
3. 重复/确定性任务调用 `scripts/`，不要每次重写一次性脚本。
4. 需要模板时读 `assets/`，不要凭记忆拼清单与导出参数。

## 目录约定

| 路径 | 职责 |
|------|------|
| [SKILL.md](SKILL.md) | L1 路由层，只做索引，不写具体命令细节 |
| [references/pipeline-playbook.md](references/pipeline-playbook.md) | 六阶段流水线与交付门禁 |
| [references/qa-and-export.md](references/qa-and-export.md) | 缺陷修复表、格式矩阵、导出清单 |
| [references/bpy-execution.md](references/bpy-execution.md) | 三通道选型、headless 调用、版本漂移防御 |
| [skills/blender-modeling/SKILL.md](skills/blender-modeling/SKILL.md) | 网格建模落地 |
| [skills/procedural-geometry-nodes/SKILL.md](skills/procedural-geometry-nodes/SKILL.md) | 几何节点落地 |
| [skills/motion-state-inspection/SKILL.md](skills/motion-state-inspection/SKILL.md) | 姿态与骨架事实核查 |
| [skills/blender-shell-bridge/SKILL.md](skills/blender-shell-bridge/SKILL.md) | 无 MCP 的 shell 桥执行 |
| [scripts/asset_qa_gate.py](scripts/asset_qa_gate.py) | 几何清单质检门禁 |
| [scripts/export_plan.py](scripts/export_plan.py) | 导出计划生成与兼容性校验 |
| [assets/](assets/) | 场景清单样例、headless bpy 模板、交付清单 |

## 硬规则

1. **两轮制**：先只读导出场景事实，用户确认范围后再做有界编辑。
2. **先量化再目视**：质检靠 `asset_qa_gate.py` 的结构化报告，截图只能补充。
3. **不硬猜 API**：bpy socket 名、导出器参数在版本间会漂移，执行前查询实际名称。
4. **不覆盖用户未保存的场景**：删除对象、清空场景、应用修改器前必须确认。
5. **不擅自安装桥接器/插件**：说明依赖，等用户批准。
6. **不写私有信息**：本机用户名、绝对路径、凭证不得进入产物或报告。
7. **不跨库抢活**：游戏内资产交 `indie-game-developer`，AI 生成媒体交 `ai-media-generation`。

## 验收命令

```bash
python3 scripts/asset_qa_gate.py --selfcheck
python3 scripts/export_plan.py --selfcheck
python3 scripts/asset_qa_gate.py --manifest assets/SCENE_MANIFEST.example.json --strict
```

所有命令退出码应为 0；`--strict` 返回 1 表示存在 error，必须先修复再交付。
