# Dragonheart

[简体中文](README_zh-CN.md) · [Level](Dragonheart.nmo) · [Offline viewer](Dragonheart.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Choose the order of four districts, assemble a flying bridge and descend into the dragon’s abyss. Each solved district lights one symbol in the plaza and raises one bridge section. Cross when all four are in place.

The two outer lamp switches now reach around to the opposite end. The drum phrase, pond walls and initial mirror angles have also changed. Compare all 24 district orders in the offline viewer.

![Dragonheart](previews/cover.png)

## Play

Load `Dragonheart.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_Dragonheart.command) or [watch the main route](Watch_Dragonheart.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 3:57.8 across 4 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare dragonheart` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
