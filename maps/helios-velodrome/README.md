# Helios Velodrome

[简体中文](README_zh-CN.md) · [Level](Helios_Velodrome.nmo) · [Overview](previews/overview.png) · [Four views](previews/iso_4way.png)

Five sectors wind around the same sundial on three terraces. Each fork rejoins the course before the next checkpoint or the finish. In the first sector, carry speed around the banked bowl or take the narrow inner rail. The second offers a figure eight or a single beam. The last three test how well you can control stone on the drop, paper on the climb and wood on the spiral descent.

![The three terraces around the sundial](previews/panorama.png)

Copy `Helios_Velodrome.nmo` into `ModLoader/Maps` and select it in the custom map menu. The level contains 4 checkpoints, 66 extra points and 3 lives.

## Rebuild

Follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare helios-velodrome` at the repository root. The [generator](src/gen.py) creates the route and five procedural textures. The comparison uses a temporary copy of the source.
