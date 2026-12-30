# 红蜻蜓鞋类电商白底图批量套版技能（`red-dragonfly`）

本仓库包含最新优化后的 `red-dragonfly` 技能、**内置通版全套 5 款字体（`HarmonyOS Sans SC Regular/Light`、`HelveticaNeueLTPro-Md`、`SourceHanSansCN-Light`、`Poppins-Light`）**、一键安装脚本（自动适配 **Codex、DeepSeek Harness、Antigravity**）、参考图、模板切片及使用教程，公开可直接拉取部署。

## 同事零门槛安装（支持让 Codex / AI 自动执行）

### 方式 A：直接让 Codex 一键克隆安装（最简单）
直接把下面这句话发给 Codex：

> 请克隆 `https://github.com/invaders-2/red-dragonfly-skill`，然后运行仓库根目录的 `install.py`（会自动安装 `HarmonyOS Sans SC` 字体、从 Release `v1.0.0` 补拉 `通版.psd`、配置 Python 依赖、校验 Photoshop 连接并部署桌面模板与 `red-dragonfly` 技能）。

### 方式 B：手动下载完整一键包
1. 打开 **[Releases → v1.0.0](https://github.com/invaders-2/red-dragonfly-skill/releases/tag/v1.0.0)**，下载 **`red-dragonfly-colleague-pack-v1.0.zip`**（已内置最新技能、鸿蒙字体与无损瘦身版 `通版.psd`）。
2. 完整解压后运行 `RedDragonfly/install.py` 即可自动完成：
   - 自动安装 `fonts/` 下全部 5 款通版字体（`HarmonyOS Sans SC Regular/Light`、`HelveticaNeueLTPro-Md`、`SourceHanSansCN-Light`、`Poppins-Light`）（Windows 免管理员权限安装至用户字体目录；Mac 安装至 `~/Library/Fonts/`；若 Photoshop 正在运行请重启一次生效）；
   - 安装技能至 Codex（`~/.codex/skills/red-dragonfly`）、DeepSeek Harness（`~/.dsh/skills/red-dragonfly`）及 Antigravity（如已安装）。

### 前置环境要求
- Adobe Photoshop 桌面版（Windows / macOS）
- Python 3.10+

### 日常使用
把 `产品信息.xls` 和按款号分好的 `白底图` 放入桌面 `RED DRAGONFLY/白底详情套版`，重启 Codex / 工具后新建对话发送：
```text
/red-dragonfly 只预检产品表和素材，列出款号、主色、颜色数量及缺失项，暂不制作。
```

## 本版核心优化亮点

- **XMP 冗余元数据无损剥离**：`produce.jsx` 导出前自动清空 `photoshop:DocumentAncestors`，单张详情切片从 80+ MB 降至 **0.14~0.58 MB**，单款渲染提速约 4 倍；`通版.psd` 亦已无损瘦身（250 MB → 145 MB）。
- **跟高标尺校准与视觉比例尺预警**：区分常规显性外底接缝与包跟隐形坡跟有效跟高，`batch.py` 自动按鞋长比例尺预警过短标尺。
- **可选鞋宽/鞋长自动隐藏**：表格未填或按需去掉 `鞋宽`/`鞋长` 时，自动删除详情 02 对应图层组（含水平标尺线）。
- **单色款 10 角度无重复 & 竖构图自动居中**：支持单色款货号直作 SKU；主图第 6~10 槽位自动识别竖构图双鞋俯拍并统一居中于 `3-4 (720, 1005)` / `1-1 (720, 775)`。
- **修图与 200% 局部放大验收规范**：固化去立拍接地影、重建光源一致平拍软影、鞋带穿插遮挡边/夹缝灰底/镂空区净白、清除 Shotpad 浅灰脏框及边缘杂物、压暗黑鞋大底平拍反光，以及 `verify` `< 5 MB` 体积门禁。
