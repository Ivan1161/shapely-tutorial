# Shapely tutorial with real data: wildfires and lightning in Austria

Companion material for the video tutorial **"Function and meaning of Shapely"**.
Video: **[insert video link here]**

An interactive [marimo](https://marimo.io/) notebook that explains Shapely with real data: five burned-area polygons and
the lightning strikes around them (Austria, 2026). The question behind it: *can a lightning strike have caused this fire?*

## What is Shapely?

**Shapely** is the Python library for geometric objects (points, lines, polygons) and for geometric questions about them:
Is A inside B? How far is A from B? What is the overlap? Under the hood Shapely uses the C++ library GEOS. It is the
foundation of GeoPandas: every row of a GeoDataFrame contains a Shapely object.

Good to know:

- Shapely calculates in **flat (Cartesian) space** and knows **nothing about coordinate reference systems**. Distances and
  areas are only meaningful in metres if the coordinates are in a metric system (for example EPSG:3035).
  GeoPandas takes care of that (`crs`).
- Shapely has **no attributes** (name, date, ...). GeoPandas adds those, too.

## What the notebook shows

| Section | Topic | Key functions |
|---|---|---|
| 1 | GeoPandas reads the file, Shapely holds the geometry | `type(geometry)`, `.area`, `.length`, `.centroid`, `.bounds`, `.is_valid` |
| 2 | Buffer: the polygons in the file are buffered by 1 km, a negative buffer approximately undoes it | `.buffer(1000)`, `.buffer(-1000)` |
| 3 | Lightning files and the coordinate system trap | `box()`, `.contains()`, `.within()`, `.distance()` |
| 4 | Which strikes are inside the search area? Interactive sliders for buffer and time window | `shapely.contains_xy()`, `shapely.distance()`, `shapely.points()` |
| 5 | Three overlapping fires | `.intersection()`, `.union()`, `.difference()`, `shapely.union_all()` |

<p align="center">
  <img src="images/01_buffer.png" width="45%" alt="Polygon, burn scar and search area">
  <img src="images/02_strikes.png" width="45%" alt="Strikes inside the search area">
</p>
<p align="center">
  <img src="images/03_set_operations.png" width="92%" alt="Intersection, union and difference of three overlapping fires">
</p>

## Data

The data files are **not part of the repository** (size and terms of use). Put these files into the folder `data/`:
`Wildfires_AT.geojson`, `2026_AT-1.csv`, `2026_AT-2.csv`, `2026_AT-3.csv`. Details in [`data/README.md`](data/README.md).

## Installation

```bash
git clone https://github.com/<username>/shapely-tutorial.git
cd shapely-tutorial
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Requires Python 3.10 or newer.

## Running the notebook

```bash
marimo edit tutorial.py     # interactive editor in the browser (use this for the video)
marimo run tutorial.py      # app mode: only the output, code hidden
python tutorial.py          # plain script: runs all cells once
```

Marimo notebooks are plain `.py` files and **reactive**: when you move a slider or change the dropdown, every cell that
depends on it updates automatically.

## Other files

| File | Content |
|---|---|
| `docs/video_outline.md` | Outline and key sentences for the video |
| `make_images.py` | Re-creates the images in `images/` from the notebook |
| `tests/` | Tests that check that the notebook runs and that the numbers shown are correct (skipped if `data/` is empty) |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Further reading

- Shapely documentation: <https://shapely.readthedocs.io/>
- GeoPandas documentation: <https://geopandas.org/>
- marimo documentation: <https://docs.marimo.io/>

## License

MIT, see `LICENSE`. The data used in the notebook is **not** covered by this license.
