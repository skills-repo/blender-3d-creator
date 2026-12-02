# 导出交付检查清单

复制此清单到交付记录，逐项勾选；不通过项必须写清原因与责任人。

## 1. 几何

- [ ] `python3 scripts/asset_qa_gate.py --manifest <manifest.json> --strict` 退出码 0
- [ ] `errors=0`；每条 warning 已修复或写明接受理由
- [ ] 非流形边 / 退化面 / 重复顶点 / 空材质槽均为 0
- [ ] 变换已应用（scale=1，无负缩放）
- [ ] 打印目标：边界边为 0（watertight）；切片软件已实测

## 2. 材质与贴图

- [ ] 基础色 / 自发光为 sRGB；法线 / 粗糙度 / 金属 / AO 为 Non-Color
- [ ] 贴图路径可用，或已内嵌 / 打包
- [ ] 无空材质槽、无索引越界、无未使用槽

## 3. 导出计划

- [ ] `python3 scripts/export_plan.py --target <目标> [--format <格式>]` 无 error
- [ ] 格式与轴向符合目标平台（Web=GLB/Y-up；游戏=FBX/-Z forward Y-up；打印=STL/Z-up）
- [ ] 修改器应用策略已写明（应用 or 保留及原因）
- [ ] 动画 / 骨骼 / 单位 / Tangent 按目标设置

## 4. 平台验收

- [ ] 在真实目标环境打开一次（glTF viewer / 引擎 / 切片软件）
- [ ] 朝向、材质、比例、动画与源场景一致
- [ ] 交付记录含：对象数、三角面数、贴图策略、已知限制

## 5. 留痕

- [ ] QA JSON 与导出计划 JSON 随产物归档
- [ ] 使用到的上游技能与版本已在 README / decision 中注明
