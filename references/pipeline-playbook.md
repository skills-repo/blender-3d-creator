# Blender 资产生产流水线

> 这篇 playbook 解决"先做什么、什么时候算完成、下一步交给谁"，子技能只负责各自那一段动作。

## 六阶段骨架

```
需求澄清 → 建模/程序化生成 → 几何质检 → 渲染核对 → 导出打包 → 目标平台验收
   ↑             ↑                ↑           ↑           ↑             ↑
 定产物与预算   L3 建模/节点     QA 门禁     视觉证据    格式/轴向     真实环境打开
```

| 阶段 | 必须回答的问题 | 产物 | 门禁 |
|------|---------------|------|------|
| 需求澄清 | 去哪里用（Web/游戏/打印/VFX/DCC）？面数/材质/动画预算？ | 目标平台 + 预算表 | 平台未定不得开工 |
| 建模/生成 | 手工网格还是参数化系统？哪些部分保持非破坏性？ | `.blend` + 命名规范 | 对象命名可筛选 |
| 几何质检 | 法线、非流形、UV、缩放、接地、面数是否达标？ | QA JSON 报告 | `errors=0` |
| 渲染核对 | 材质、灯光、相机、色彩管理是否与参考一致？ | 多角度审阅图 | 目视 + 数值双确认 |
| 导出打包 | 格式、轴向、修改器、纹理 embedding 怎么设？ | 导出计划 + 产物 | [export_plan.py](../scripts/export_plan.py) 无 error |
| 平台验收 | 目标引擎/应用里是否可打开、朝向正确、材质不丢？ | 验收记录 | 真实环境打开一次 |

## 路由决策树

```
用户要什么？
├─ 建模/改网格 ─────────────→ [blender-modeling](../skills/blender-modeling/SKILL.md)
├─ 散布/参数化系统 ────────→ [procedural-geometry-nodes](../skills/procedural-geometry-nodes/SKILL.md)
├─ 姿态/重定向是否正确 ───→ [motion-state-inspection](../skills/motion-state-inspection/SKILL.md)
├─ 没有 MCP，要进 Blender ─→ [blender-shell-bridge](../skills/blender-shell-bridge/SKILL.md)
├─ 判断有没有问题 ─────────→ [qa-and-export.md](qa-and-export.md) + [asset_qa_gate.py](../scripts/asset_qa_gate.py)
└─ 怎么执行 bpy ───────────→ [bpy-execution.md](bpy-execution.md)
```

## 命名与可筛选性

后续 QA 与导出脚本都按名字筛选对象，命名先于建模定下来：

- `Prop_*` 实体道具；`CUT_*` 布尔切割体（隐藏但保留）；`GN_*` 几何节点系统。
- 变体带版本号：`GN_Scatter_Rocks_v02`，改参数不覆盖旧版。
- 一个对象只承担一个语义角色；不要把"角色网格 + 控制骨 + 代理体"混成同一个对象。

## 什么时候可以交付

1. QA 报告 `pass: true`，所有 warning 都被修复或显式接受并写明理由。
2. 导出计划在目标格式上无 error（[export_plan.py](../scripts/export_plan.py)）。
3. 至少一次真实目标环境打开验证：Web 用 glTF viewer，游戏用引擎导入，打印用切片软件。
4. 报告里写清：对象数 / 三角面数 / 贴图策略 / 已知限制。截图不能替代这些数字。

## 常见失败模式

- **跳过需求澄清直接建模**：做完才发现目标平台不支持该格式或面数超预算。
- **只用 viewport 判断**：视口看不出负缩放、非流形边、sRGB 误标记。
- **导出前才应用修改器**：发现布尔失败时已经覆盖原始场景，无法回退。
- **把 Agent 的 env 当生产环境**：本机 Blender 版本与目标平台不同，socket 名与导出器行为都可能漂移。
