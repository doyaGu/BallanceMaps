# 云帆港 · Cloud Harbor

[English](README.md) · [地图文件](Cloud_Harbor.nmo) · [离线预览](Cloud_Harbor.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

浮港上空的吊桥和风道串起七段航程。第一节走右侧浮标弯轨可以多拿一条命。拱桥是近路。进入吊桥前先减速，等纸球走稳再加速。

第四节在广场取到加命道具后，沿黄铜标记直行。石球翻过拱轨便要开始收速，雾钟前的第二条命要原路带回来。全收集共 31 个加分点、4 条命。

![云帆港](previews/cover.png)

## 游玩

将 `Cloud_Harbor.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_Cloud_Harbor.command) 或 [主线回放](Watch_Cloud_Harbor.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 7 节，主线记录用时 1:23.3。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare cloud-harbor`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
