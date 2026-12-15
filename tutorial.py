import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Shapely with real data: wildfires and lightning in Austria

    **Shapely** is the Python library that represents geometric objects (points, lines, polygons)
    and answers geometric questions about them: *Is A inside B? How far is A from B? What is the overlap?*
    GeoPandas uses Shapely under the hood: every row of a geodata table contains a Shapely object.

    In this notebook we use **real data** from Austria (2026):

    - **5 burned-area polygons** (`Wildfires_AT.geojson`)
    - **lightning strikes** around three of the fires (`2026_AT-1.csv`, `2026_AT-2.csv`, `2026_AT-3.csv`)

    The question behind it: *can a lightning strike have caused this fire?*
    Use the dropdown and the sliders below, everything on the page updates automatically.
    """)
    return


@app.cell
def _(mo):
    from pathlib import Path

    import geopandas as gpd
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import shapely
    from shapely.geometry import Point, box

    DATA = (mo.notebook_dir() or Path.cwd()) / "data"
    FIRE_FILE = "Wildfires_AT.geojson"
    STRIKE_FILES = ["2026_AT-1.csv", "2026_AT-2.csv", "2026_AT-3.csv"]
    return DATA, FIRE_FILE, Point, STRIKE_FILES, box, gpd, pd, plt, shapely


@app.cell(hide_code=True)
def _(DATA, FIRE_FILE, STRIKE_FILES, mo):
    _missing = [f for f in [FIRE_FILE, *STRIKE_FILES] if not (DATA / f).exists()]
    mo.stop(
        bool(_missing),
        mo.callout(
            mo.md(f"**Data files not found** in `{DATA}`: {', '.join(_missing)}. See `data/README.md`."),
            kind="danger",
        ),
    )
    return


@app.cell
def _():
    def draw(ax, geom, outline=False, **kw):
        """Draws a Shapely object (only needed for the visuals)."""
        if geom.is_empty:
            return
        if geom.geom_type == "Point":
            ax.plot(geom.x, geom.y, "o", **kw)
        elif geom.geom_type == "LineString":
            ax.plot(*geom.xy, **kw)
        elif geom.geom_type == "Polygon":
            if outline:
                ax.plot(*geom.exterior.xy, **kw)
            else:
                ax.fill(*geom.exterior.xy, **kw)
        else:  # multi-geometries: draw the parts one by one
            for part in geom.geoms:
                draw(ax, part, outline=outline, **kw)

    def in_km(ax):
        """Shows the axis labels in kilometres instead of metres."""
        formatter = lambda v, _: f"{v / 1000:,.0f}"  # noqa: E731
        ax.xaxis.set_major_formatter(formatter)
        ax.yaxis.set_major_formatter(formatter)
        ax.set_xlabel("Easting [km] (EPSG:3035)")
        ax.set_ylabel("Northing [km]")

    return draw, in_km


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. GeoPandas reads the file, Shapely holds the geometry

    `gpd.read_file()` returns a **GeoDataFrame**: a normal table plus a `geometry` column.
    Every entry in that column is a **Shapely object**.
    """)
    return


@app.cell
def _(DATA, FIRE_FILE, gpd, pd):
    fires = gpd.read_file(DATA / FIRE_FILE).to_crs("EPSG:3035")  # metric coordinate system
    fires["start"] = pd.to_datetime(fires["initialdat"])
    fires["label"] = (
        fires["admlvl5"] + ", " + fires["start"].dt.strftime("%Y-%m-%d") + " (" + fires["area_ha"].astype(str) + " ha)"
    )
    fires[["id", "admlvl5", "start", "area_ha", "geometry"]]
    return (fires,)


@app.cell
def _(fires, mo):
    fire_picker = mo.ui.dropdown(
        options={row.label: int(row.id) for row in fires.itertuples()},
        value=fires["label"].iloc[0],
        label="Choose a fire:",
    )
    fire_picker
    return (fire_picker,)


@app.cell
def _(fire_picker, fires):
    fire_row = fires[fires["id"] == fire_picker.value].iloc[0]
    fire_poly = fire_row.geometry  # a plain Shapely Polygon
    return fire_poly, fire_row


@app.cell(hide_code=True)
def _(fire_poly, fire_row, mo, shapely):
    mo.md(f"""
    ### Properties of the chosen fire: `{fire_row['admlvl5']}`

    | Shapely | Result |
    |---|---|
    | `type(fire_poly)` | `{type(fire_poly).__name__}` |
    | `fire_poly.geom_type` | `{fire_poly.geom_type}` |
    | `fire_poly.area` | {fire_poly.area / 1e4:,.0f} ha |
    | `fire_poly.length` (perimeter) | {fire_poly.length / 1000:,.1f} km |
    | `fire_poly.centroid` | `{fire_poly.centroid.wkt[:45]}...` |
    | `fire_poly.bounds` | `{tuple(round(b) for b in fire_poly.bounds)}` |
    | `fire_poly.is_valid` | `{fire_poly.is_valid}` |
    | number of coordinates (`shapely.get_num_coordinates`) | {shapely.get_num_coordinates(fire_poly):,} |

    **Important:** Shapely knows **nothing about coordinate systems**. The numbers are only metres
    because GeoPandas converted the data to EPSG:3035 before (`.to_crs("EPSG:3035")`).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Buffer: what is in this file?

    The attribute `area_ha` says how large the **burned** area is. But the polygon is about ten times larger!
    The reason: the polygons were **buffered by 1 km** when the file was made. A negative buffer,
    `polygon.buffer(-1000)`, should approximately undo that. Let us check it for all five fires:
    """)
    return


@app.cell
def _(fires, pd):
    buffer_check = pd.DataFrame({
        "fire": fires["label"],
        "burned area in the file [ha]": fires["area_ha"],
        "polygon.area [ha]": (fires.geometry.area / 1e4).round(1),
        "polygon.buffer(-1000).area [ha]": (fires.geometry.buffer(-1000).area / 1e4).round(1),
    })
    buffer_check
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    For the three large fires the negative buffer gets close to the burned area (a bit above, because
    a buffer rounds off corners). For the two **1 ha fires** it cannot work: a 1 ha spot has a radius of only
    about 60 m, so a buffer of 1000 m cannot be reversed. This is a good example of why you should know
    how your polygons were made.

    From now on, `scar = polygon.buffer(-1000)` is our estimate of the **burn scar**, and the first slider
    adds a buffer **around the scar**, the way many studies do to allow for location errors.
    """)
    return


@app.cell
def _(mo):
    buffer_m = mo.ui.slider(0, 3000, step=100, value=1000, label="Buffer around the burn scar [m]")
    days_before = mo.ui.slider(0, 14, step=1, value=7, label="Days before the fire start")
    mo.hstack([buffer_m, days_before], justify="start", gap=2)
    return buffer_m, days_before


@app.cell
def _(buffer_m, fire_poly):
    scar = fire_poly.buffer(-1000)
    if scar.is_empty:
        scar = fire_poly
    search_area = scar.buffer(buffer_m.value)
    return scar, search_area


@app.cell
def _(draw, fire_poly, in_km, plt, scar, search_area):
    fig_buffer, _ax = plt.subplots(figsize=(6.5, 6))
    _ax.set_aspect("equal")
    draw(_ax, search_area, color="#9db4c0", alpha=0.6, label=f"scar + buffer ({search_area.area / 1e4:,.0f} ha)")
    draw(_ax, scar, color="#c1440e", alpha=0.8, label=f"scar = polygon.buffer(-1000) ({scar.area / 1e4:,.0f} ha)")
    draw(_ax, fire_poly, outline=True, color="#555555", linewidth=1.5, linestyle="--", label="polygon in the file")
    _ax.legend(frameon=False, fontsize=8, loc="upper right")
    _ax.set_title("Polygon, burn scar and search area")
    in_km(_ax)
    fig_buffer
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Lightning data and the coordinate system trap

    The lightning data comes as **CSV files with longitude and latitude**. Each file covers a small
    rectangle around one fire. With Shapely's `box` we build these rectangles, and `box.contains(point)`
    tells us which file belongs to our fire:
    """)
    return


@app.cell
def _(DATA, STRIKE_FILES, box, pd):
    strikes_by_file = {}
    coverage = {}
    for _name in STRIKE_FILES:
        _df = pd.read_csv(DATA / _name)
        _df["time"] = pd.to_datetime(_df["date"], format="%Y/%m/%d %H:%M:%S.%f")
        strikes_by_file[_name] = _df
        coverage[_name] = box(_df["lon"].min(), _df["lat"].min(), _df["lon"].max(), _df["lat"].max())
    return coverage, strikes_by_file


@app.cell
def _(coverage, fire_poly, gpd, mo):
    centroid_lonlat = gpd.GeoSeries([fire_poly.centroid], crs="EPSG:3035").to_crs("EPSG:4326").iloc[0]
    strike_file = next((_n for _n, _b in coverage.items() if _b.contains(centroid_lonlat)), None)
    mo.stop(strike_file is None, mo.md("No lightning file covers this fire."))
    mo.md(f"The centre of the fire (in degrees) is `{centroid_lonlat.wkt}`, "
          f"and it lies inside the rectangle of **`{strike_file}`** (`coverage['{strike_file}'].contains(...)` is `True`).")
    return (strike_file,)


@app.cell
def _(Point, fire_poly, mo, strike_file, strikes_by_file):
    _first = strikes_by_file[strike_file].iloc[0]
    _pt_degrees = Point(_first["lon"], _first["lat"])  # longitude/latitude in DEGREES
    mo.md(f"""
    ### The trap

    The first strike in this file is at `{_pt_degrees.wkt}` (degrees). The polygon is in **metres**
    (EPSG:3035). What happens if we ask Shapely anyway?

    - `_pt_degrees.within(fire_poly)` → `{_pt_degrees.within(fire_poly)}`
    - `fire_poly.distance(_pt_degrees)` → **{fire_poly.distance(_pt_degrees):,.0f}** "metres" (nonsense)

    Shapely does not complain, because it only sees numbers. **Always bring all data into the same
    (metric) coordinate system first.** GeoPandas does that for us:
    """)
    return


@app.cell
def _(gpd, strike_file, strikes_by_file):
    _df = strikes_by_file[strike_file]
    _cg = _df[_df["icloud"] == 0]  # cloud-to-ground strikes only (assumption: icloud == 0)
    strikes = gpd.GeoDataFrame(
        _cg[["time", "amplitude"]],
        geometry=gpd.points_from_xy(_cg["lon"], _cg["lat"]),
        crs="EPSG:4326",
    ).to_crs("EPSG:3035")
    strikes.head()
    return (strikes,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Many objects at once: which strikes are inside the search area?

    Now all strikes are in metres. Shapely 2 works **vectorised**: `shapely.contains_xy(polygon, x, y)`
    tests thousands of points in one step, and `shapely.distance(points, polygon)` gives all distances at once.
    We combine this with a **time window**: only strikes from `days_before` days up to the end of the start day count
    (the start date is only known per day).

    *Move the two sliders above and watch the result change.*
    """)
    return


@app.cell
def _(days_before, fire_row, pd, search_area, shapely, strikes):
    _start = fire_row["start"]
    in_window = (
        (strikes["time"] >= _start - pd.Timedelta(days=days_before.value))
        & (strikes["time"] < _start + pd.Timedelta(days=1))
    ).to_numpy()
    _x, _y = strikes.geometry.x.to_numpy(), strikes.geometry.y.to_numpy()
    inside = shapely.contains_xy(search_area, _x, _y)  # point-in-polygon for all strikes
    hits = in_window & inside
    _dist = shapely.distance(shapely.points(_x, _y), search_area)  # distance to the polygon (0 = inside)
    nearest_m = float(_dist[in_window].min()) if in_window.any() else None
    return hits, in_window, nearest_m


@app.cell(hide_code=True)
def _(days_before, fire_row, hits, in_window, mo, nearest_m):
    _nearest = "no strike in the time window" if nearest_m is None else f"{nearest_m:,.0f} m"
    mo.md(f"""
    **Fire:** {fire_row['admlvl5']}, start {fire_row['start']:%Y-%m-%d}

    | | |
    |---|---|
    | strikes in the time window (`{days_before.value}` days before + start day) | **{int(in_window.sum())}** |
    | of these **inside the search area** | **{int(hits.sum())}** |
    | distance of the nearest strike in the window to the search area | {_nearest} |

    *Note: a strike near a fire does not prove that it caused it. The file also starts only on the first day with a
    detected strike, so for early fires a long window may reach back before the data begins.*
    """)
    return


@app.cell
def _(draw, hits, in_km, in_window, plt, scar, search_area, strikes):
    _xmin, _ymin, _xmax, _ymax = search_area.buffer(3000).bounds
    _x, _y = strikes.geometry.x.to_numpy(), strikes.geometry.y.to_numpy()
    _view = (_x > _xmin) & (_x < _xmax) & (_y > _ymin) & (_y < _ymax)

    fig_strikes, _ax = plt.subplots(figsize=(7, 6.3))
    _ax.set_aspect("equal")
    draw(_ax, search_area, color="#9db4c0", alpha=0.5)
    draw(_ax, scar, color="#c1440e", alpha=0.8, label="burn scar")
    _ax.scatter(_x[_view & ~in_window], _y[_view & ~in_window], s=6, color="#bbbbbb", label="strikes outside the time window")
    _ax.scatter(_x[_view & in_window & ~hits], _y[_view & in_window & ~hits], s=28, color="#555555", label="in the time window")
    _ax.scatter(_x[_view & hits], _y[_view & hits], s=60, color="#e8a200", edgecolor="black", zorder=5,
                label="in the time window and inside the search area")
    _ax.set_xlim(_xmin, _xmax)
    _ax.set_ylim(_ymin, _ymax)
    _ax.legend(frameon=True, framealpha=0.9, fontsize=7, loc="lower left")
    _ax.set_title(f"{int(hits.sum())} strike(s) inside the search area")
    in_km(_ax)
    fig_strikes
    return


if __name__ == "__main__":
    app.run()
