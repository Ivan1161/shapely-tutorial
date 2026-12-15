# Video outline (about 10 minutes)

Start the notebook with `marimo edit tutorial.py` and share the browser window. The times are rough guides.
If you are short on time, skip section 5.

| Time | Section | What to show | Key sentence |
|---|---|---|---|
| 0:00 | Intro | Title of the notebook | "We use real wildfire and lightning data from Austria and ask: can a strike have caused this fire?" |
| 0:45 | What is Shapely? | README, "What is Shapely?" | "Shapely represents points, lines and polygons as Python objects and answers geometric questions about them." |
| 1:45 | 1. GeoDataFrame and Shapely | The table, the dropdown, the properties table | "A GeoDataFrame is a table. Each geometry in it is a Shapely object with its own methods." |
| 2:45 | Note on coordinates | The "Important" box | "Shapely does not know coordinate systems. These numbers are metres only because we converted the data first." |
| 3:15 | 2. Buffer | The comparison table, then the first plot | "The polygon is ten times larger than the burned area, because it was buffered by 1 km. `buffer(-1000)` roughly undoes that." |
| 4:15 | Small fires | The two 1 ha fires in the table | "For a 1 ha fire the buffer cannot be undone. Always check how your polygons were made." |
| 5:00 | 3. Lightning files | `box`, `contains`, the file match | "We build a rectangle for each file and ask which rectangle contains the fire." |
| 5:45 | The trap | The "nonsense distance" | "Shapely does not complain when degrees meet metres. It only sees numbers." |
| 6:30 | 4. Vectorised query | Move the buffer slider and the days slider | "5 strikes in the time window, none inside. Increase the buffer and two strikes appear. The answer depends on your assumptions." |
| 8:15 | Other fires | Switch the dropdown (Wildermieming, St. Egyden) | "Same code, different fire. This is what reactive notebooks are good for." |
| 9:00 | 5. Set operations | The three-panel plot and the area table | "Adding the three areas counts 710 ha twice. `union` handles overlaps correctly." |
| 9:45 | Summary | The summary table | "Shapely is the toolbox, GeoPandas is the workbench." |

## Points worth mentioning

1. A strike near a fire is a coincidence, not proof. The results depend on the buffer and the time window (holdover time).
2. The lightning files start on the first day with a detected strike, so a long window for an early fire may reach back
   before the data begins.
3. `icloud == 0` as "cloud-to-ground" is an assumption that should be confirmed with the data provider.

## Recording tips

- Increase the font size in the browser (Ctrl and `+`) so the code is readable in the video.
- Before each section, say briefly what will happen, afterwards explain the result.
- Section 4 is the highlight: move the sliders slowly and say the numbers out loud.
