# Fork Route

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张 4 小节多岔路分支主题的自定义 **Ballance** 关卡，包含八角节点支线奖励、回环绕行钢轨、发卡弯单轨沙袋群、三连石箱迷宫与开关桥，以及连续菱形节点精准跳落。

![Fork Route 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Fork_Route.nmo`](Fork_Route.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 211.9 KB） |
| 创作时间 | `2026-11-02 01:03` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 4 小节 / 3 个检查点 / 19 个可收集奖励（16 加分 + 3 加命） |
| 构建方式 | `route`（`src/route.json`） |

## 路线总览

1. **第 1 小节**：多处八角节点分岔（带推箱与方块障碍奖励支线）、凹凸起伏的绕行钢轨环以及双摇摆沙袋（`P_Modul_26`）。
2. **第 2 小节**：长双轨导入 → 三段 115 单位发卡弯驼峰单轨（含双摇摆沙袋）→ 菱形平台落点 → 双段 80 单位驼峰单轨发卡弯与菱形加命平台。
3. **第 3 小节**：八角节点石球变球支线（`P_Trafo_Stone`）→ 三连石箱迷宫（`P_Modul_34`）→ 吊桥（`P_Modul_25`）→ 跷跷板（`P_Modul_30`）→ 推石球开关桥（`P_Modul_37`）→ 切回木球（`P_Trafo_Wood`）。
4. **第 4 小节**：连续四次跨高度菱形平台跳落（串联驼峰单轨与转向钢轨），终点穿越方柱林立的 30×30 广场。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Fork_Route.nmo`](Fork_Route.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`）。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Fork_Route.nmo`](Fork_Route.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
