# 双螺旋钟塔 / Hourglass Spire

一张基于 **libnmo** 参数化工具链与自主 3D 建模打造的 8 小节自定义 **Ballance** 关卡。

## 关卡亮点

- **垂直沙漏双螺旋构图**：围绕中轴 `(0, Y, 0)` 纵向对齐三层 10×10 穿透天窗八角钟室（下环庭 `Y = 0`、束腰观景环 `Y = +48`、穹顶王冠环 `Y = +110`），总落差 **174 单位**。两条反向缠绕的龙骨肋条螺旋（S1–S4 盘升、S5–S8 俯冲）在空中交错穿插。
- **自制 3D 钟塔雕塑建筑**（13,864 个三角形，全原生 Ballance 材质）：
  - 四道双曲面蓝石飞扶壁、哥特式穹冠与 `TowerRoof` 阶梯尖塔；
  - 嵌套于三层环台底部的 20/24 齿青铜钟表齿轮与悬于穹顶上方的 **星盘表盘 + 3D 时分针（10:10）**；
  - 贯通三层天窗中轴的悬锤钢索与三枚发光沙漏双锥配重；
  - 南向悬挑终点祭坛的双座石钢凯旋拱门。
- **三球协作与经典机关**：木 / 纸 / 石三球各司其职，融合开关桥、双推杆、摇摆沙袋、木拱桥、吊桥、升降机、九连挂板、翻板、风扇阶梯与风扇塔、三连石箱迷宫、跷跷板、翻盖、秋千、8 字变轨距立交、旋转臂、木扭道、木跳台、波浪轨、交叉半圆木、平行 U 型木槽侧跃、摇篮等经典体验。

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | `Hourglass_Spire.nmo`（Virtools File Version 8，zlib 压缩，约 1.25 MB） |
| 体量 | 8 小节 / 7 个检查点 / 42 个可收集奖励（39 加分 + 3 加命） |
| 定位难度 | 经典均衡（约对应原版 Level 6–10，弯道带外侧倾角，容错友好） |
| 物理验证 | `libnmo` + `libivp` 全关端到端验证通过（第 21,049 帧 / 约 5 分 51 秒通关，0 掉球，全部 7 个检查点、42 个奖励与终点稳定触发） |

## 游玩方式

### 方式一：在原版 Ballance / BML 中加载
- **BML（Ballance Mod Loader）**：将 `Hourglass_Spire.nmo` 放入 `ModLoader/Maps/` 目录，在游戏中从自定义地图列表载入。
- **原版直接替换**：备份游戏目录中的 `3D Entities/Level/Level_01.NMO` 后，将 `Hourglass_Spire.nmo` 重命名为 `Level_01.NMO` 覆盖并进入第 1 关。
- *说明*：本文件已严格按原版 Level 格式导出为 File Version 8、仅含原版 5 类对象并校验 Adler-32 CRC；目前完整通关验证在 `libnmo` + `libivp` 引擎中完成，如在原版客户端遇到兼容性细节欢迎反馈。

### 方式二：通过 `libnmo` 试玩
```sh
python3 apps/ballance/scripts/ballance_play_level.py Hourglass_Spire.nmo \
  --self --game /path/to/Ballance --nmo /path/to/nmo
```

## 预览图

- `previews/panorama.png` — 全关纹理全景
- `previews/clocktower_closeup.png` — 3D 钟塔核心与表盘特写
- `previews/ingame_*.png` — 引擎实机 3D 画面截图
