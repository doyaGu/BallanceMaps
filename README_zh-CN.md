# BallanceMaps

[English](README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Format: Virtools 2.1 v8](https://img.shields.io/badge/Format-Virtools%202.1%20(v8)-green.svg)](#规范与目录结构)

使用 [`libnmo`](https://github.com/doyaGu/libnmo) 工具链创作与维护的标准化 **Ballance** 自制关卡集合，包含独立可玩的 `.nmo` 关卡、路线定义、程序化生成器、预览图以及统一构建/校验工具。

本仓库的 `.nmo` 地图以兼容 **原版 Ballance（2004 Virtools 2.1）**、**[Ballanced](https://github.com/doyaGu/Ballanced)** 与 **[BallanceModLoaderPlus (BML+)](https://github.com/doyaGu/BallanceModLoaderPlus)** 为目标，无需额外的 DLL。

[《天衡》试玩版](maps/equilibrium/README_zh-CN.md) 已在 libnmo + IVP 中测试，尚待原版客户端实机验证。

---

## 精选预览

| [Skyrail Cross（天轨十字枢纽）](maps/skyrail-cross/README_zh-CN.md) · `脚本图` | [Hourglass Spire（双螺旋钟塔）](maps/hourglass-spire/README_zh-CN.md) · `常规图` |
| :---: | :---: |
| ![Skyrail Cross](maps/skyrail-cross/previews/01_1F_station_train_docked.png) | ![Hourglass Spire](maps/hourglass-spire/previews/clocktower_closeup.png) |
| 三层叠落十字轻轨总站，内置两列纯 Virtools 2.1 原生自动行驶轻轨列车 | 垂直双螺旋钟塔，含自制 3D 飞扶壁、青铜钟表齿轮、配重悬锤与星盘表盘 |

| [Rail Haven](maps/rail-haven/README_zh-CN.md) · `常规图` | [Helix Viaduct](maps/helix-viaduct/README_zh-CN.md) · `常规图` |
| :---: | :---: |
| ![Rail Haven](maps/rail-haven/previews/panorama.png) | ![Helix Viaduct](maps/helix-viaduct/previews/panorama.png) |
| 紧凑型 7 段高架轨道立体枢纽，多高度反复交汇 | 四层中央塔台 + 龙骨斜轨、倾角弯道、8 字交织轨与双螺旋 |

---

## 地图目录（共 21 张，按创作时间排序）

- **常规图**（13 张）：纯几何网格 + 原版标准 `PH_Groups` 机关，**无任何内嵌脚本**（与原版 13 关对象结构完全一致）。
- **脚本图**（8 张）：内嵌纯 Virtools 2.1 原生行为脚本（`CKBehavior`，仅调用原版内置积木，零外部 DLL）。

| # | 创作时间 | 名称 | 类型 | 下载 | 预览图 | 构建类型 | 小节 | 加分 | 加命 | 体积 |
| -: | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 2026-11-01 | **[Knot Route](maps/knot-route/README_zh-CN.md)** | 常规图 | [`Knot_Route.nmo`](maps/knot-route/Knot_Route.nmo) | [全景](maps/knot-route/previews/panorama.png) · [标注](maps/knot-route/previews/overview.png) | `route` | 4 | 5 | 1 | 309.5 KB |
| 2 | 2026-11-02 | **[Fork Route](maps/fork-route/README_zh-CN.md)** | 常规图 | [`Fork_Route.nmo`](maps/fork-route/Fork_Route.nmo) | [全景](maps/fork-route/previews/panorama.png) · [标注](maps/fork-route/previews/overview.png) | `route` | 4 | 16 | 3 | 185.4 KB |
| 3 | 2026-11-02 | **[Ballance Sample](maps/ballance-sample/README_zh-CN.md)** | 常规图 | [`Ballance_Sample.nmo`](maps/ballance-sample/Ballance_Sample.nmo) | [全景](maps/ballance-sample/previews/panorama.png) · [标注](maps/ballance-sample/previews/overview.png) | `route` | 3 | 6 | 1 | 336.0 KB |
| 4 | 2026-11-02 | **[Three Balls](maps/three-balls/README_zh-CN.md)** | 常规图 | [`Three_Balls.nmo`](maps/three-balls/Three_Balls.nmo) | [全景](maps/three-balls/previews/panorama.png) · [标注](maps/three-balls/previews/overview.png) | `route` | 4 | 14 | 4 | 216.7 KB |
| 5 | 2026-11-04 | **[Rail Haven](maps/rail-haven/README_zh-CN.md)** | 常规图 | [`Rail_Haven.nmo`](maps/rail-haven/Rail_Haven.nmo) | [全景](maps/rail-haven/previews/panorama.png) · [标注](maps/rail-haven/previews/overview.png) | `route` | 7 | 18 | 2 | 1009.1 KB |
| 6 | 2026-11-04 | **[Plates Recovery Experiment](maps/plates-recovery-experiment/README_zh-CN.md)** | 常规图 | [`Plates_Recovery_Experiment.nmo`](maps/plates-recovery-experiment/Plates_Recovery_Experiment.nmo) | [全景](maps/plates-recovery-experiment/previews/panorama.png) · [标注](maps/plates-recovery-experiment/previews/overview.png) | `binary` | 5 | 16 | 4 | 347.4 KB |
| 7 | 2026-11-09 | **[Crown Citadel](maps/crown-citadel/README_zh-CN.md)** | 常规图 | [`Crown_Citadel.nmo`](maps/crown-citadel/Crown_Citadel.nmo) | [全景](maps/crown-citadel/previews/panorama.png) · [标注](maps/crown-citadel/previews/overview.png) | `generator` | 8 | 31 | 3 | 262.6 KB |
| 8 | 2026-11-09 | **[Helix Viaduct](maps/helix-viaduct/README_zh-CN.md)** | 常规图 | [`Helix_Viaduct.nmo`](maps/helix-viaduct/Helix_Viaduct.nmo) | [全景](maps/helix-viaduct/previews/panorama.png) · [标注](maps/helix-viaduct/previews/overview.png) | `generator` | 8 | 34 | 3 | 1061.5 KB |
| 9 | 2026-11-09 | **[Interlock Loop](maps/interlock-loop/README_zh-CN.md)** | 常规图 | [`Interlock_Loop.nmo`](maps/interlock-loop/Interlock_Loop.nmo) | [全景](maps/interlock-loop/previews/after.png) · [对比](maps/interlock-loop/previews/before_after.png) | `patch` | 7 | 29 | 2 | 1013.5 KB |
| 10 | 2026-11-30 | **[Hourglass Spire（双螺旋钟塔）](maps/hourglass-spire/README_zh-CN.md)** | 常规图 | [`Hourglass_Spire.nmo`](maps/hourglass-spire/Hourglass_Spire.nmo) | [全景](maps/hourglass-spire/previews/panorama.png) · [特写](maps/hourglass-spire/previews/clocktower_closeup.png) | `sculpted` | 8 | 39 | 3 | 1078.0 KB |
| 11 | 2026-11-30 | **[Skyrail Cross（天轨十字枢纽）](maps/skyrail-cross/README_zh-CN.md)** | **脚本图** | [`Skyrail_Cross.nmo`](maps/skyrail-cross/Skyrail_Cross.nmo) | [总站](maps/skyrail-cross/previews/map_01_hub_architecture.png) · [全网](maps/skyrail-cross/previews/map_02_full_network.png) | `scripted` | 8 | 32 | 3 | 560.5 KB |
| 12 | 2026-12-01 | **[Locksmith Vault（锁匠金库）](maps/locksmith-vault/README_zh-CN.md)** | 常规图 | [`Locksmith_Vault.nmo`](maps/locksmith-vault/Locksmith_Vault.nmo) | [全景](maps/locksmith-vault/previews/panorama.png) · [标注](maps/locksmith-vault/previews/overview.png) | `puzzle` | 4 | 13 | 4 | 88.4 KB |
| 13 | 2026-12-04 | **[Helios Velodrome（折光日晷）](maps/helios-velodrome/README_zh-CN.md)** | **脚本图** | [`Helios_Velodrome.nmo`](maps/helios-velodrome/Helios_Velodrome.nmo) | [全景](maps/helios-velodrome/previews/panorama.png) · [标注](maps/helios-velodrome/previews/overview.png) | `puzzle` | 5 | 66 | 3 | 1550.3 KB |
| 14 | 2026-12-11 | **[Cloud Harbor（云帆港）](maps/cloud-harbor/README_zh-CN.md)** | 常规图 | [`Cloud_Harbor.nmo`](maps/cloud-harbor/Cloud_Harbor.nmo) | [全景](maps/cloud-harbor/previews/panorama.png) · [标注](maps/cloud-harbor/previews/overview.png) · [离线预览](maps/cloud-harbor/Cloud_Harbor.html) | `puzzle` | 7 | 31 | 4 | 690.5 KB |
| 15 | 2026-12-11 | **[Starlock Orrery（星钥天仪）](maps/starlock-orrery/README_zh-CN.md)** | **脚本图** | [`Starlock_Orrery.nmo`](maps/starlock-orrery/Starlock_Orrery.nmo) | [全景](maps/starlock-orrery/previews/panorama.png) · [标注](maps/starlock-orrery/previews/overview.png) · [离线预览](maps/starlock-orrery/Starlock_Orrery.html) | `puzzle` | 7 | 24 | 3 | 922.0 KB |
| 16 | 2026-12-11 | **[Dragonwake（龙醒千灯城）](maps/dragonwake/README_zh-CN.md)** | **脚本图** | [`Dragonwake.nmo`](maps/dragonwake/Dragonwake.nmo) | [全景](maps/dragonwake/previews/panorama.png) · [标注](maps/dragonwake/previews/overview.png) · [离线预览](maps/dragonwake/Dragonwake.html) | `puzzle` | 8 | 53 | 3 | 3054.3 KB |
| 17 | 2026-12-11 | **[Dragonheart（千灯龙心）](maps/dragonheart/README_zh-CN.md)** | **脚本图** | [`Dragonheart.nmo`](maps/dragonheart/Dragonheart.nmo) | [全景](maps/dragonheart/previews/panorama.png) · [标注](maps/dragonheart/previews/overview.png) · [离线预览](maps/dragonheart/Dragonheart.html) | `puzzle` | 4 | 37 | 3 | 2693.1 KB |
| 18 | 2026-12-11 | **[Windlass（回风井）](maps/windlass/README_zh-CN.md)** | **脚本图** | [`Windlass.nmo`](maps/windlass/Windlass.nmo) | [全景](maps/windlass/previews/panorama.png) · [标注](maps/windlass/previews/overview.png) · [离线预览](maps/windlass/Windlass.html) | `puzzle` | 8 | 44 | 7 | 1056.6 KB |
| 19 | 2026-12-11 | **[Whale Post（鲸邮局）](maps/whale-post/README_zh-CN.md)** | **脚本图** | [`WhalePost.nmo`](maps/whale-post/WhalePost.nmo) | [全景](maps/whale-post/previews/panorama.png) · [标注](maps/whale-post/previews/overview.png) · [离线预览](maps/whale-post/WhalePost.html) | `puzzle` | 7 | 26 | 3 | 2637.1 KB |
| 20 | 2026-12-11 | **[Equilibrium（天衡 · 倒城解轴）](maps/equilibrium/README_zh-CN.md)** | **脚本图** | [`Equilibrium.nmo`](maps/equilibrium/Equilibrium.nmo) | [全景](maps/equilibrium/previews/panorama.png) · [标注](maps/equilibrium/previews/overview.png) · [双挡板](maps/equilibrium/previews/flaps.png) | `puzzle` | 5 | 13 | 23 | 6362.9 KB |
| 21 | 2026-12-22 | **[Hanging Cloister（悬庭机关匣）](maps/hanging-cloister/README_zh-CN.md)** | 常规图 | [`Hanging_Cloister.nmo`](maps/hanging-cloister/Hanging_Cloister.nmo) | [全景](maps/hanging-cloister/previews/panorama.png) · [标注](maps/hanging-cloister/previews/overview.png) · [实机](maps/hanging-cloister/previews/gameplay.png) | `scene` | 8 | 25 | 4 | 704.2 KB |

机器可读总索引：[`catalog.json`](catalog.json)。

---

## 安装与游玩

### 方式一：BallanceModLoaderPlus (BML+)（推荐）

将任意 `.nmo` 文件放入 `ModLoader/Maps/` 目录，即可在游戏内 **Custom Maps** 菜单直接加载：

- **Windows / Linux（标准目录）**：`<Ballance>/ModLoader/Maps/`
- **macOS `.app` 应用包（Ballanced + BML+）**：`Ballance.app/Contents/Resources/ModLoader/Maps/`

也可以使用统一脚本一键同步全部地图：

```sh
python3 tools/maps.py sync /path/to/Ballance
# macOS .app 应用包（同步变更后会自动执行 ad-hoc 重签）：
python3 tools/maps.py sync /path/to/Ballance.app
```

默认不会删除 `ModLoader/Maps/` 中不属于本仓库的其他 `.nmo` 文件，但仍会覆盖与本仓库地图同名的 `.nmo` 文件。如需一并删除目标 `Maps/` 目录中不属于 BallanceMaps 的 `.nmo` 文件，可手动添加 `--clean` 参数。

### 方式二：原版 Ballance（2004，无 Mod Loader）

1. 备份游戏目录下的 `3D Entities/Level/Level_01.NMO`（或 `Level_01.NMO`～`Level_13.NMO` 任意槽位）。
2. 将选中的自制图 `.nmo` 复制到该位置并重命名为 `Level_01.NMO`。
3. 启动游戏进入第 1 关即可游玩。

---

## 规范与目录结构

`maps/<slug>/` 下的所有地图均遵循统一标准（由 `tools/maps.py verify` 与 GitHub Actions CI 自动校验）：

1. **Virtools 2.1（File Version 8）**：通过 `nmo validate all`（0 错误 / 0 警告）且二进制头满足 `Nemo Fi\0`、`ck_version = 0x13022002`、`file_version = 8`。
2. **原生兼容性**：仅使用原版 23 个标准 `PH_Groups` 与标准关卡结构组，无自定义 PH 覆写或外部 DLL 依赖。
3. **创作时间排序**：每份 `map.json` 均记录 ISO-8601 格式的 `created_at`，`catalog.json` 与目录按创作时间升序排列。
4. **标准目录布局与双语文档**：
   ```text
   maps/<slug>/
   ├── map.json             # 关卡元数据清单（id、名称、创作时间、SHA-256、统计、构建配置）
   ├── <Display_Name>.nmo   # 独立可玩 Virtools v8 压缩关卡文件
   ├── README.md            # 英文关卡说明（必需）
   ├── README_zh-CN.md      # 简体中文关卡说明（必需）
   ├── previews/            # 带原版纹理的 panorama.png / overview.png / 实机截图
   └── src/                 # 路线 JSON、程序化生成器、3D 建模/列车脚本与测试场景
   ```

---

## 工具命令（`tools/maps.py`）

`list`、`verify --skip-nmo`、`sync`、`package` 仅依赖 Python 3.10+ 标准库；从源码重新构建或渲染预览图需本地准备 [`BallanceToolkit`](https://github.com/doyaGu/BallanceToolkit)（制图工具链；`--toolchain`，默认 `../BallanceToolkit`）、[`libnmo`](https://github.com/doyaGu/libnmo)（`nmo` CLI 及其 `data/`）与原版 Ballance 资源。

```sh
# 按创作时间列出全部地图
python3 tools/maps.py list

# 校验清单、SHA-256、Virtools v8 文件头、预览图与时间排序（无需 nmo，CI 同款）
python3 tools/maps.py verify --skip-nmo

# 配合 nmo CLI 执行完整校验（含 nmo validate all 与标准 PH 组审计）
python3 tools/maps.py verify --nmo /path/to/nmo --libnmo /path/to/libnmo

# 从源码重新构建单张或全部可构建地图
python3 tools/maps.py build skyrail-cross --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance
python3 tools/maps.py build --all --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance

# 渲染带纹理的 panorama.png 与 overview.png 预览图
python3 tools/maps.py preview --missing --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance

# 打包带中英文 README 和预览图的独立发布 ZIP
python3 tools/maps.py package skyrail-cross hourglass-spire -o /tmp/ballance-map-releases
```

支持通过环境变量 `NMO_BIN`、`LIBNMO_ROOT`、`BALLANCE_TOOLCHAIN`、`BALLANCE_GAME`、`BALLANCE_MAPS_WORK_DIR` 指定路径，避免重复传参。

---

## 参与贡献

新增或更新自制图的完整规范与流程请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 开源协议与声明

本仓库（自制关卡、路线定义、生成脚本、预览图与管理工具）采用 [MIT License](LICENSE) 开源。

*Ballance* 为 Atari / Cyparade 注册商标。本仓库**不包含**任何原版商业游戏素材（如 `Textures/`、`Sounds/`、`base.cmo`、`Levelinit.nmo` 或原版 `PH/*.nmo`），游玩或重新构建地图需用户自行准备合法原版游戏文件。
