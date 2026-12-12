# 回风井 · Windlass

[English](README.md) · [地图文件](Windlass.nmo) · [离线预览](Windlass.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

沿双层风渠下井，操作卷扬机，在风仓里找到运送货物的路线。先推倒岔路上竖起的门，回程时就能借它通行。进入风口前先找准下一层的落脚点。

第七节沿黄铜环进入风仓外圈，绕回入口时可多拿一条命。原来的货运线和近路仍可通行。回放走全收集线，共 44 个加分点和 7 条命。

![回风井](previews/cover.png)

## 游玩

将 `Windlass.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_Windlass.command) 或 [主线回放](Watch_Windlass.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 8 节，主线记录用时 4:03.8。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare windlass`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
