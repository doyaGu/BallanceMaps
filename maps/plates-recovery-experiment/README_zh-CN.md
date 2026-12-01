# Plates Recovery Experiment

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张聚焦于九连挂板（Hanging Plates）周边的纸球失误回收、高频变球切换与多级风扇气流爬升的 5 小节实验性自定义 **Ballance** 关卡。

![Plates Recovery Experiment 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 353.3 KB） |
| 创作时间 | `2026-11-04 16:33` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 5 小节 / 4 个检查点 / 20 个可收集奖励（16 加分 + 4 加命） |
| 构建方式 | `binary`（独立 `.nmo` 成品关卡） |

## 关卡亮点

- **挂板周边回收实验**：围绕九连挂板（`P_Modul_29`）与多处备用球体（`P_Ball_Paper` ×4、`P_Ball_Wood` ×1），探索纸球在挂板段的落点控制与容错回收路线。
- **高密度风力升台群**：全图布置 **12** 组风扇 / 升力气流单元（`P_Modul_18`），形成连续垂向爬升与空中纠偏段。
- **高频三球轮换**：5 个小节内共设 16 座变球器（`P_Trafo_Stone` ×8、`P_Trafo_Paper` ×5、`P_Trafo_Wood` ×3），并穿插推杆（`P_Modul_01`）、吊桥（`P_Modul_25`）、跷跷板（`P_Modul_30`）与可推木箱（`P_Box` ×3）。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
