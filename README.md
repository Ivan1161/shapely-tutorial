# Shapely tutorial with real data: wildfires and lightning in Austria


Notebook that explains Shapely with real data: five burned-area polygons and
the lightning strikes around them (Austria, 2026). The question behind it: *can a lightning strike have caused this fire?*





## Installation

```bash
git clone https://github.com/<username>/shapely-tutorial.git
cd shapely-tutorial
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Requires Python 3.10 or newer.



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
