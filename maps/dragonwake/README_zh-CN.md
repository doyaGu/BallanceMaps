# 龙醒千灯城 · Dragonwake

[English](README.md) · [地图文件](Dragonwake.nmo) · [离线预览](Dragonwake.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

穿过飞檐与灯市，解开四殿机关，沿木龙脊背穿云归舟。先按地面箭头读出鼓谱，再依次压下同形踏板。灯市的每块踏板会同时翻转几盏灯。

沿青线横移，到圆环再转向压键。鼓谱中的箭头标出当前拍，鱼池里的水纹提示下一步可以游往哪几格。走错后退回青线即可再试。

![龙醒千灯城](previews/cover.png)

## 游玩

将 `Dragonwake.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_Dragonwake.command) 或 [主线回放](Watch_Dragonwake.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 8 节，主线记录用时 3:36.0。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare dragonwake`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
