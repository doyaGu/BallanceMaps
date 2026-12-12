# 千灯龙心 · Dragonheart

[English](README.md) · [地图文件](Dragonheart.nmo) · [离线预览](Dragonheart.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

从中心广场任选四境的解谜顺序。四境全部解封后，沿拼合的飞桥潜入龙渊。每解开一境，广场就亮起一枚图案，同时升起一段桥面。四段全部就位后再过桥。

这次的灯阵首尾相连，最外侧两键会影响另一端。鼓谱、鱼池障碍和镜面初始方向也有变化。离线预览可对照全部 24 种通关顺序。

![千灯龙心](previews/cover.png)

## 游玩

将 `Dragonheart.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_Dragonheart.command) 或 [主线回放](Watch_Dragonheart.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 4 节，主线记录用时 3:57.8。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare dragonheart`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
