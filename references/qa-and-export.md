# 几何质检与导出决策

> "能渲染"不等于"能交付"。这篇给出可量化的 QA 项、格式矩阵与导出前检查清单。

## 为什么必须双通道验收

1. **数值通道**：用 [asset_qa_gate.py](../scripts/asset_qa_gate.py) 跑清单，检查非流形、退化面、重复顶点、未应用缩放、UV/材质槽、接地、重叠。
2. **目视通道**：多角度 + wireframe 看一遍。数值通过但视觉断裂（浮动零件、错误朝向）依旧是缺陷。

任何一条不通过都不能宣布完成；warning 可以接受，但必须把理由写进报告。

## 缺陷 → 修复速查

| 现象 | 根因 | 处理 |
|------|------|------|
| `nonmanifold_edges` | 一条边挂了 >2 个面或孤立边 | 删除多余面 / `delete_loose` |
| `boundary_edges` | 开放孔洞 | 打印目标必须补洞；游戏目标视情况接受 |
| `degenerate_faces` | 面积近零的塌陷面 | `dissolve_degenerate` |
| `duplicate_verts` | 未焊接的缝 | Merge by Distance，随后复查 UV 缝 |
| `scale != 1` | 变换未应用 / 负缩放 | `transform_apply(rotation=True, scale=True)` |
| 贴图发灰/发暗 | 法线/粗糙度贴图被当 sRGB | 设为 Non-Color / `is_data = True` |
| 两个面闪烁 | 重叠共面（z-fighting） | 删除隐藏面或沿法线错开 ≥2–5mm |
| 模型悬空 | 原点不在底部或 `ground_z != 0` | 原点移到底部并归零 z |
| 法线内翻 | 闭合岛法线朝内 | `normals_make_consistent(inside=False)` |

## 导出格式矩阵

| 目标 | 首选格式 | 关键设置 | 必查项 |
|------|---------|---------|--------|
| Web / Three.js / AR | glTF / GLB | 应用修改器、材质导出、纹理内嵌、Y-up | 动画、扩展支持、贴图体积 |
| 游戏引擎（Unity/Unreal/Godot） | FBX（静态可 OBJ/glTF） | 轴向转换、Tangent、骨骼/动画、单位 | 碰撞体、LOD、面数预算 |
| 3D 打印 | STL | 必须 watertight、单位 mm、实体面 | 壁厚、开放边、支撑假设 |
| VFX（Maya/Houdini/Nuke） | USD | 层级/变体、材质绑定 | 单位、时间码、引用路径 |
| DCC 往返 | FBX | 保留层级与修改器意图 | 法线/UV 是否二次丢失 |

未知目标时默认 **GLB**：开放标准、现代引擎普遍支持。用 [export_plan.py](../scripts/export_plan.py) 生成具体参数，不要凭记忆拼导出选项。

## 导出前检查清单

- [ ] QA 报告 `pass: true`，warning 有书面接受理由
- [ ] 修改器：需要应用的已应用，需要保留的已在报告中说明
- [ ] 轴向与单位按目标平台设定，并在目标环境打开验证
- [ ] 纹理：颜色空间正确、路径已打包或内嵌、无丢失文件
- [ ] 材质槽：无空槽、无未使用槽；索引未越界
- [ ] 命名：对象/节点组与 [pipeline-playbook.md](pipeline-playbook.md) 的规范一致
- [ ] 产物记录：面数、贴图策略、已知限制写进交付说明

完整展开模板见 [EXPORT_CHECKLIST.md](../assets/EXPORT_CHECKLIST.md)，示例场景清单见 [SCENE_MANIFEST.example.json](../assets/SCENE_MANIFEST.example.json)。
