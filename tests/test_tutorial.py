"""
Checks that the marimo notebook runs without errors and that the results shown in the video are correct.
The tests need the data files in data/ and are skipped if they are missing.
"""
import os
import runpy
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import marimo as mo  # noqa: E402
import pytest  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FILES = ["Wildfires_AT.geojson", "2026_AT-1.csv", "2026_AT-2.csv", "2026_AT-3.csv"]
pytestmark = pytest.mark.skipif(
    not all((ROOT / "data" / f).exists() for f in FILES), reason="data files not found in data/"
)


@pytest.fixture(scope="module")
def app():
    return runpy.run_path(str(ROOT / "tutorial.py"))["app"]


@pytest.fixture(scope="module")
def defs(app):
    _, d = app.run()
    return d


def test_geometry_types(defs):
    assert defs["fire_poly"].geom_type == "MultiPolygon"      # Lesachtal consists of several parts
    assert defs["fire_poly"].area / 1e4 == pytest.approx(885, rel=0.01)


def test_negative_buffer_roughly_restores_the_burned_area(defs):
    table = defs["buffer_check"]
    large = table[table["burned area in the file [ha]"] > 50]
    ratio = large["polygon.buffer(-1000).area [ha]"] / large["burned area in the file [ha]"]
    assert len(large) == 3 and ratio.between(0.9, 1.4).all()
    small = table[table["burned area in the file [ha]"] == 1]
    assert (small["polygon.buffer(-1000).area [ha]"] < 0.5).all()      # cannot be reversed


def test_default_settings_find_no_strike_inside(defs):
    assert defs["strike_file"] == "2026_AT-1.csv"
    assert int(defs["in_window"].sum()) == 5                 # five cloud-to-ground strikes in the window
    assert int(defs["hits"].sum()) == 0
    assert defs["nearest_m"] == pytest.approx(774, abs=2)


def test_larger_buffer_and_window_find_strikes(app):
    _, d = app.run(defs={
        "buffer_m": mo.ui.slider(0, 3000, step=100, value=2500),
        "days_before": mo.ui.slider(0, 14, step=1, value=14),
    })
    assert int(d["hits"].sum()) == 2
    assert d["nearest_m"] == 0.0


def test_set_operations(defs):
    assert defs["overlap"].area / 1e4 == pytest.approx(379.4, abs=0.5)
    assert defs["union_area"] == pytest.approx(1300.7, abs=0.5)
    assert defs["union_area"] < defs["sum_of_areas"]          # overlaps are not counted twice


def test_figures_exist(defs):
    for name in ("fig_buffer", "fig_strikes", "fig_overlap"):
        assert hasattr(defs[name], "savefig")
