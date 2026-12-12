# 鲸邮局 · Whale Post

[English](README.md) · [地图文件](WhalePost.nmo) · [离线预览](WhalePost.html) · [机关总览](previews/overview.png) · [实机视角](previews/gameplay.png)

在空中邮局投送风信，穿过盖戳机和折页机关，搭上回程邮路。把木球包裹送进凹槽，等鲸背升平再上船。分拣台上可以任选太阳或月亮邮戳。

分拣台选中的日月邮戳会在回信码头亮起青色印记。对准同侧的风口起飞。盖戳机的投件槽仍然敞开，要先把木箱送下去，等信封盖板滑到位。

![鲸邮局](previews/cover.png)

## 游玩

将 `WhalePost.nmo` 放入游戏的 `ModLoader/Maps`，在自制地图菜单中加载。下载 HTML 后可用浏览器离线打开。macOS 上可用 [手动试玩](Play_WhalePost.command) 或 [主线回放](Watch_WhalePost.command)。启动器需要自己的游戏资源、BallanceToolkit 和支持窗口的 libnmo，自定义位置可通过 `BALLANCE`、`BALLANCE_TOOLCHAIN` 和 `NMO_VIEW` 指定。

全图共 7 节，主线记录用时 2:40.6。已用 libnmo 和 IVP 重放至终点，零售版客户端未实测。

## 重建

按[仓库说明](../../README_zh-CN.md)配置工具后，在仓库根目录运行 `python3 tools/maps.py compare whale-post`，即可在临时目录重建并对比成品。要修改地图，请从 [course.py](src/course.py) 和同目录的模型、机关脚本入手。构建时会重新生成路线和 OBJ 文件。
