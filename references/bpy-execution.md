# bpy 执行通道与验证协议

> 同一个配方在 MCP、headless bpy、shell bridge 三种通道下写法不同。先选通道，再写脚本。

## 三通道选型

| 通道 | 适用场景 | 优点 | 限制 |
|------|---------|------|------|
| Blender MCP | 交互式场景编辑、需要看视口反馈 | 工具调用直接、可截图审阅 | 依赖 MCP 服务与工具名映射 |
| Headless bpy | 批处理、导出、CI、可复现检查 | 无需 GUI、脚本可版本化 | 看不到视口；GPU/EEVEE 可能仍依赖显卡 |
| Shell bridge | 无 MCP、但要读当前打开场景 | 契约轻、输入输出都是 JSON | 需本地安装桥接器；小步执行才安全 |

选择规则：**能脚本化就 headless；要目视反馈才 MCP；只有当前桌面会话才有目标场景时才用 shell bridge。**

## Headless 调用形态

```bash
# 在 Blender 自己的 Python 解释器里执行，-- 之后的参数传给脚本
blender -b /path/to/scene.blend --python assets/BLENDER_AUDIT_BPY.template.py -- --out /tmp/manifest.json

# 渲染单帧
blender -b scene.blend --python-expr \
  "import bpy; s=bpy.context.scene; s.render.engine='CYCLES'; s.render.filepath='/tmp/frame.png'; bpy.ops.render.render(write_still=True)"
```

- 脚本顶层**不要**无条件 `import bpy`，否则 `--help` 在普通 Python 下就失败；把 bpy 依赖放进函数体内。
- `--` 之后的参数用 `sys.argv[sys.argv.index('--')+1:]` 解析。
- 输出结构化 JSON 到 stdout 或文件，便于 downstream 的 [asset_qa_gate.py](../scripts/asset_qa_gate.py) 直接消费。

## 版本漂移防御

1. socket 名、节点类型 ID、导出器参数名会在 4.x/5.x 之间变化：执行前查询实际名称，不把记忆当事实。
2. 同一任务全程锁定一个 Blender 通道/版本；不要中途在 MCP 和 headless 之间切换后端。
3. 脚本失败时先打印 `bpy.app.version_string` 与对象名，再报告错误；否则无法复现。
4. 导出器 API 变更时以目标环境实测为准，不要照抄旧教程。

## 验证协议（每个脚本都要过）

- `--help` 在**普通 python3** 下退出码 0（W7）。
- 至少两个样本：`bad` 注入已知缺陷，断言逐条命中；`good` 断言零误报。
- `--strict` 有 error 时退出码 1，可直接用于 CI 门禁。
- 输出 JSON 中包含 `checked` / `errors` / `warnings`，便于机器判定。

## 安全边界

- 只读第一：先导出场景事实，再决定是否编辑；不覆盖用户未保存的 `.blend`。
- 批量操作前先对单个对象验证；确认命名筛选范围后再扩大。
- 不把本机路径、账号、凭证写进技能产物或报告；示例路径一律用占位符。
- 需要安装桥接器/插件时，先说明依赖并等用户批准。
