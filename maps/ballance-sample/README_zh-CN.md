# Ballance Sample

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张紧凑的 3 小节全机关演示关卡，集中体验几乎所有经典 **Ballance** 机关——推杆、沙袋、跷跷板、挂板、旋转臂、开关桥、翻板、纸球格栅、秋千、风扇塔、升降机与木槽跳跃。

![Ballance Sample 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Ballance_Sample.nmo`](Ballance_Sample.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 412.0 KB） |
| 创作时间 | `2026-11-02 17:12` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 3 小节 / 2 个检查点 / 7 个可收集奖励（6 加分 + 1 加命） |
| 构建方式 | `route`（`src/route.json`） |

## 路线总览

1. **第 1 小节**：双摇摆沙袋（`P_Modul_26`）→ 推杆（`P_Modul_01`）→ 分轨跳落 → 跷跷板（`P_Modul_30`）→ 九连挂板（`P_Modul_29`）→ 木拱桥、长悬桥与摇篮。
2. **第 2 小节**：石箱落板（`P_Modul_34`）→ 旋转臂（`P_Modul_17`）→ 推石球开关桥（`P_Modul_37`）→ 木箱广场 → 吊桥（`P_Modul_25`）与翻板（`P_Modul_19`）。
3. **第 3 小节**：纸球变球器（`P_Trafo_Paper`）→ 4 联纸球格栅板（`P_Modul_41`）→ 秋千（`P_Modul_08`）→ 木扭道 → 轨道风扇、木螺旋、风扇塔与平台风扇（`P_Modul_18`）→ 半圆木爬坡 → 垂直升降机（`P_Modul_03`）→ 跳台 → 交叉半圆木与双 U 型木槽到达终点。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Ballance_Sample.nmo`](Ballance_Sample.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`）。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Ballance_Sample.nmo`](Ballance_Sample.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
