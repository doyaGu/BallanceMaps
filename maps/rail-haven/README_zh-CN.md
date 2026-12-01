# Rail Haven

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张紧凑型的 7 小节高架轨道立体枢纽关卡：货运、下层拱廊、中心主轴与气压风道在不同高度上反复交汇，清晰展现木、石、纸三球任务之间的空间依赖。

![Rail Haven 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Rail_Haven.nmo`](Rail_Haven.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 1048.6 KB） |
| 创作时间 | `2026-11-04 02:48` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 7 小节 / 6 个检查点 / 20 个可收集奖励（18 加分 + 2 加命） |
| 构建方式 | `route`（`src/route.json`，附带 `src/scenarios.json` 场景套件） |
| 物理验证 | 全部 9 组内置 IVP 玩法场景在原版 `Levelinit.nmo` 与原版 `P_Modul_17` 下验证通过 |

## 关卡亮点与流程

- **多高度交汇的空中枢纽**：轨道并非单向平铺，而是围绕共用核心空间上下叠加，前后小节在多个标高形成直观的立体对照。
- **核心流程**：
  1. **货运闸门**：切换石球推动配重球（`P_Ball_Stone`）触发开关桥（`P_Modul_37`），随后切回木球。
  2. **下层拱廊单轨**：观察拱形单轨顶部的摇摆沙袋（`P_Modul_26`）节奏，把握时机切入下层钢轨。
  3. **主轴与纸球风道**：攀升共用主轴，转纸球支线通过 4 联纸球格栅板（`P_Modul_41`）与双风扇升台（`P_Modul_18`）。
  4. **变轨距与机械段**：切回木球挑战变轨距钢轨、反倾角弯道、旋转臂（`P_Modul_17`）与吊桥（`P_Modul_25`）。
  5. **外环螺旋收尾**：经由弧形单梁平衡、可控落差、摇篮缓冲与外环螺旋滑道回归终点。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Rail_Haven.nmo`](Rail_Haven.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Rail_Haven.nmo`](Rail_Haven.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
