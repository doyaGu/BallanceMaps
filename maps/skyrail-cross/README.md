# Skyrail Cross（天轨十字枢纽）

一座以**叠落十字轻轨换乘枢纽**为核心的 8-Sector Ballance 自定义关卡，融合了自研 3D 轨道交通建筑、**真正会自动行驶的 Virtools 2.1 轻轨列车**、硬核高空单轨天车、变轨距倾斜立交、换气竖井纸球攀升与 8 跨钢桁架分轨俯冲。

- **关卡文件**：`Skyrail_Cross.nmo`（约 624 KB，Virtools 2.1 File Version 8，zlib Level 9 压缩，`nmo validate all` 0 errors / 0 warnings）
- **兼容性**：原生支持原版 Ballance（2004 Virtools 2.1）、BML 与 `libnmo`（仅使用原版内置 `Logics.dll` / `3DTransfo.dll` 基础积木，零外部 DLL 依赖）
- **全关验证**：连续 10,227 帧完整 IVP 物理实跑通关（7/7 存档点、0 掉落、35/35 奖励全收集、13/13 玩法契约全通过）

---

## 核心建筑与亮点

### 1. 中心地标：三层叠落十字总站 `(0, Y, 0)`
- **1F（`Y = 0`）南北岛式站台**：带四处采光天井的异形站台、物理碰撞安全屏蔽门（`Phys_FloorRails`），东西双侧停靠/驶过 3 节铰接蓝钢轻轨列车。
- **2F（`Y = +38`）十字挑空中庭大厅**：距 1F 净高 38 单位（彻底避开 Ballance 俯视镜头遮挡），十字形异形楼板中央开有 `12×12` 采光中庭，向下俯瞰 1F 站台与穿梭列车，向上仰望 3F 穿站拱顶高架。
- **3F（`Y = +76`）东西穿站高架快线**：距 2F 同样保持 38 单位大挑空，7 榀蓝钢抛物线拱券与纵横钢箱梁构成的宏伟拱顶列车库，直接横跨总站顶部，与北侧平行快线上的高速列车并驾齐驱。

### 2. 自动运行的 Virtools 2.1 轻轨列车
两条独立视觉平行支线上运行着两列纯 Virtools 2.1 原生脚本驱动的自动通勤列车（由 `Train_Dispatcher` 挂载的 `Linear Progression` + `Interpolator Vector` + `Set Position` + `Delayer` 闭环循环驱动，带平滑加减速、到站停靠 2.8–3.2 秒与折返发车）：
1. **`Train_Line1_NS`**：运行于 1F 西侧平行高架线（`x = -17.5`），南北向进出 1F 总站并停靠站台。
2. **`Train_Express_3F`**：运行于 3F 北侧平行快线（`z = +16.5`），东西向穿越 3F 蓝钢拱顶站厅并沿东侧钢桁架桥并线飞驰。

---

## 8 区域（Sectors）路线总览

1. **S1 · 1F Island Terminal（木球 → 石球）**：1F 岛式换乘站台、玻璃屏蔽门与自动进站轻轨 → 变宽收缩混凝土高架 → 东北大倾角出站弯道。
2. **S2 · East Freight Depot（石球 → 木球）**：东侧编组车库推箱清障 → 唯一道岔机关桥（`P_Modul_37`）→ **双车夹道**（两列带真实物理碰撞的静态轻轨夹出狭窄车库走廊）与悬挂信号沙袋（`P_Modul_26`）。
3. **S3 · Overhead Crane Beams（木球）**：机务段高空天车龙门架下的 Level 12 风格单轨群（驼峰单轨、大间距 `gap=16/14` 单轨回转、S 形爬坡自由曲线单轨）。
4. **S4 · 2F Cross Concourse（木球）**：南侧换乘塔唯一垂直升降机（`P_Modul_03`）抬升 → 西南倾角弯道切入 **2F 十字挑空中庭换乘大厅**。
5. **S5 · West Gauge Interchange（木球 → 纸球）**：西侧变轨距倾斜高架立交（`rail_path` 波浪线 + 缓和曲线，`gauge` 在 `3.1–4.05` 动态呼吸变化）。
6. **S6 · Ventilation Shaft & Roof（纸球 → 木球）**：双风扇 + 唯一换气竖井高塔（`tower`）垂直攀升至站顶 → 4 联纸球格栅板（`P_Modul_41`）与高空屋顶栈道切入 3F 西侧引桥。
7. **S7 · 3F Express & Truss Drop（木球）**：全关高潮——冲入 **3F 蓝钢拱顶穿站快线**（与 3F 自动列车同行）→ 8 跨东侧钢桁架大桥俯冲加速 → 分轨精准跳落（`fall split`）。
8. **S8 · Wave Viaduct & Terminus（木球）**：东侧波浪高架 S 弯 → 收缩水泥斜坡 → 终段自由曲线单轨冲刺 → 东端拱顶终点站与飞艇终点。

---

## 安装与游玩方式

### 原版 Ballance / BML
1. 备份原游戏目录下的 `3D Entities\Level\Level_01.NMO`（或替换任意 `Level_01.NMO` ~ `Level_13.NMO` 槽位，或放入 BML 的 `ModLoader\Maps\` 目录）。
2. 将 `Skyrail_Cross.nmo` 复制并重命名为对应关卡名（如 `Level_01.NMO`），启动游戏进入对应关卡即可游玩。

---

## 预览图（`previews/`）

- `previews/map_01_hub_architecture.png`：三层叠落十字总站多视角纹理三维建筑图
- `previews/map_02_full_network.png`：8 区域全网俯视与等轴测三维全景图
- `previews/01_1F_station_train_docked.png`：实机渲染——1F 岛式站台与停靠中的自动轻轨列车
- `previews/02_1F_station_train_departing.png`：实机渲染——1F 站台实拍自动轻轨列车加速离站北行
- `previews/03_S2_twin_train_canyon.png`：实机渲染——S2 东侧车库物理双车夹道
- `previews/04_2F_cross_atrium.png`：实机渲染——S4 2F 十字中庭换乘大厅
- `previews/05_3F_express_arch_vault.png`：实机渲染——S7 3F 蓝钢拱顶穿站快线
- `previews/06_S7_truss_bridge_drop.png`：实机渲染——S7 东侧 8 跨钢桁架大桥俯冲
