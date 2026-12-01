# Crown Citadel

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张围绕四层八角中央堡垒塔台展开的 8 小节自制 **Ballance** 关卡（原名 *Rail Haven v2*），串联木石高架桥、穹顶大厅、环塔机关走廊与阶梯箱塔区。

![Crown Citadel 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Crown_Citadel.nmo`](Crown_Citadel.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 298.7 KB） |
| 创作时间 | `2026-11-09 00:30` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 8 小节 / 7 个检查点 / 34 个可收集奖励（31 加分 + 3 加命） |
| 构建方式 | `generator`（`src/gen.py`） |

## 路线总览

全图 8 个小节层层环绕同一座 **四层八角中央塔台**（顶层甲板、中层甲板、王冠环廊与底层甲板）：

1. **S1 货运锁闸**：顶层穹顶（`P_Dome`）出发，经 6 箱宽道、石球开关桥（`P_Modul_37`）、推杆（`P_Modul_01`）与菱形平台落差切入下层。
2. **S2 下层拱廊**：四条折返车道穿插 5 组摇摆沙袋（`P_Modul_26`）、凹凸单轨与减速缓冲湾。
3. **S3 主轴与气压换乘**：纸球借风扇阶梯（`P_Modul_18`）与九连挂板（`P_Modul_29`）进入中层甲板，再连过 6 联纸球格栅板（`P_Modul_41`）、翻板（`P_Modul_19`）与升力风扇登上王冠环廊。
4. **S4 王冠环廊**：石球沿顶层甲板正下方绕塔 3/4 圈，依次经过双吊桥（`P_Modul_25`）与跷跷板（`P_Modul_30`）。
5. **S5 配重回返**：三连石箱迷宫（`P_Modul_34`）、镜像石球开关桥（`P_Modul_37`）、木球旋转臂（`P_Modul_17`）与拱形木板道。
6. **S6 箱塔广场**：环绕第二座穹顶矗立的 1 / 3 / 6 / 9 层阶梯木箱塔（全图共 25 枚 `P_Box`），配合秋千（`P_Modul_08`）与吊桥（`P_Modul_25`）衔接。
7. **S7 木槽区**：交叉半圆木、平行 U 型木槽、跳台与木扭道组合段。
8. **S8 终点进近**：经升降机（`P_Modul_03`）与推杆（`P_Modul_01`）切入底层甲板，直抵终点飞艇。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Crown_Citadel.nmo`](Crown_Citadel.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Crown_Citadel.nmo`](Crown_Citadel.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
