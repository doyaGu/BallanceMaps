# Knot Route

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张 4 小节交织绳结风格的自定义 **Ballance** 关卡，串联了盘旋下坡钢轨、超长半圆木与 U 型木槽侧跃、经典配重机关、纸球风扇塔垂直攀升以及终段螺旋冲刺。

![Knot Route 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Knot_Route.nmo`](Knot_Route.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 375.5 KB） |
| 创作时间 | `2026-11-01 23:23` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 4 小节 / 3 个检查点 / 6 个可收集奖励（5 加分 + 1 加命） |
| 构建方式 | `route`（`src/route.json`） |

## 路线总览

1. **第 1 小节**：双摇摆沙袋（`P_Modul_26`）→ 四连右转下坡钢轨环 → 400 单位半圆木直道与转弯落差 → U 型木槽与带孔木槽侧跃。
2. **第 2 小节**：石箱落板（`P_Modul_34`）→ 推石球支线触发开关桥（`P_Modul_37`）→ 吊桥（`P_Modul_25`）→ 跷跷板（`P_Modul_30`）→ 旋转臂（`P_Modul_17`）。
3. **第 3 小节**：纸球变球器（`P_Trafo_Paper`）→ 4 联纸球格栅板（`P_Modul_41`）→ 平台风扇、轨道风扇与风扇塔（`P_Modul_18`）→ 九连挂板（`P_Modul_29`）→ 半圆木爬坡。
4. **第 4 小节**：垂直升降机（`P_Modul_03`）→ 木扭道 → 秋千（`P_Modul_08`）→ 长悬桥 → 三连摇摆沙袋（`P_Modul_26`）→ 双栏宽直道与终段木螺旋。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Knot_Route.nmo`](Knot_Route.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`）。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Knot_Route.nmo`](Knot_Route.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
