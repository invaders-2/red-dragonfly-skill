# red-dragonfly — 红蜻蜓鞋类电商白底图批量套版技能

用于红蜻蜓鞋类电商白底主图（3:4 竖版 / 1:1 方版各 10 张）、SKU 白底图（800×800）、11 张白底详情切片及 3 份可编辑 PSD 源文件的自动化套版、质量复核与交付。

## 核心能力与最新优化

- **自动剥离 XMP 冗余元数据（无损瘦身 + 4 倍提速）**：`produce.jsx` 在模板载入及 PSD/JPG 导出前自动清空 `photoshop:DocumentAncestors`，彻底解决单张切片 80+ MB 膨胀问题（切片稳定 0.14~0.58 MB），并由 `batch.py verify` 体积门禁强制拦截异常。
- **跟高标尺智能校准与比例尺预警**：区分常规显性外底接缝与包跟隐形坡跟有效跟高；`batch.py prep` 自动按鞋长比例尺估算并预警过短标尺。
- **可选鞋宽/鞋长自动隐藏**：表格未填或按需去掉 `鞋宽`/`鞋长` 时，自动移除详情 02 对应图层组（含文字与底部水平标尺线），保持画面简洁。
- **单色款 10 角度无重复 & 竖构图自动视觉居中**：支持单色款货号直作 SKU；`produce.jsx` 自动识别主图第 6~10 槽位中的竖构图双鞋俯拍，统一居中于 `3-4 (720, 1005)` / `1-1 (720, 775)`。
- **专业修图与 200% 局部放大验收规范**：固化去立拍接地影、重建光源一致的平拍软影、双鞋拆单穿插遮挡边/夹缝灰底/镂空区净白、去除 Shotpad 浅灰脏框及边缘杂物、压暗黑鞋大底平拍强反光等标准。

## 目录结构

```text
red-dragonfly/
├── SKILL.md                  # 技能主说明与执行/验收流程
├── README.md                 # 仓库说明
├── .gitignore
├── references/
│   └── 制作规范.md            # 选片、合成、跟高、详情与交付验收规范
├── scripts/
│   ├── batch.py              # 表格解析、扫描、渲染入口与结构/体积校验
│   ├── produce.jsx           # Photoshop ExtendScript 自动排版与导出脚本
│   ├── windows_ps.py         # Windows Photoshop COM 桥接
│   └── xlrd-2.0.2-py2.py3-none-any.whl
└── assets/
    ├── logo.png              # 红蜻蜓品牌标识
    ├── tm女.jpg              # 女鞋主图排版参考
    └── tm男.jpg              # 男鞋主图排版参考
```

## 环境要求

- Adobe Photoshop 桌面版（Windows 通过 `pywin32` COM，macOS 通过 `osascript`）
- 已安装通版字体：`HarmonyOS Sans SC`（常规 & Light）
- Python 3.10+，依赖：`Pillow>=10.1`、`numpy`、`opencv-python`（Windows 另需 `pywin32`；内置 `xlrd`）

## 安装到技能目录

将本仓库内容（`SKILL.md`、`references/`、`scripts/`、`assets/`）复制到本地技能目录即可：

- Antigravity / Gemini：`~/.gemini/config/skills/red-dragonfly/`
- DeepSeek Harness：`~/.dsh/skills/red-dragonfly/`
