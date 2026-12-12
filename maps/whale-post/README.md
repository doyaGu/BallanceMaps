# Whale Post

[简体中文](README_zh-CN.md) · [Level](WhalePost.nmo) · [Offline viewer](WhalePost.html) · [Overview](previews/overview.png) · [In-game view](previews/gameplay.png)

Deliver letters through a floating post office, ride moving decks and catch the return mail. Guide the wooden parcel into the recess and wait for the whale to rise. At the sorting station, choose a sun or moon stamp.

The sun or moon selected at the sorter lights a turquoise mark on the return quay. Take the fan on that side. Push the crate into the open mail slot and wait for the envelope cover to slide into place.

![Whale Post](previews/cover.png)

## Play

Load `WhalePost.nmo` with a custom map loader. Open the HTML file locally in a browser for the guide. On macOS, [play](Play_WhalePost.command) or [watch the main route](Watch_WhalePost.command) with BallanceToolkit, a viewer-enabled libnmo and your own game installation. Set `NMO_VIEW`, `BALLANCE_TOOLCHAIN` and `BALLANCE` for custom locations.

The recorded route takes 2:40.6 across 7 sections. The main route was replayed through the finish in libnmo with IVP. Retail clients have not been tested here.

## Rebuild

From the repository root, follow the [tool setup](../../README.md) and run `python3 tools/maps.py compare whale-post` to build in a temporary directory and compare with the published level. Edit [course.py](src/course.py) and the neighboring model and mechanism scripts. The builder regenerates the route and OBJ files in the temporary directory.
