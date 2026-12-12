# 星钥天仪 · Starlock Orrery

[English](README.md) · [地图文件](Starlock_Orrery.nmo) · [离线预览](Starlock_Orrery.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

收集三颗星，让悬桥逐段对接，再沿行星轨道登上天顶。第 1、3、5 节从右侧支线取星，等晶体归位再回主路。升降台上请靠中心停稳。

岔口的星盘与星桥同色。第二把钥匙前的拱轨会改变石球的回程速度。三座桥分别从下方、侧面和斜下方归位，等星环开始转动再过桥。

![星钥天仪](previews/cover.png)

## 游玩

将 `Starlock_Orrery.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_Starlock_Orrery.command) 或 [主线回放](Watch_Starlock_Orrery.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 7 节，主线记录用时 1:49.9。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare starlock-orrery`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
