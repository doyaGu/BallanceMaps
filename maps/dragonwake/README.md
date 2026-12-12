# Dragonwake

[简体中文](README_zh-CN.md) · [Level](Dragonwake.nmo) · [Offline viewer](Dragonwake.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Follow the rooftops through the lantern market, solve four temple puzzles and cross the wooden dragon. Read the drum symbols along the arrows. In the lantern market, each floor switch changes several lights.

Move sideways along the turquoise line, then turn at a ring to press a key. The drum arrow marks the current beat. The fish leaves a wake towards each reachable cell. Back up to the line to try again.

![Dragonwake](previews/cover.png)

## Play

Load `Dragonwake.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_Dragonwake.command) or [watch the main route](Watch_Dragonwake.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 3:36.0 across 8 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare dragonwake` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
