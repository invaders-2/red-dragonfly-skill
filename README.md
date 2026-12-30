# 红蜻蜓鞋类电商白底图批量套版技能（`red-dragonfly`）

本仓库包含最新优化后的 `red-dragonfly` 技能、一键安装脚本、参考图、模板切片及使用教程，供授权同事直接下载部署使用。

## 同事一键下载与安装（推荐）

由于模板文件 `通版.psd` 瘦身后仍为 145.6 MB（超出 Git 普通文件 100 MB 限制），已将**完整一键包（含瘦身版 `通版.psd` + 最新技能 + 全部参考图与教程）**打包上传至本仓库的 **[Release v1.0.0](https://github.com/invaders-2/red-dragonfly-skill/releases/tag/v1.0.0)**：

1. 打开 **[Releases → v1.0.0](https://github.com/invaders-2/red-dragonfly-skill/releases/tag/v1.0.0)**，下载 **`red-dragonfly-colleague-pack-v1.0.zip`**。
2. 完整解压到本地目录，确保已安装 **Adobe Photoshop 桌面版**、**Python 3.10+** 及通版字体 **`HarmonyOS Sans SC`（常规 & Light）**。
3. 运行目录内的 `RedDragonfly/install.py`（参考包内 Windows / Mac 安装教程 PDF）：
   - 自动创建 Python 虚拟环境并安装依赖；
   - 自动校验 Photoshop 连接；
   - 自动部署桌面 `RED DRAGONFLY/白底详情套版` 模板与参考图（不覆盖已有文件）；
   - 自动安装最新 `red-dragonfly` 技能到 `~/.dsh/skills/red-dragonfly`（及 `~/.gemini/config/skills/red-dragonfly`）。
4. 将新拍的白底图按款号放入桌面 `RED DRAGONFLY/白底详情套版/白底图/`，更新 `产品信息.xls`，在对话中发送：
   ```text
   /red-dragonfly 只预检产品表和素材，列出款号、主色、颜色数量及缺失项，暂不制作。
   ```

> 若通过 `git clone` 拉取本仓库，只需从 [Release v1.0.0](https://github.com/invaders-2/red-dragonfly-skill/releases/tag/v1.0.0) 单独下载 `tongban-template.psd` 重命名为 `通版.psd` 放入 `白底详情套版/规范/通版/通版.psd` 即可运行 `install.py`。

## 本版核心优化亮点

- **XMP 冗余元数据无损剥离**：`produce.jsx` 导出前自动清空 `photoshop:DocumentAncestors`，单张详情切片从 80+ MB 降至 **0.14~0.58 MB**，单款渲染提速约 4 倍；`通版.psd` 本身亦已无损瘦身（250 MB → 145 MB）。
- **跟高标尺校准与视觉比例尺预警**：区分常规显性外底接缝与包跟隐形坡跟有效跟高，`batch.py` 自动按鞋长比例尺预警过短标尺。
- **可选鞋宽/鞋长自动隐藏**：表格未填或按需去掉 `鞋宽`/`鞋长` 时，自动删除详情 02 对应图层组（含水平标尺线）。
- **单色款 10 角度无重复 & 竖构图自动居中**：支持单色款货号直作 SKU；主图第 6~10 槽位自动识别竖构图双鞋俯拍并统一居中于 `3-4 (720, 1005)` / `1-1 (720, 775)`。
- **修图与 200% 局部放大验收规范**：固化去立拍接地影、重建光源一致平拍软影、鞋带穿插遮挡边/夹缝灰底/镂空区净白、清除 Shotpad 浅灰脏框及边缘杂物、压暗黑鞋大底平拍反光，以及 `verify` `< 5 MB` 体积门禁。

## 仓库目录说明

- `red-dragonfly/`：核心技能文件（`SKILL.md`、`references/制作规范.md`、`scripts/`、`assets/`）
- `install.py` / `requirements.txt`：Windows / macOS 一键安装器
- `白底详情套版/`：模板表格、天猫京东 20 张参考图、11 张通版参考切片（`通版.psd` 位于 Release `v1.0.0`）
- `DeepSeek-Windows安装与使用教程.pdf` / `DeepSeek-Mac安装与使用教程.pdf` / `可复制指令.txt` / `先读我.txt` / `填写示例.xls`：同事上手文档
