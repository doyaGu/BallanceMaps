# Interlock Loop

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

基于 [Rail Haven](../rail-haven/README_zh-CN.md) 通过程序化补丁扩展而成的 7 小节强化版空中环轨关卡（原名 *Rail Haven v4*），新增轨间加分平台、第 2 小节之字单轨双沙袋以及沿弯道与收官螺旋分布的 11 枚额外加分。

![Interlock Loop 全景](previews/after.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Interlock_Loop.nmo`](Interlock_Loop.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 1050.0 KB） |
| 创作时间 | `2026-11-09 01:31` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 7 小节 / 6 个检查点 / 31 个可收集奖励（29 加分 + 2 加命） |
| 构建方式 | `patch`（`src/patch.py` 基于 `../../rail-haven/src/route.json` 生成） |
| 物理验证 | 全部 9 组继承自 Rail Haven 的 IVP 玩法场景在原版 `Levelinit.nmo` 与原版 `P_Modul_17` 下验证通过 |

## 相对 Rail Haven 的增强内容

- **双摇摆沙袋节奏（`P_Modul_26` ×2）**：在第 2 小节之字拱梁上增设第二组摇摆沙袋，使下层拱廊的通过节奏更加紧凑。
- **更丰富的收集路线（+11 加分，总计 29 加分）**：在第 1、4 小节加入轨中落脚加分台，并在第 4、5、7 小节的大半径扫掠弯道与收官外环螺旋沿线布置引导型加分球。
- **无损补丁构建流程**：由 `src/patch.py` 直接在 Rail Haven 基础路线上派生生成，结构清晰、易于维护，且 100% 仅依赖原版 `Levelinit.nmo`。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Interlock_Loop.nmo`](Interlock_Loop.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Interlock_Loop.nmo`](Interlock_Loop.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

| Interlock Loop（强化版） | Rail Haven 与 Interlock Loop 对比 |
| :---: | :---: |
| ![Interlock Loop](previews/after.png) | ![前后对比](previews/before_after.png) |

- [`previews/after.png`](previews/after.png) — Interlock Loop 全景视图
- [`previews/before.png`](previews/before.png) — 基准 Rail Haven 视图
- [`previews/before_after.png`](previews/before_after.png) — 改动前后并排对比图
