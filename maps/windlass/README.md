# Windlass

[简体中文](README_zh-CN.md) · [Level](Windlass.nmo) · [Offline viewer](Windlass.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Navigate a two-level wind shaft, work the winch and route cargo through the storehouse. Tip the standing gate on the side path to form a way back. Look below the first draft before rolling into it.

Follow the brass rings around the outer storehouse loop in section seven for a life. The cargo route and shortcut are still open. The replay collects all 44 points and seven lives.

![Windlass](previews/cover.png)

## Play

Load `Windlass.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_Windlass.command) or [watch the main route](Watch_Windlass.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 4:03.8 across 8 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare windlass` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
