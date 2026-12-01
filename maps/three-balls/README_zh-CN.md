# Three Balls

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张围绕木球、纸球、石球三球轮换协作设计的 4 小节自定义 **Ballance** 关卡，融合了分支变球枢纽、石箱迷宫、连续风力爬升、沙袋单轨与带孔 U 型木槽跳跃。

![Three Balls 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Three_Balls.nmo`](Three_Balls.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 256.6 KB） |
| 创作时间 | `2026-11-02 18:17` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 4 小节 / 3 个检查点 / 18 个可收集奖励（14 加分 + 4 加命） |
| 构建方式 | `route`（`src/route.json`） |

## 路线总览

1. **第 1 小节（木 → 纸 → 石 → 木）**：S 形钢轨落至菱形平台 → 中心枢纽分支切纸球过 4 联纸球格栅板（`P_Modul_41`）与风扇升台（`P_Modul_18`）后切石球 → 推石球打开开关桥（`P_Modul_37`）并切回木球。
2. **第 2 小节（木 → 石 → 木 → 纸）**：旋转臂（`P_Modul_17`）→ 切石球过三连石箱迷宫（`P_Modul_34`）、吊桥（`P_Modul_25`）与跷跷板（`P_Modul_30`）→ 支线切木球过九连挂板（`P_Modul_29`）→ 切纸球。
3. **第 3 小节（纸 → 木）**：6 联纸球格栅板（`P_Modul_41`）→ 平台风扇、轨道风扇与风扇塔（`P_Modul_18`）→ 秋千（`P_Modul_08`）→ 切回木球。
4. **第 4 小节（木）**：四段 120 单位交替凹凸单轨（含双摇摆沙袋 `P_Modul_26`）→ 高空回环钢轨 → 双 U 型木槽与带孔木槽侧跃 → 两次菱形平台跳落进入方柱终点广场。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Three_Balls.nmo`](Three_Balls.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`）。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Three_Balls.nmo`](Three_Balls.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
