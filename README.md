# blender-3d-creator

> Blender 3D 资产创作与交付技能库（superpower Level A）。覆盖建模、几何节点、动画核查、执行通道、几何质检与导出验收。

内容改编自四个 MIT 许可的社区技能源，保留上游归属声明；编排、中文 playbook、门禁脚本与模板为本仓库新增。

## 覆盖能力

- **网格建模**：原语、修改器栈、布尔开孔、倒角与权重法线、变换应用
- **程序化资产**：几何节点 field/domain、实例化与 Realize、命名属性、节点组版本化
- **动画核查**：骨架/轴向/接地结构化取数，重定向结果的事实判定
- **执行通道**：MCP、headless bpy、shell bridge 三种路线选择与验证协议
- **确定性门禁**：几何清单质检、目标平台导出计划、可复现的 headless 模板

## 安装

```bash
# 整库安装（推荐）—— 拿到路由层 + 全部 references/scripts/assets
npx skills add skills-repo/blender-3d-creator -g -y

# 单技能安装 —— 子路径 URL（实测可用；根技能遮蔽下 @ 语法不可用）
npx skills add "https://github.com/skills-repo/blender-3d-creator/tree/main/skills/blender-modeling" -g -y
npx skills add "https://github.com/skills-repo/blender-3d-creator/tree/main/skills/procedural-geometry-nodes" -g -y
npx skills add "https://github.com/skills-repo/blender-3d-creator/tree/main/skills/motion-state-inspection" -g -y
npx skills add "https://github.com/skills-repo/blender-3d-creator/tree/main/skills/blender-shell-bridge" -g -y
```

## 子技能清单

| 技能 | 职责 | 来源 |
|------|------|------|
| [blender-modeling](skills/blender-modeling/SKILL.md) | 网格建模、修改器栈与拓扑整理 | derived · RobLe3/cc-blender-skill（5.5K installs） |
| [procedural-geometry-nodes](skills/procedural-geometry-nodes/SKILL.md) | 几何节点散布、参数化与实例化决策 | derived · el4cteo/blender-skills（1.3K installs） |
| [motion-state-inspection](skills/motion-state-inspection/SKILL.md) | 骨骼/轴向/接地的事实核查 | derived · affaan-m/ecc（9.8K installs） |
| [blender-shell-bridge](skills/blender-shell-bridge/SKILL.md) | 无 MCP 时的 shell→bpy 执行契约 | derived · SFKislev/flue（3.0K installs） |

## 目录结构

```
blender-3d-creator/
├── SKILL.md              # L1 路由层（能力索引 + 脚本清单）
├── references/           # L2 深层 playbook（3 篇）
├── skills/               # L3 细粒度子技能（4 个）
├── scripts/              # L4 确定性脚本（2 个）
├── assets/               # L5 模板资源（3 项）
├── AGENTS.md
├── LICENSE
└── README.md
```

## 确定性脚本

```bash
# 几何清单质检（只读，不修改 .blend）
python3 scripts/asset_qa_gate.py --manifest assets/SCENE_MANIFEST.example.json --strict

# 目标平台导出计划
python3 scripts/export_plan.py --target web --format glb
python3 scripts/export_plan.py --target print --format glb --strict   # 预期拒绝

# 门禁自证（好/坏样本，应为 PASS）
python3 scripts/asset_qa_gate.py --selfcheck
python3 scripts/export_plan.py --selfcheck
```

## 安全边界

- 本技能不保管、不回显任何凭证；桥接器安装必须先取得当前会话明确批准。
- 示例路径一律为占位符，不写入本机用户名或私有目录。
- 删除对象、清空场景、覆盖源 `.blend` 必须先确认；默认两轮制，第一轮只读。
- 不面向风控对抗、反检测或绕过平台审核的场景。

## 来源与归属

| 子技能 | 上游仓库 | 上游路径 | 固定提交 | 许可 |
|--------|---------|---------|---------|------|
| blender-modeling | [RobLe3/cc-blender-skill](https://github.com/RobLe3/cc-blender-skill) | `plugin/skills/blender-modeling` | `a2634b588e80` | MIT |
| procedural-geometry-nodes | [el4cteo/blender-skills](https://github.com/el4cteo/blender-skills) | `skills/blender-geometry-nodes` | `e21818b3bc3a` | MIT |
| motion-state-inspection | [affaan-m/ecc](https://github.com/affaan-m/ecc) | `skills/blender-motion-state-inspection` | `4adeee6732a1` | MIT |
| blender-shell-bridge | [SFKislev/flue](https://github.com/SFKislev/flue) | `skills/blender` | `840bb1a3faad` | MIT |

上游路径于 2026-12-03 用 `git/trees/HEAD?recursive=1` 实测；各子技能 `source.url` 指向固定提交。
改编内容：全文中文化、补充决策树/检查清单/边界声明、新增 2 个确定性脚本与 3 个模板。
上游许可归原作者所有；本仓库新增编排与脚本部分遵循 MIT（见 [LICENSE](LICENSE)）。
