# Skyrail Cross（天轨十字枢纽）

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一座以**叠落十字轻轨换乘枢纽**为核心的 8-Sector Ballance 自定义关卡，融合了自研 3D 轨道交通建筑、**真正会自动行驶的 Virtools 2.1 轻轨列车**、硬核高空单轨天车、变轨距倾斜立交、换气竖井纸球攀升与 8 跨钢桁架分轨俯冲。

![1F 岛式站台与自动轻轨列车](previews/01_1F_station_train_docked.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo)（Virtools 2.1 File Version 8，zlib-9 压缩，约 624.4 KB） |
| 创作时间 | `2026-11-30 17:41` |
| 地图类型 | **脚本图**（内嵌 92 个 Virtools 2.1 行为节点 / 2 套自动列车脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus（仅依赖原版 `Levelinit.nmo` 与内置 `Logics`/`3DTransfo` 积木，零外部 DLL） |
| 体量 | 8 小节 / 7 个检查点 / 35 个可收集奖励（32 加分 + 3 加命） |
| 构建方式 | `scripted`（`src/gen.py` + `src/props_kit.py` + `src/animate_trains.py`） |
| 物理验证 | 连续 10,227 帧完整 IVP 物理实跑通关（7/7 存档点、0 掉落、35/35 奖励全收集、13/13 玩法契约全通过） |

## 核心建筑与亮点

### 1. 中心地标：三层叠落十字总站 `(0, Y, 0)`
- **1F（`Y = 0`）南北岛式站台**：带四处采光天井的异形站台、物理碰撞安全屏蔽门（`Phys_FloorRails`），东西双侧停靠/驶过 3 节铰接蓝钢轻轨列车。
- **2F（`Y = +38`）十字挑空中庭大厅**：距 1F 净高 38 单位（彻底避开 Ballance 俯视镜头遮挡），十字形异形楼板中央开有 `12×12` 采光中庭，向下俯瞰 1F 站台与穿梭列车，向上仰望 3F 穿站拱顶高架。
- **3F（`Y = +76`）东西穿站高架快线**：距 2F 同样保持 38 单位大挑空，7 榀蓝钢抛物线拱券与纵横钢箱梁构成的宏伟拱顶列车库，直接横跨总站顶部，与北侧平行快线上的高速列车并驾齐驱。

### 2. 自动运行的 Virtools 2.1 轻轨列车
两条独立视觉平行支线上运行着两列纯 Virtools 2.1 原生脚本驱动的自动通勤列车（由 `Train_Dispatcher` 挂载的 `Linear Progression` + `Interpolator Vector` + `Set Position` + `Delayer` 闭环循环驱动，带平滑加减速、到站停靠 2.8–3.2 秒与折返发车）：
1. **`Train_Line1_NS`**：运行于 1F 西侧平行高架线（`x = -17.5`），南北向进出 1F 总站并停靠站台。
2. **`Train_Express_3F`**：运行于 3F 北侧平行快线（`z = +16.5`），东西向穿越 3F 蓝钢拱顶站厅并沿东侧钢桁架桥并线飞驰。

## 8 区域（Sectors）路线总览

1. **S1 · 1F Island Terminal（木球 → 石球）**：1F 岛式换乘站台、玻璃屏蔽门与自动进站轻轨 → 变宽收缩混凝土高架 → 东北大倾角出站弯道。
2. **S2 · East Freight Depot（石球 → 木球）**：东侧编组车库推箱清障 → 唯一道岔机关桥（`P_Modul_37`）→ **双车夹道**（两列带真实物理碰撞的静态轻轨夹出狭窄车库走廊）与悬挂信号沙袋（`P_Modul_26`）。
3. **S3 · Overhead Crane Beams（木球）**：机务段高空天车龙门架下的 Level 12 风格单轨群（驼峰单轨、大间距 `gap=16/14` 单轨回转、S 形爬坡自由曲线单轨）。
4. **S4 · 2F Cross Concourse（木球）**：南侧换乘塔唯一垂直升降机（`P_Modul_03`）抬升 → 西南倾角弯道切入 **2F 十字挑空中庭换乘大厅**。
5. **S5 · West Gauge Interchange（木球 → 纸球）**：西侧变轨距倾斜高架立交（`rail_path` 波浪线 + 缓和曲线，`gauge` 在 `3.1–4.05` 动态呼吸变化）。
6. **S6 · Ventilation Shaft & Roof（纸球 → 木球）**：双风扇 + 唯一换气竖井高塔（`tower`）垂直攀升至站顶 → 4 联纸球格栅板（`P_Modul_41`）与高空屋顶栈道切入 3F 西侧引桥。
7. **S7 · 3F Express & Truss Drop（木球）**：全关高潮——冲入 **3F 蓝钢拱顶穿站快线**（与 3F 自动列车同行）→ 8 跨东侧钢桁架大桥俯冲加速 → 分轨精准跳落（`fall split`）。
8. **S8 · Wave Viaduct & Terminus（木球）**：东侧波浪高架 S 弯 → 收缩水泥斜坡 → 终段自由曲线单轨冲刺 → 东端拱顶终点站与飞艇终点。

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 菜单加载。
- **原版 Ballance（2004）**：备份原游戏目录下的 `3D Entities/Level/Level_01.NMO`（或 `Level_01.NMO`～`Level_13.NMO` 任意槽位），将 [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo) 复制并重命名为 `Level_01.NMO` 即可游玩。

## 预览图

| 三层十字总站建筑 | 8 区域全网全景 |
| :---: | :---: |
| ![总站建筑](previews/map_01_hub_architecture.png) | ![全网全景](previews/map_02_full_network.png) |

| 3F 蓝钢拱顶穿站快线 | S7 东侧 8 跨钢桁架大桥俯冲 |
| :---: | :---: |
| ![3F 快线](previews/05_3F_express_arch_vault.png) | ![S7 钢桁架俯冲](previews/06_S7_truss_bridge_drop.png) |

- [`previews/map_01_hub_architecture.png`](previews/map_01_hub_architecture.png) · [`previews/map_02_full_network.png`](previews/map_02_full_network.png) — 三层叠落总站多视角图与 8 区域全景图
- [`previews/01_1F_station_train_docked.png`](previews/01_1F_station_train_docked.png) · [`previews/02_1F_station_train_departing.png`](previews/02_1F_station_train_departing.png) · [`previews/03_S2_twin_train_canyon.png`](previews/03_S2_twin_train_canyon.png) · [`previews/04_2F_cross_atrium.png`](previews/04_2F_cross_atrium.png) · [`previews/05_3F_express_arch_vault.png`](previews/05_3F_express_arch_vault.png) · [`previews/06_S7_truss_bridge_drop.png`](previews/06_S7_truss_bridge_drop.png) — 实机渲染截图
