# Helix Viaduct

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张以四层中央塔台为核心的 8 小节高架螺旋关卡（原名 *Rail Haven v3*），在保留完整机关阵容的基础上，将段间连廊全面重构为龙骨肋条 S 弯、倾角弧轨、8 字变轨距交织与双 360° 大螺旋。

![Helix Viaduct 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 1104.5 KB） |
| 创作时间 | `2026-11-09 01:13` |
| 地图类型 | 常规图（无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo`） |
| 体量 | 8 小节 / 7 个检查点 / 37 个可收集奖励（34 加分 + 3 加命） |
| 构建方式 | `generator`（`src/gen.py`） |

## 关卡亮点与轨道形态

全关保留四层塔台与完整 8 小节经典机关矩阵（3 座穹顶 `P_Dome`、23 枚 `P_Box`、开关桥 `P_Modul_37` ×2、推杆 `P_Modul_01` ×4、沙袋 `P_Modul_26` ×5、九连挂板 `P_Modul_29`、6 联纸球格栅板 `P_Modul_41`、风扇 `P_Modul_18` ×3、翻板 `P_Modul_19`、吊桥 `P_Modul_25` ×4、跷跷板 `P_Modul_30`、三连石箱迷宫 `P_Modul_34`、旋转臂 `P_Modul_17`、秋千 `P_Modul_08` 与升降机 `P_Modul_03`），并将各段过渡升级为高辨识度的立体钢轨造景：

- **龙骨肋条高架轨**：以带下方龙骨与横肋的立体钢轨替代平直连廊，呈现 S 形弯道、倾角波浪轨、俯冲槽与发卡弯。
- **王冠 90° 倾角环弯（S4）**：在顶层甲板下方以大半径倾角弧轨平稳承接石球高速过弯。
- **8 字变轨距交织与分轨落差（S5）**：配重回返后驶入 8 字形变轨距立交并切入分轨跃落段。
- **360° 龙骨螺旋与接球摇篮（S6）**：从箱塔广场盘旋一整圈龙骨螺旋下行，平稳落入底部摇篮缓冲。
- **缓和 S 扫掠与收官 360° 绕塔螺旋（S7–S8）**：通过木槽与木扭道后经缓和 S 弯过渡，最后沿 360° 倾角大螺旋盘绕中塔直入穹顶底层终点。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
