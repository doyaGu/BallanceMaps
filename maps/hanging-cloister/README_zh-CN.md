# 悬庭机关匣 · Hanging Cloister

[English](README.md) · [地图文件](Hanging_Cloister.nmo) · [全景预览](previews/panorama.png) · [标注总览](previews/overview.png) · [实机中庭视角](previews/gameplay.png)

一张**零自定义脚本（`behaviors = 0`）、纯原生物理与原版机关、极高难度**的 8 区 4 层立体叠合箱庭。全图摒弃大外圈平路跑道，让玩家从不同高度、不同方向与三种球形态**四次切穿同一座双孔下沉石庭核心**。

![悬庭机关匣 · 实机中庭穿插](previews/gameplay.png)

## 关卡亮点

1. **B1 层 · 双孔隆脊石庭与两连断口木桥（第 1 区，木球）**：起点俯冲入带斜向隆起石脊与偏心双孔的曲面八角石碗（北侧高口窄石檐藏有隐藏加命），出碗后控速连跃两段连续悬空断口。
2. **1F 层 · 石球下坡发卡弯、沙袋吊桥与爬坡 S 弯双轨（第 2 区，石球）**：撞开挡路沙袋（`P_Modul_26`），陡坡提前收速过弯，压开吊桥（`P_Modul_25`），以石球稳控驶上爬坡 S 弯细双轨（`Phys_FloorRails`）。
3. **1F 层 · 力量与精细双线分岔（第 3 区，木球 / 石球）**：内线木球走悬空爬坡 S 弯双轨直切核心边缘；外线石球连撞两只沙袋与木箱（`P_Box`），走耐力石堡路线拿额外加命。
4. **2F 层 · 二穿中庭三连悬空机关（第 4 区，木球）**：爬上二层直接横切下沉双孔石庭正上方，连续穿越**双联倾覆石板（`P_Modul_41`）→ 翘板（`P_Modul_30`）→ 九连软板（`P_Modul_29`）**，正对 4 号检查点。
5. **2F 层 · 倾角凹槽木道与飞跃起点跳台（第 5 区，木球）**：沿带倾角凹槽木道加速起跳，凌空正交飞跃第 1 区起点斜道，落向不对称收窄的锐利石猫道。
6. **2.5F 层 · 三穿中庭垂直交错双轨（第 6 区，木球 ↔ 石球）**：跃过落差断口后切石球撞开东侧爬坡沙袋，再切木球沿**凌空爬坡双轨正交横跨第 4 区翘板与底层石庭上空**，落入带孔洞的西钟楼平台（外缘藏有加命）。
7. **3F 层 · 风井拔升、高空屋脊断口与双风道接力（第 7 区，纸球）**：乘西南风井（`P_Modul_18`）直穿顶层，沿窄倾角屋脊跃过纸球悬空落差断口，再借两座空中风道接力跃过悬浮石岛。
8. **3F 层 · 四穿中庭高空双轨与终局飞跃（第 8 区，纸球）**：从高空纸球双轨对正中庭中轴，借中央空中风道助推飞跃落向悬停在石庭正上方的终点飞艇（`PE_Balloon`）。

| [全景预览](previews/panorama.png) | [四层叠院钟楼](previews/belfry.png) | [高空双轨终局](previews/finale.png) |
| :---: | :---: | :---: |
| ![全景](previews/panorama.png) | ![钟楼](previews/belfry.png) | ![终局](previews/finale.png) |

## 游玩与校验

将 `Hanging_Cloister.nmo` 放入 `ModLoader/Maps/` 目录，在 BML+ 的 **Custom Maps** 菜单加载即可（原版 2004 Ballance 可备份后重命名为 `Level_01.NMO`）。

- **静态审计**：`btk check --strict` 与 `nmo validate all` 均 0 错误、0 警告、0 阴影串层、0 自定义脚本。
- **物理验证**：8 区完整路线已在 `libnmo + IVP` 中独立零死亡重放通过，并经原生 `Ballanced + BML+` 固定按键完整复跑验证（7 个检查点、零坠落）。

## 从源码重建

在仓库根目录执行：

```sh
python3 tools/maps.py compare hanging-cloister
```

修改 [src/generate_scene.py](src/generate_scene.py) 后运行即可重新生成 [src/scene.json](src/scene.json)。
