# Locksmith Vault（锁匠金库）

[English](README.md) | 简体中文 | [全部地图](../../README_zh-CN.md)

一张紧凑、高密度的 **2 小节（含 1 处原版检查点）双层纯原版 Ballance 逻辑解密图**（BFS 最优解 62 步 / 25 个核心机关操作，零内嵌脚本），由 [`tools/puzzle/`](../../tools/puzzle/) 求解器、3D 网格编译器与 Headless IVP 防逃课套件端到端构建并验证。

![Locksmith Vault 全景](previews/panorama.png)

## 关卡规格

| 项目 | 参数 |
| --- | --- |
| 文件名 | [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo)（Virtools 2.1 File Version 8，约 49.1 KB） |
| 创作时间 | `2026-12-01 02:20` |
| 地图类型 | 常规图（纯原版逻辑解密图，无内嵌脚本） |
| 兼容性 | 原版 Ballance（2004）、Ballanced、BallanceModLoaderPlus |
| 体量 | 2 小节（1 检查点）/ 双层结构 / 30 格网格 / 5 个可收集奖励（4 加分 + 1 加命） |
| 构建方式 | `puzzle`（[`tools.puzzle.demo_vault`](../../tools/puzzle/demo_vault.py)） |

## 谜题结构与核心机制

全图所有机关均基于原版 Ballance 物理与原生美术部件（原版 `Floor_Start` 出生台、两端石路封口的原版 `Floor_Checkpoint` 检查点、对应材质底座的 `Floor_Trafo_Wood` / `Floor_Trafo_Stone` / `Floor_Trafo_Paper` 变球器、统一石材墙面贴图与零重叠网格校验），经过精确 BFS 状态空间审计（`4,293` 可达状态）与 Headless IVP 实机物理检验：

- **原版出生台与三球隔离气闸**：使用原版 `Floor_Start`（`PS_FourFlames_01`）出生，经平石路与独立木球变球台（`Floor_Trafo_Wood`）及过渡石台进入九连挂板（`P_Modul_29`，阻断石球），紧接由木箱 `B1` 封堵的单格窄喉（阻断纸球），从根源上杜绝落水保留材质的死后带球逃课。
- **封闭式防跳双箱垂直叠井（`PIT_SOUTH`）**：通往石球转换器（`Floor_Trafo_Stone` + `P_Trafo_Stone`）的四壁封闭双层深井（净宽 `6.8`），入口助跑被严格截断，空井与单箱状态下均无法助跑跃过。
- **木质仅球过顶门梁**：`Floor_Wood` 过顶横梁底部净高 `4.45`，三种球（直径 `4.0`）自由通行，高度 `5.0` 的木箱无法被偷运进纸球区或开关区。
- **吊桥先后顺序锁（`P_Modul_25`）**：阻隔在风井入口前，木球与石球可撞翻、纸球无法撞翻，必须先以木球放下拉桥，再去侧室变纸球。
- **上层垂直落箱井**：纸球乘风扇风道（`P_Modul_18`，抬升 `+12`）登上二层，跨过 4 联纸球格栅板（`P_Modul_41`）变回木球（`Floor_Trafo_Wood`），将木箱 `B2` 推入导向垂井落至底层推箱大厅，再经单向落差跳回底层接应。
- **纯石球配重开关桥（`P_Modul_37`）**：开关区不提供自由石球，必须由玩家亲自变为 **石球** 压下配重踏板，放下通往终段 3 联纸球格栅板（`P_Modul_41`）、原版检查点（`PC_TwoFlames_01`）与终点飞艇（`PE_Balloon_01`）的桥梁。

## 自动化验证记录

- **逻辑审计**：零死亡最优解 62 步（25 步核心机关操作），死后带球最短仍为 62 步（无逃课）；逐机关消融验证所有谜题拉桥、箱子与谜题转换器均为强必要元素。
- **网格与 ESC 暂停检验**：构建阶段自动执行实体包围盒零重叠检测，成图经共面三角面审计确认地面/墙面 0 闪烁重叠；实机仿真验证入关后按 `ESC` 正常触发原版 `Pause Level` 暂停菜单。
- **IVP 物理实测**：自动化零坠落通关在第 `5506` 帧触发 `Checkpoint reached`、第 `5658` 帧触发 `Level_Finish`；8 项对抗性逃课攻击（空井/单箱助跑跳、木球硬撞 `P_Modul_37`、纸球撞未放下的 `P_Modul_25`、过顶门梁偷运木箱、窄喉挤箱、木球硬冲风井、石球硬冲终段纸板）全部物理拦截。

<details>
<summary>剧透警告：通关思路大纲</summary>

1. 以 **木球** 过 `P_Modul_29` 挂板，将木箱 **B1** 推出窄喉进入大厅，经东南角转入井口，推入 `PIT_SOUTH` 底层（1/2）。
2. 保持 **木球** 状态前往东北通道，提前撞翻通往风井的 `P_Modul_25` 吊桥。
3. 前往纸球侧室（`木 → 纸`），跨过已放下的吊桥，乘 `P_Modul_18` 升上二层并走过 4 联 `P_Modul_41` 纸板。
4. 在二层变为木球（`纸 → 木`），将木箱 **B2** 推下垂直落箱井落入底层大厅，再从单向落差跳回底层。
5. 将 **B2** 绕推至井口，垂直叠放到 **B1** 上方填平 `PIT_SOUTH`（2/2）。
6. 踏过双箱桥进入石球室（`木 → 石`），绕至东南开关区以 **石球** 压下 `P_Modul_37` 配重开关，放下终点前大桥。
7. 返回纸球侧室（`石 → 纸`），穿过开关桥与终段 3 联 `P_Modul_41` 纸板，进入终点飞艇通关。

</details>

## 安装与游玩

- **BallanceModLoaderPlus (BML+)**：将 [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) 放入 `ModLoader/Maps/`（macOS 应用包为 `Ballance.app/Contents/Resources/ModLoader/Maps/`），在游戏中从 **Custom Maps** 列表载入。
- **原版 Ballance（2004）**：备份 `3D Entities/Level/Level_01.NMO`，将 [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) 复制并重命名为 `Level_01.NMO` 后进入第 1 关。

## 预览图

- [`previews/panorama.png`](previews/panorama.png) — 带原版纹理的全景图
- [`previews/overview.png`](previews/overview.png) — 含机关标注与图例的概览图
