"""
Runs the marimo notebook (tutorial.py) without a browser and saves the figures to images/.
The images are used in the README. Needs the data files in data/ (see data/README.md).

Usage:  python make_images.py
"""
import os
import runpy
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import marimo as mo  # noqa: E402

HERE = Path(__file__).resolve().parent
(HERE / "images").mkdir(exist_ok=True)

app = runpy.run_path(str(HERE / "tutorial.py"))["app"]

# Run 1: default settings (first fire, buffer 1000 m, 7 days)
_, defs = app.run()
defs["fig_buffer"].savefig(HERE / "images" / "01_buffer.png", dpi=130, bbox_inches="tight")
defs["fig_overlap"].savefig(HERE / "images" / "03_set_operations.png", dpi=130, bbox_inches="tight")

# Run 2: a larger buffer and window, so that strikes inside the search area are visible
_, defs = app.run(defs={
    "buffer_m": mo.ui.slider(0, 3000, step=100, value=2500),
    "days_before": mo.ui.slider(0, 14, step=1, value=14),
})
defs["fig_strikes"].savefig(HERE / "images" / "02_strikes.png", dpi=130, bbox_inches="tight")
print("3 figures saved to", HERE / "images")
