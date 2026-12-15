# Data folder

The data files are not part of the repository (see `.gitignore`), because the lightning data often may not be redistributed.
Put these files into this folder:

| File | Content |
|---|---|
| `Wildfires_AT.geojson` | Five burned-area polygons in Austria (2026) |
| `2026_AT-1.csv` | Lightning detections around the Lesachtal fire |
| `2026_AT-2.csv` | Lightning detections around the Wildermieming fire |
| `2026_AT-3.csv` | Lightning detections around the three St. Egyden am Steinfeld fires |

Sources and terms of use: **[add the origin of the burned-area polygons and the lightning data, license and how to cite them]**

If you are allowed to share the data, remove the lines `data/*` and `!data/README.md` from `.gitignore`.

## Expected format

**Burned areas (GeoJSON):** polygons with the columns `id`, `initialdat` (start date), `area_ha` (burned area in hectares) and
`admlvl5` (municipality). The polygons are buffered by about 1 km (see section 2 of the notebook).

**Lightning data (CSV):** one detection per row with `date` (format `YYYY/MM/DD hh:mm:ss.ffffff`, UTC assumed), `lat`, `lon`,
`amplitude` (kA, signed) and `icloud` (assumption: 0 = cloud-to-ground strike, 1 = intra-cloud; to be confirmed with the
data provider).
