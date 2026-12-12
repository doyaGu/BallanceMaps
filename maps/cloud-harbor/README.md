# Cloud Harbor

[简体中文](README_zh-CN.md) · [Level](Cloud_Harbor.nmo) · [Offline viewer](Cloud_Harbor.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Cross a paper-ball gangway and ride the wind over a floating port. Take the buoy-lined detour for an extra life. The arch bridge is the shortcut. Slow down before entering the hanging gangway.

In section four, continue past the turning plaza along the brass marks. Brake as the stone ball crests the rails. Collect the life by the fog bell and backtrack to the turn. The full route has 31 points and four lives.

![Cloud Harbor](previews/cover.png)

## Play

Load `Cloud_Harbor.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_Cloud_Harbor.command) or [watch the main route](Watch_Cloud_Harbor.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 1:23.3 across 7 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare cloud-harbor` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
