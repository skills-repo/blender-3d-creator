---
name: blender-shell-bridge
description: 通过 shell 桥把受限 bpy 脚本送进 Blender 并读回结构化 JSON，不依赖 MCP
source:
  type: derived
  repo: skills-repo/blender-3d-creator
  path: skills/blender-shell-bridge/SKILL.md
  version: 1.0.0
  updated: 2026-12-03
  url: https://github.com/SFKislev/flue/tree/840bb1a3faad/skills/blender
metadata:
  category: 执行通道
  platform: Blender + shell bridge
  difficulty: 进阶
---

# Blender Shell 桥接执行

> 当 Agent 没有图形界面、也不想引入 MCP 服务时，用一条 stdin/stdout 契约把小段 bpy 脚本送进 Blender。

## 何时使用

- 需要读取当前打开场景的对象、集合、网格、材质与选择状态
- 需要在真实 Blender 运行时里执行**有界**的小脚本并拿回 JSON
- 环境中 MCP 后端不可用，但命令行可以调用本地桥接器
- 批量 headless 任务需要先验证脚本能否在 bpy 中跑通

## 契约

```
agent shell → bridge 脚本 → bpy → 结构化 JSON → agent
```

1. **先读桥接器文档**：弄清它要求的输入格式、输出字段与错误语义，不凭记忆拼命令。
2. **先读后写**：第一轮只读场景状态；确认对象名与范围后再做有界编辑。
3. **小步提交**：每次只改一类属性，返回 JSON 后立刻核对；不要一次跑大脚本改完整场景。
4. **失败即停**：桥接器不可用或返回异常时报告环境，不私自安装软件。

## 示例（概念形态，具体入口以桥接器文档为准）

```bash
# 只读：列出网格对象
printf 'import bpy\nprint([o.name for o in bpy.data.objects if o.type=="MESH"])\n' \
  | <bridge-entrypoint> --app blender --json

# 有界写入：把选中对象改名（先确认选择集）
printf 'import bpy\no=bpy.context.active_object\nprint({"before":o.name})\no.name="Prop_Verified"\nprint({"after":o.name})\n' \
  | <bridge-entrypoint> --app blender --json
```

## 安全边界

- **不擅自安装**：`pip install flue && flue setup` 一类安装动作必须得到当前会话明确批准。
- **不回显敏感路径**：示例中的机器用户名、绝对路径不得写入产物；报告用占位符。
- **不绕过用户确认**：删除对象、清空场景、覆盖源文件必须先确认。
- **不承诺跨平台**：不同桥接器对 macOS/Windows/Linux 支持不一，先探测再决定。

## 与其他技能的配合

- 执行策略与 headless 模式选择 → [bpy-execution.md](../../references/bpy-execution.md)。
- 脚本产出后做几何质检 → [asset_qa_gate.py](../../scripts/asset_qa_gate.py)。
- 姿态与骨骼事实 → [motion-state-inspection](../motion-state-inspection/SKILL.md)。
