# Starlock Orrery

[简体中文](README_zh-CN.md) · [Level](Starlock_Orrery.nmo) · [Offline viewer](Starlock_Orrery.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Collect three stars and dock the suspended bridges of a giant mechanical orrery. In sections 1, 3 and 5, take the right spur and return when the star locks into place. Wait in the middle of each lift.

Follow the matching star dial at each fork. Allow for the hump on the stone ball’s return trip. The bridges rise, slide and climb diagonally. Wait for the corresponding orbit to turn before crossing.

![Starlock Orrery](previews/cover.png)

## Play

Load `Starlock_Orrery.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_Starlock_Orrery.command) or [watch the main route](Watch_Starlock_Orrery.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 1:49.9 across 7 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare starlock-orrery` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
