# 折光日晷 · Helios Velodrome

[English](README.md) · [地图文件](Helios_Velodrome.nmo) · [机关标注](previews/overview.png) · [四向视图](previews/iso_4way.png)

五节赛道绕着同一座日晷穿过三层看台。每节都有一次选择，两条路线会在下一座火台或终点前汇合。第一节可以沿倾斜的碗形弯道带速出弯，也可以抄内侧窄轨。第二节在交错的八字轨和单梁之间选择。后三节依次考验石球落地、纸球爬升与木球螺旋下行。

![日晷和三层赛道](previews/panorama.png)

将 `Helios_Velodrome.nmo` 放进 `ModLoader/Maps` 文件夹，在自制地图菜单中加载。全图有 4 个存档点、66 个加分点和 3 条命。

## 重建

依照[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare helios-velodrome`。工具会在临时目录中运行[生成器](src/gen.py)，生成路线和五张程序纹理，再与发布的关卡比较。
