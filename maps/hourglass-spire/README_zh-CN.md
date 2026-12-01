# 双螺旋钟塔 / Hourglass Spire

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张基于 `libnmo` 参数化工具链与自主 3D 建模打造的 8 小节自定义 **Ballance** 关卡。

![Hourglass Spire 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 1225.5 KB） |
| 创作时间 | `2026-11-30 14:46` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 8 小节 / 7 个检查点 / 42 个可收集奖励（39 加分 + 3 加命） |
| 构建方式 | `sculpted`（`src/gen.py` + `src/model_spire.py`） |
| 物理验证 | `libnmo` + `libivp` 全关端到端验证通过（第 21,049 帧 / 约 5 分 51 秒通关，0 掉球，全部 7 个检查点、42 个奖励与终点稳定触发） |

## 关卡亮点

- **垂直沙漏双螺旋构图**：围绕中轴 `(0, Y, 0)` 纵向对齐三层 10×10 穿透天窗八角钟室（下环庭 `Y = 0`、束腰观景环 `Y = +48`、穹顶王冠环 `Y = +110`），总落差 **174 单位**。两条反向缠绕的龙骨肋条螺旋（S1–S4 盘升、S5–S8 俯冲）在空中交错穿插。
- **自制 3D 钟塔雕塑建筑**（13,864 个三角形，全原生 Ballance 材质）：
  - 四道双曲面蓝石飞扶壁、哥特式穹冠与 `TowerRoof` 阶梯尖塔；
  - 嵌套于三层环台底部的 20/24 齿青铜钟表齿轮与悬于穹顶上方的 **星盘表盘 + 3D 时分针（10:10）**；
  - 贯通三层天窗中轴的悬锤钢索与三枚发光沙漏双锥配重；
  - 南向悬挑终点祭坛的双座石钢凯旋拱门。
- **三球协作与经典机关**：木 / 纸 / 石三球各司其职，融合开关桥（`P_Modul_37`）、双推杆（`P_Modul_01`）、摇摆沙袋（`P_Modul_26`）、吊桥（`P_Modul_25`）、升降机（`P_Modul_03`）、九连挂板（`P_Modul_29`）、翻板（`P_Modul_19`）、风扇阶梯与风扇塔（`P_Modul_18`）、三连石箱迷宫（`P_Modul_34`）、跷跷板（`P_Modul_30`）、纸球格栅板（`P_Modul_41`）、秋千（`P_Modul_08`）、旋转臂（`P_Modul_17`）、8 字变轨距立交、木扭道、木跳台、波浪轨、交叉半圆木、平行 U 型木槽侧跃、摇篮等经典体验。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版直接替换**：备份游戏目录中的 `3D Entities/Level/Level_01.NMO` 后，将 [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo) 复制并重命名为 `Level_01.NMO` 覆盖并进入第 1 关。

## 预览图

| 钟塔特写 | 下环庭实机画面 |
| :---: | :---: |
| ![钟塔特写](previews/clocktower_closeup.png) | ![下环庭](previews/ingame_01_lower_belfry.png) |

| 束腰观景环实机画面 | 穹顶王冠环实机画面 |
| :---: | :---: |
| ![束腰观景环](previews/ingame_02_waist_belfry.png) | ![穹顶王冠环](previews/ingame_03_crown_belfry.png) |

- [`previews/panorama.png`](previews/panorama.png) — 全关纹理全景
- [`previews/clocktower_closeup.png`](previews/clocktower_closeup.png) — 3D 钟塔核心与表盘特写
- [`previews/ingame_01_lower_belfry.png`](previews/ingame_01_lower_belfry.png) · [`previews/ingame_02_waist_belfry.png`](previews/ingame_02_waist_belfry.png) · [`previews/ingame_03_crown_belfry.png`](previews/ingame_03_crown_belfry.png) · [`previews/ingame_04_undercroft_helix.png`](previews/ingame_04_undercroft_helix.png) — 引擎实机 3D 画面截图
